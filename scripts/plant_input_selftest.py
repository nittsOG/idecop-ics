"""
Self-test of the plant data input (D55; docs/04-plant-data-input.md §8 item 3).

    python scripts/plant_input_selftest.py

Needs the testbed's database (data/deception_placement.db, built by
scripts/setup.py), because the frozen compute_criticality reads it. Writes only
to a temporary folder and to a temporary plant under data/plants/, which it
removes. It changes no frozen file and computes no evaluation measure.
"""
from __future__ import annotations

import copy
import hashlib
import importlib.util
import json
import random
import shutil
import sqlite3
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.plant_input import PLANTS_DIR, TESTBED_DB  # noqa: E402
from src.plant_input import rules as R  # noqa: E402
from src.plant_input.build import build_db, plant_criticality, BuildRefused, carry_review  # noqa: E402
from src.plant_input.checks import analyse  # noqa: E402
from src.plant_input.generate import draft_profiles, generate_paths, select  # noqa: E402
from src.plant_input.sheets import read_folder, rows, to_csv, parse_csv  # noqa: E402

PASSED = []


def ok(cond, what):
    if not cond:
        raise SystemExit(f"FAIL  {what}")
    PASSED.append(what)
    print(f"ok  {what}")


def setup_module():
    spec = importlib.util.spec_from_file_location("idecop_setup", ROOT / "scripts" / "setup.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def errors(wb, stage="build"):
    issues, _ = analyse(wb, stage)
    return [i for i in issues if i.level == "error"]


def warnings(wb, stage="build"):
    issues, _ = analyse(wb, stage)
    return [i for i in issues if i.level == "warning"]


def frozen_hashes_match():
    for m in ("data/freeze/manifest.json", "data/freeze/tuning-manifest.json"):
        files = json.loads((ROOT / m).read_text(encoding="utf-8"))["files"]
        items = files.items() if isinstance(files, dict) else [(f["path"], f["sha256"]) for f in files]
        for path, h in items:
            h = h["sha256"] if isinstance(h, dict) else h
            if hashlib.sha256((ROOT / path).read_bytes()).hexdigest() != h:
                return False, f"{path} differs from {m}"
    return True, ""


def main() -> int:
    if not TESTBED_DB.exists():
        raise SystemExit("The testbed's database is needed: run `uv run scripts/setup.py` and restore the review first.")
    S = setup_module()
    tmp = Path(tempfile.mkdtemp(prefix="plant_input_selftest_"))
    testbed = read_folder(PLANTS_DIR / "testbed")
    try:
        # ---- 1. frozen files
        good, why = frozen_hashes_match()
        ok(good, f"every file in both freeze manifests matches its hash {why}")

        # ---- 2. the testbed round trip (§8 item 1)
        issues, plant = analyse(testbed, "build")
        ok(plant is not None and not issues, "the testbed workbook passes every check with no warning")
        db = build_db(plant, tmp / "testbed.db")
        seed = sqlite3.connect(":memory:")
        S.build(seed)
        a, b = S.snapshot(seed), S.snapshot(sqlite3.connect(db))
        for k in a:
            if k != "candidate cards":
                ok(a[k] == b[k], f"round trip: {k} equals the seed build's")
        diff = [(x, y) for x, y in zip(a["candidate cards"], b["candidate cards"]) if x != y]
        names = dict(sqlite3.connect(db).execute("SELECT asset_id, name FROM assets").fetchall())
        ok(len(a["candidate cards"]) == len(b["candidate cards"])
           and all(x[0] == y[0] and x[2] == y[2] and x[1] == 1 and y[1] == 0 for x, y in diff)
           and sorted(names[x[0]] for x, _ in diff) == ["DMZ Jump Host", "Historian", "PLC-03 (RTU)"],
           "round trip: every card's detectability equals the seed's; only the three D26 blind flags differ")
        ok(sorted(plant.defaults, key=str) == [], "the testbed workbook gives every value, so no default is used")

        # ---- 3. the detectability rule (§4.6)
        table = {("Firewall", "dmz", False): 0.78, ("Jump host", "dmz", False): 0.69, ("Historian", "dmz", False): 0.69,
                 ("Engineering workstation", "supervisory", False): 0.56,
                 ("Engineering workstation", "supervisory", True): 0.72,
                 ("HMI", "supervisory", False): 0.62, ("HMI", "supervisory", True): 0.78,
                 ("PLC", "control", False): 0.62, ("PLC", "control", True): 0.90, ("RTU", "control", False): 0.62,
                 ("Switch", "control", False): 0.56}
        ok(all(R.detectability(t, k, e)[0] == v for (t, k, e), v in table.items()),
           "the rule gives 03-tuning-study.md §2.3's table exactly")
        ok(R.detectability("Other", "control", False)[0] is None and R.detectability("PLC", "other", False)[0] is None,
           "no rule score for an Other asset or an asset in an 'other' zone")

        # ---- 4. criticality from the plant's own conduits (§7 (a))
        from src.graph_model import load_graph, compute_criticality
        g = load_graph(TESTBED_DB)
        ok(plant_criticality(g, TESTBED_DB) == compute_criticality(g),
           "plant_criticality equals the frozen compute_criticality on the testbed, every component of every asset")
        renamed = copy.deepcopy(testbed)
        for sheet, cols in (("zones", ["zone"]), ("assets", ["zone"]), ("conduits", ["zone_a", "zone_b"])):
            for r in rows(renamed, sheet):
                for c in cols:
                    if r.get(c) == "Control":
                        r[c] = "Cell-A"
        _, rp = analyse(renamed, "build")
        rdb = build_db(rp, tmp / "renamed.db")
        rg = load_graph(rdb)
        pc, fc = plant_criticality(rg, rdb), compute_criticality(rg)
        plc = next(n for n in rg if rg.nodes[n]["name"] == "PLC-01")
        ok(fc[plc]["conduit_sl"] == 0.0 and abs(pc[plc]["conduit_sl"] - 6 / 7) < 1e-12,
           "with Control renamed, the frozen function gives PLC-01 a ConduitSL of 0 and plant_criticality 6/7")

        # ---- 5. every refusal of §5
        def broken(fn):
            wb = copy.deepcopy(testbed)
            fn(wb)
            return errors(wb)

        def expect(fn, text, what):
            errs = broken(fn)
            ok(any(text in e.message for e in errs), f"refused: {what}")

        def set_row(sheet, i, **kv):
            return lambda wb: rows(wb, sheet)[i].update(kv)

        expect(lambda wb: wb.pop("connections"), "is missing", "a missing sheet")
        expect(lambda wb: wb["assets"]["header"].remove("zone"), "column 'zone' is missing", "a missing column")
        expect(set_row("zones", 1, kind="dmzz"), "kind must be one of", "an unknown zone kind")
        expect(set_row("zones", 1, FR3=None), "all seven of FR1", "an incomplete FR set")
        expect(set_row("zones", 1, FR3="5"), "whole numbers 1–4", "an FR value outside 1–4")
        expect(set_row("zones", 1, kind="external"), "exactly one zone", "two external zones")
        expect(lambda wb: rows(wb, "zones").append(dict(rows(wb, "zones")[2])), "listed twice", "a duplicated zone")
        expect(set_row("assets", 0, name="Attacker"), "reserved", "an asset named Attacker")
        expect(lambda wb: rows(wb, "assets").append(dict(rows(wb, "assets")[0])), "listed twice", "a duplicated asset")
        expect(set_row("assets", 0, type="Router"), "type must be one of", "an unknown type")
        expect(set_row("assets", 0, zone="External"), "external zone", "an asset in the external zone")
        expect(set_row("assets", 0, zone="Nowhere"), "not in zones.csv", "an asset in an unknown zone")
        expect(set_row("assets", 6, process_share="1/0"), "not a number", "a process share that is not a number")
        expect(set_row("assets", 0, detectability="1.5"), "outside 0.0–1.0", "a detectability above 1")
        expect(set_row("conduits", 0, zone_b="External"), "two different zones", "a conduit from a zone to itself")
        expect(lambda wb: rows(wb, "conduits").append(dict(rows(wb, "conduits")[0])), "listed twice", "a duplicated conduit")
        expect(set_row("connections", 1, to="Nobody"), "not in assets.csv", "a connection to an unknown asset")
        expect(set_row("connections", 1, to="Outside"), "only be a 'from'", "a connection to Outside")
        expect(set_row("connections", 1, to="OT Firewall"), "two different assets", "a connection to itself")
        expect(lambda wb: rows(wb, "connections").append(dict(rows(wb, "connections")[1])), "listed twice",
               "a duplicated connection")
        expect(set_row("connections", 0, to="DMZ Jump Host"), "must end at a Firewall", "Outside to a non-firewall")
        expect(set_row("connections", 3, outside="yes"), "perimeter firewall", "an outside mark not from a perimeter firewall")
        errs = broken(lambda wb: wb["conduits"]["rows"].pop(3))
        ok(any("no conduit" in e.message and e.ref.get("missing_conduit") for e in errs),
           "refused: a connection across zones with no conduit, naming the conduit to add")
        expect(lambda wb: [rows(wb, "paths").remove(r) for r in [r for r in rows(wb, "paths") if r["path"] == "P3"][1:]],
               "at least two steps", "a path of one step")
        expect(lambda wb: [r.update(target="HMI") for r in rows(wb, "paths") if r["path"] == "P2"],
               "is not one of its steps", "a target that is not on its path")
        expect(set_row("paths", 0, asset="Nobody"), "not in assets.csv", "a path step at an unknown asset")
        expect(set_row("paths", 0, step="one"), "whole number", "a step number that is not a number")
        expect(set_row("paths", 1, step="1"), "same step number", "two steps with one number")
        expect(set_row("paths", 1, description="other"), "same on every row", "a path whose rows disagree")
        expect(set_row("asset_profiles", 0, runs=None), "blank", "a profile with a blank field")
        expect(lambda wb: rows(wb, "asset_profiles").pop(0), "has no profile", "an asset with no profile")
        expect(lambda wb: wb["plant_facts"].update(rows=[]), "at least one plant fact", "no plant fact")
        # added by the review (docs/04-plant-input-review.md)
        def twice(wb):
            text = to_csv("zones", rows(wb, "zones")).replace("FR7\n", "FR7,kind\n", 1)
            wb["zones"] = parse_csv(text, "zones")
        expect(twice, "named twice", "a column named twice (F13)")
        expect(lambda wb: rows(wb, "assets").append({"name": "DC-01", "type": "Other", "zone": "Supervisory",
                                                      "label": "Attacker"}), "reserved for the Attacker",
               "an Other asset labelled Attacker (F10)")
        expect(set_row("connections", 2, **{"from": None}), "'from' is blank", "a blank 'from', named as blank (F12)")
        expect(set_row("paths", 0, asset="Attacker"), "cannot be a step", "the Attacker node as a path step (F12)")

        # ---- 6. warnings
        def warned(fn, text, what):
            wb = copy.deepcopy(testbed)
            fn(wb)
            ok(not errors(wb) and any(text in w.message for w in warnings(wb)), f"warned: {what}")
        warned(lambda wb: rows(wb, "connections")[1].update(outside="yes"), "has no effect",
               "an outside mark on a DMZ asset")
        warned(lambda wb: rows(wb, "conduits").append({"zone_a": "OT DMZ", "zone_b": "Process", "description": None}),
               "no connection crosses", "a conduit no connection uses")
        warned(set_row("paths", 2, asset="PLC-02"), "uses no recorded connection", "a move with no recorded connection")
        warned(set_row("assets", 7, process_share="1/2"), "add up to", "process shares that do not add up to 1")
        # added by the review (docs/04-plant-input-review.md)
        warned(lambda wb: rows(wb, "connections").__setitem__(slice(None), [r for r in rows(wb, "connections")
                                                                           if r["from"] != "Outside"
                                                                           and r.get("outside") is None]),
               "no connection comes from Outside", "nothing connects from Outside (F11)")
        def extra(wb):
            text = to_csv("conduits", rows(wb, "conduits")).replace("Firewall rules", "Firewall rules,VPN", 1)
            wb["conduits"] = parse_csv(text, "conduits")
        warned(extra, "more cells than the header", "a row with more cells than the header (F13)")
        other = copy.deepcopy(testbed)
        rows(other, "assets").append({"name": "DC-01", "type": "Other", "zone": "Supervisory", "detectability": "0.5"})
        rows(other, "connections").append({"from": "DC-01", "to": "HMI"})
        rows(other, "asset_profiles").append({"name": "DC-01", "role": "r", "runs": "s", "routine_activity": "t"})
        oi, op = analyse(other, "build")
        dc = next(a for a in op.assets if a["name"] == "DC-01")
        ok(dc["detectability"] is None and any("value is ignored" in i.message for i in oi),
           "an Other asset with a detectability value gets no card, with a warning (F3)")
        given = copy.deepcopy(testbed)
        rows(given, "assets")[1]["detectability"] = "0.5"
        rows(given, "assets")[2]["type"] = "jump HOST"
        gi, gp = analyse(given, "build")
        ok(gp is not None and not [d for d in gp.defaults if d["what"] == "detectability"]
           and gp.assets[2]["detectability"] == 0.5 and gp.assets[2]["det_source"] == "given",
           "an analyst's own detectability is used and is not counted as a default (F17)")
        ok(gp.assets[3]["type"] == "Jump host", "a type in another case is read as the listed type (F14)")

        # ---- 7. defaults, on the example plant (§4.2-§4.4)
        ex = read_folder(PLANTS_DIR / "example-90001")
        issues, ep = analyse(ex, "build")
        ok(ep is not None and not [i for i in issues if i.level == "error"], "the example plant passes every check")
        slt = {z["name"]: (z["sl_t"], z["sl_t_default"]) for z in ep.zones}
        ok(slt["OT DMZ"] == ([3, 3, 3, 2, 3, 2, 1], True) and slt["Control"] == ([4, 4, 4, 2, 3, 3, 4], True)
           and slt["External"] == (None, False), "example: SL-T defaults are the testbed's vectors by zone kind")
        ctrl = [a for a in ep.assets if a["type"] in R.CONTROLLERS]
        ok(len(ctrl) == 4 and all(a["process_share"] == 1 / 4 for a in ctrl)
           and all(a["process_share"] is None for a in ep.assets if a not in ctrl),
           "example: equal process shares over its four controllers, none elsewhere")
        ok(all(a["purdue_level"] == next(z["purdue_level"] for z in ep.zones if z["name"] == a["zone"])
               for a in ep.assets[1:]), "example: every Purdue level is its zone's")
        ok({a["name"] for a in ep.assets if a["exposed"]} == {"Engineering WS-2", "PLC-02"}
           and next(a for a in ep.assets if a["name"] == "PLC-02")["detectability"] == 0.9,
           "example: the two exposed devices, and an exposed PLC's detectability is 0.90")

        # ---- 8. paths and profiles (§4.7, §4.8)
        gen = generate_paths(ep)
        committed = [{k: v for k, v in r.items()} for r in rows(ex, "paths")]
        ok([{k: v for k, v in r.items() if k != "route"} for r in gen["rows"]] == committed,
           f"example: its committed paths are exactly the generated ones ({gen['how']})")
        # the plant-specific copy of the profile templates equals the frozen ones where they work (F2)
        from src.tuning.profiles import profiles as frozen_profiles
        from src.plant_input.profiles import plant_profiles
        from src.plant_input.generate import route_net
        tnet = route_net(plant)
        tnet = {"machines": tnet["machines"], "edges": tnet["edges"]}
        recs0 = [json.loads(l) for l in (ROOT / "data/tuning/networks/networks.jsonl").read_text().splitlines() if l]
        nets = [tnet] + [{"machines": r["machines"], "edges": [tuple(e) for e in r["edges"]]} for r in recs0]
        ok(all(plant_profiles(n) == (frozen_profiles(n), {}) for n in nets),
           f"plant_profiles equals the frozen profiles() exactly, nothing blank, on the testbed and {len(nets) - 1} "
           "study networks (F2)")
        wide = copy.deepcopy(testbed)
        for k in range(4, 7):
            rows(wide, "assets").append({"name": f"PLC-0{k}", "type": "PLC", "zone": "Control"})
            rows(wide, "connections").append({"from": "HMI", "to": f"PLC-0{k}"})
        rows(wide, "assets").append({"name": "Engineering WS-3", "type": "Engineering workstation", "zone": "Supervisory"})
        rows(wide, "assets").append({"name": "Engineering WS-4", "type": "Engineering workstation", "zone": "Supervisory"})
        for w in ("Engineering WS-3", "Engineering WS-4"):
            rows(wide, "connections").append({"from": w, "to": "PLC-04"})
        _, wp = analyse(wide, "draft")
        wd = draft_profiles(wp)
        texts = [r[k] for r in wd["rows"] for k in ("role", "runs", "routine_activity") if r[k]]
        ok(all(r["role"] for r in wd["rows"]) and not any("  " in t or " ," in t for t in texts)
           and any("PLC-05 (routine activity)" in n for n in wd["notes"])
           and next(r for r in wd["rows"] if r["name"] == "PLC-06")["role"].startswith("A fifth controller"),
           "drafts on a plant with six PLCs and four workstations: every asset drafted, gaps left blank and named (F2)")
        dp = draft_profiles(plant)
        seedp = {r["name"]: r for r in rows(testbed, "asset_profiles")}
        ok(all(all(r[k] == seedp[r["name"]][k] for k in ("role", "runs", "routine_activity")) for r in dp["rows"]),
           "testbed: every profile draft equals the seed's text")
        from src.plant_input.workflow import profiles_as_drafted
        edited = copy.deepcopy(plant)
        edited.profiles["HMI"] = dict(edited.profiles["HMI"], runs="Siemens WinCC on Windows 10.")
        ok(len(profiles_as_drafted(plant)) == 10 and "HMI" not in profiles_as_drafted(edited)
           and len(profiles_as_drafted(edited)) == 9,
           "the build report lists every profile still word for word the draft, and drops one once edited")
        from src.tuning.routes import choose_paths, placements, ROUTE_IDS, paths_wanted, instantiate
        from src.tuning.generator import RandomDraws
        same = 0
        recs = [json.loads(l) for l in (ROOT / "data/tuning/networks/networks.jsonl").read_text().splitlines() if l]
        for rec in recs:
            net = {"machines": rec["machines"], "edges": [tuple(e) for e in rec["edges"]]}
            x = choose_paths(net, RandomDraws(random.Random(rec["k"])))["paths"]
            pls = {r: placements(net, r) for r in ROUTE_IDS}
            y = [instantiate(net, r, c, f"T{i}") for i, (r, c) in
                 enumerate(select(pls, ROUTE_IDS, paths_wanted(net), RandomDraws(random.Random(rec["k"]))), start=1)]
            same += x == y
        ok(same == len(recs) == 80, f"the round-robin makes the frozen choose_paths' choices on all {same} study networks")

        # ---- 9. the guard on what may be written
        try:
            build_db(plant, TESTBED_DB, overwrite=True)
            refused = False
        except BuildRefused:
            refused = True
        ok(refused, "the build refuses to write the testbed's database")
        try:
            build_db(plant, ROOT / "data" / "review" / "x.db")
            refused = False
        except BuildRefused:
            refused = True
        ok(refused, "the build refuses to write under data/review/")

        # ---- 10. the CSV form keeps every value
        again = {s: parse_csv(to_csv(s, rows(testbed, s)), s) for s in testbed if not s.startswith("_")}
        ok(all(rows(again, s) == [{c: r.get(c) for c in again[s]["header"]} for r in rows(testbed, s)] for s in again),
           "writing and reading the sheets keeps every value")

        # ---- 11. the API's plant endpoints (§12)
        import src.api.main as api
        from fastapi import HTTPException
        name = "selftest-plant"
        shutil.rmtree(PLANTS_DIR / name, ignore_errors=True)
        before = api.DB_PATH
        try:
            listed = {p["name"] for p in api.list_plants()["plants"]}
            ok({"testbed", "template", "example-90001"} <= listed, "API: GET /plants lists the committed workbooks")
            try:
                api.put_plant("testbed", api.WorkbookPayload(sheets=api.get_plant("testbed")["sheets"]))
                code = None
            except HTTPException as e:
                code = e.status_code
            ok(code == 409, "API: the testbed's workbook is read-only")
            try:
                api.put_plant("Testbed", api.WorkbookPayload(sheets={}))
                code = None
            except HTTPException as e:
                code = e.status_code
            ok(code == 409, "API: read-only in any case, as Windows folder names ignore case (F9)")
            try:
                api.get_plant("../data")
                code = None
            except HTTPException as e:
                code = e.status_code
            ok(code == 422, "API: a plant name cannot reach outside data/plants/")
            api.copy_plant("testbed", to=name)
            try:
                api.import_plant(name, api.ImportPayload(sheets={"plant_facts": "fact\nShifts 06:00\ufffd14:00\n"}))
                code = None
            except HTTPException as e:
                code = e.status_code
            ok(code == 422 and "\ufffd" not in (PLANTS_DIR / name / "plant_facts.csv").read_text(encoding="utf-8"),
               "API: an import with characters the browser could not read is refused, and nothing is written (F8)")
            ok(api._stage({"zones": {}, "paths": {}}, None) == "build",
               "API: the checks move to the build stage once either drafted sheet exists (F5)")
            res = api.check_plant(name)
            ok(res["ok"] and res["stage"] == "build", "API: a copy of the testbed checks clean")
            d = api.draft_plant(name)
            ok(d["ok"] and len({r["path"] for r in d["paths"]}) == 12, "API: draft generates the testbed's 12 placements")
            out = api.build_plant(name)
            ok(out["ok"] and out["report"]["counts"]["candidates"] == 10, "API: build writes the plant's database")
            info = api.set_database(api.DatabasePayload(plant=name))
            ok(info["plant"] == name and not info["testbed"], "API: POST /database switches to the plant")
            gr = api.get_graph()
            ok([z["name"] for z in gr["zones"]] == ["External", "OT DMZ", "Supervisory", "Control", "Process"],
               "API: GET /graph returns the zones in order")
            ok(api.explanations_valid(), "API: explanations stay available on a plant with the testbed's conduits")
            try:
                api.optimize(api.OptimizePayload(method="proposed_greedy", budget=2))
                code = None
            except HTTPException as e:
                code = e.status_code
            ok(code == 400, "API: the optimiser refuses a plant whose cards no one has reviewed")
            # Screen 3 answers survive a rebuild where the card's facts are unchanged
            pdb = PLANTS_DIR / name / "plant.db"
            c = sqlite3.connect(pdb)
            for n in ("Historian", "HMI"):
                c.execute("UPDATE candidate_locations SET criterion_decoy_exists='yes', human_confirmed=1, "
                          "human_reason='selftest' WHERE asset_id=(SELECT asset_id FROM assets WHERE name=?)", (n,))
            c.commit()
            c.close()
            sheets = api.get_plant(name)["sheets"]
            for r in sheets["asset_profiles"]:
                if r["name"] == "HMI":
                    r["runs"] = r["runs"] + " Changed by the self-test."
            api.put_plant(name, api.WorkbookPayload(sheets=sheets))
            out = api.build_plant(name)
            ok(out["report"]["review_carried"] == {"kept": ["Historian"], "reopened": ["HMI"]},
               "API: a rebuild keeps the Historian's answers and reopens the HMI, whose facts changed")
            # the review tool's guard (§7 (c))
            r1 = subprocess.run([sys.executable, str(ROOT / "scripts/review_io.py"), "export", "--db", str(pdb)],
                                capture_output=True, text=True)
            ok(r1.returncode != 0 and "data/review" in (r1.stdout + r1.stderr),
               "review tool: a plant's review is refused under data/review/")
            r2 = subprocess.run([sys.executable, str(ROOT / "scripts/review_io.py"), "export", "--db", str(pdb),
                                 "--out", str(tmp / "review.csv")], capture_output=True, text=True)
            ok(r2.returncode == 0 and (tmp / "review.csv").exists(), "review tool: a plant's review exports with --out")
            # renamed zones: explanations refused
            sheets = api.get_plant(name)["sheets"]
            for sheet, cols in (("zones", ["zone"]), ("assets", ["zone"]), ("conduits", ["zone_a", "zone_b"])):
                for r in sheets[sheet]:
                    for cc in cols:
                        if r.get(cc) == "Control":
                            r[cc] = "Cell-A"
            api.put_plant(name, api.WorkbookPayload(sheets=sheets))
            api.build_plant(name)
            ok(not api.explanations_valid(), "API: explanations are refused on a plant whose conduits differ")
        finally:
            api.DB_PATH = before
            shutil.rmtree(PLANTS_DIR / name, ignore_errors=True)
        ok(api.DB_PATH == before, "API: the database is the testbed's again")

        r3 = subprocess.run([sys.executable, str(ROOT / "scripts/plant_import.py"), "draft",
                             str(PLANTS_DIR / "testbed"), "--max-paths", "0"], capture_output=True, text=True)
        ok(r3.returncode == 1 and "--max-paths" in r3.stdout and not (PLANTS_DIR / "testbed" / "paths.draft.csv").exists(),
           "plant_import.py refuses --max-paths below 1 (F18)")

        good, why = frozen_hashes_match()
        ok(good, f"every frozen file still matches after the test {why}")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print(f"\nALL {len(PASSED)} PLANT INPUT CHECKS PASSED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
