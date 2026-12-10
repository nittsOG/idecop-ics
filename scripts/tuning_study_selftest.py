"""Self-tests for the tuning study's measures, runner, freeze tool, Stage 2 and technique table (batch B2b; D52).

    python scripts/tuning_study_selftest.py        # short summary here; full log in data/tuning/selftest-B2b.log

Needs the testbed database (data/deception_placement.db). Every measure here is
computed on the testbed or on self-test networks (seeds from 90101), never on a
study network (plan §9): the study's seeds 50001-50080 are not generated, and
the trial networks 90001-90005 are not used.
"""
import argparse
import contextlib
import importlib.util
import io as _io
import itertools
import json
import math
import re
import shutil
import sqlite3
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.evaluation.simulation import evaluate_placement  # noqa: E402
from src.graph_model import DB_PATH, candidates_or_exit  # noqa: E402
from src.tuning import PLAN  # noqa: E402
from src.tuning import freeze as fz  # noqa: E402
from src.tuning import measures as M  # noqa: E402
from src.tuning import runio as rio  # noqa: E402
from src.tuning.export import canonical, record, to_sqlite  # noqa: E402
from src.tuning.generator import generate  # noqa: E402
from src.tuning.routes import CATALOGUE_LABELS, ROUTES, declared_tactics, instantiate, placements  # noqa: E402
from src.tuning.stage2 import route_graph as s2_graph, stage2_paths  # noqa: E402

LOG = ROOT / "data" / "tuning" / "selftest-B2b.log"
SEEDS = range(90101, 90121)          # self-test networks for the measure checks
results, lines = [], []

# ATT&CK v20.1 tactics of the techniques in the table (sources.md #1097: the ICS and
# Enterprise STIX bundles, collection version 20.1 of 5 November 2026, read again in B2b).
ATTACK_TACTICS = {
    "T0847": ("Replication Through Removable Media", {"Initial Access"}),
    "T0836": ("Modify Parameter", {"Impair Process Control"}),
    "T0822": ("External Remote Services", {"Initial Access"}),
    "T0823": ("Graphical User Interface", {"Execution"}),
    "T0831": ("Manipulation of Control", {"Impact"}),
    "T0886": ("Remote Services", {"Initial Access", "Lateral Movement"}),
    "T1692.001": ("Unauthorized Message: Command Message", {"Evasion", "Impair Process Control"}),
    "T1078": ("Valid Accounts", {"Stealth", "Persistence", "Privilege Escalation", "Initial Access"}),
    "T0843": ("Program Download", {"Lateral Movement"}),
    "T0883": ("Internet Accessible Device", {"Initial Access"}),
    "T0801": ("Monitor Process State", {"Collection"}),
    "T0809": ("Data Destruction", {"Inhibit Response Function"}),
}
# The five steps with no technique matching the declared label (tasks/B2b-techniques.md),
# labelled as the user decided (D52).
RELABELLED = {("R07", 2), ("R07", 3), ("R09", 3), ("R12", 2), ("R13", 2)}


def log(s=""):
    lines.append(s)


def check(name, ok, detail=""):
    results.append((name, bool(ok)))
    log(f"{'PASS' if ok else 'FAIL'}  {name}" + (f"  [{detail}]" if detail else ""))


def load_script(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def selftest_ctx(k, workdir, cands="path_rule"):
    net = generate(k)
    db = to_sqlite(net, Path(workdir) / f"{k}.db")
    rec = json.loads(canonical(record(net)))
    return M.network_context(db, rio.path_rule_set(rec)), rec, db


# ------------------------------------------------------------------ technique table
def test_techniques():
    log("\n== Technique names on the eight catalogue routes (G1; D52)")
    cat = (ROOT / "docs" / "03-attack-catalogue.md").read_text(encoding="utf-8")
    sections = {}
    for m in re.finditer(r"^### (I\d\d)(?:–I\d\d)?\. .*?(?=^### |^## |\Z)", cat, flags=re.M | re.S):
        sections[m.group(1)] = m.group(0)
    route_rows = dict(re.findall(r"^\| (R\d\d) \| [^|]+ \| [^|]+ \| ([^|]+) \|", cat, flags=re.M))
    bad_src, bad_tac, bad_backing, bad_len = [], [], [], []
    for r, labels in CATALOGUE_LABELS.items():
        if len(labels) != len(ROUTES[r]["steps"]):
            bad_len.append(r)
        for i, (tactic, tid, tname, src) in enumerate(labels, 1):
            inc, step = src.split(".")
            sec = sections.get(inc, "")
            items = dict(re.findall(r"^  (\d+)\. (.*)$", sec, flags=re.M))
            if f"{tid} {tname}" not in items.get(step, ""):
                bad_src.append(f"{r}.{i}")
            if ATTACK_TACTICS.get(tid, ("", set()))[0] != tname or tactic not in ATTACK_TACTICS[tid][1]:
                bad_tac.append(f"{r}.{i}")
            if f"({inc}" not in route_rows.get(r, "") and not (inc == "I20" and "I20" in route_rows.get(r, "")):
                bad_backing.append(f"{r}.{i}")
    check("eight routes, one label per step", set(CATALOGUE_LABELS) == {"R02", "R07", "R08", "R09", "R10", "R11",
                                                                     "R12", "R13"} and not bad_len, ",".join(bad_len))
    check("every technique ID and name is in the catalogue's numbered movement it cites", not bad_src, ",".join(bad_src))
    check("every cited incident backs that route in the catalogue's §1", not bad_backing, ",".join(bad_backing))
    check("every step's tactic is among its technique's ATT&CK v20.1 tactics", not bad_tac, ",".join(bad_tac))
    check("Oldsmar (I11, unconfirmed) is cited nowhere", all(not s[3].startswith("I11.") for v in CATALOGUE_LABELS.values()
                                                             for s in v))
    # Which steps keep the declared label: all but the five relabelled ones.
    net = generate(90101)
    diff = set()
    for r, labels in CATALOGUE_LABELS.items():
        pls = placements(net, r)
        if not pls:
            continue
        seq = [pls[0][i] for i in [list(dict.fromkeys(ROUTES[r]["steps"])).index(s) for s in ROUTES[r]["steps"]]]
        for i, (d, l) in enumerate(zip(declared_tactics(net, r, seq), labels), 1):
            if d != l[0]:
                diff.add((r, i))
    seen = {r for r in CATALOGUE_LABELS if placements(net, r)}
    check("labels differ from the declared tactics only on the five steps D52 records",
          diff == {x for x in RELABELLED if x[0] in seen}, str(sorted(diff)))
    ok = True
    for k in SEEDS:
        n = generate(k)
        for p in n["paths"]:
            if p["route"] in CATALOGUE_LABELS:
                want = [(t, i, nm) for t, i, nm, _ in CATALOGUE_LABELS[p["route"]]]
                got = [(s["tactic"], s["technique_id"], s["technique_name"]) for s in p["steps"]]
                ok &= got == want
    check("generated paths carry the table's labels (20 self-test networks)", ok)


# ------------------------------------------------------------------ measures against Phase D
def test_against_phase_d():
    log("\n== Measures against Phase D's own code on the testbed (default weights)")
    ev = load_script("evaluate")
    pd = ev.load_context()
    ctx = M.network_context(DB_PATH, candidates_or_exit(DB_PATH))
    check("same candidates and paths as Phase D", ctx["candidates"] == sorted(pd["candidates"])
          and [p["asset_sequence"] for p in ctx["paths"]] == [p["asset_sequence"] for p in pd["paths"]])
    pops = {"primary": ctx["population"]}
    w = M.DEFAULT
    for B in M.BUDGETS:
        for method, ours in (("greedy", "greedy"), ("centrality", "centrality_directed"),
                             ("coverage_max", "coverage_max")):
            ref = ev.evaluate_cell(pd, method, B, w, pops)
            c = M.cell(ctx, ours, B, w)
            same = (abs(ref["lopo"]["hits"] - c["hits_fixed"]) < 1e-12
                    and abs(ref["sim"]["primary"]["detection"] - c["detection"]) < 1e-12
                    and abs(ref["sim"]["primary"]["earliness"] - c["earliness"]) < 1e-12)
            if method != "coverage_max":
                same &= ref["placements"][0] == c["placement"]
            check(f"B={B} {method}: fixed form and simulation equal Phase D's", same,
                  f"hits {ref['lopo']['hits']} vs {c['hits_fixed']}")


def test_properties():
    log("\n== Properties on self-test networks 90101-90120 (path-rule candidates)")
    td = tempfile.mkdtemp()
    pf_le_fx, var_ge, rnd_ok, dirs, conduit_ok = True, True, True, [], True
    try:
        for k in SEEDS:
            ctx, rec, db = selftest_ctx(k, td)
            for B in M.BUDGETS:
                for m in ("centrality_undirected", "centrality_directed", "random"):
                    pf = M.lopo(ctx, m, B, M.DEFAULT, "per_fold")["hits"]
                    fx = M.lopo(ctx, m, B, M.DEFAULT, "fixed")["hits"]
                    pf_le_fx &= pf <= fx + 1e-12
                for w in (M.DEFAULT, (1.0, 3.0, 0.0, 3.0, 0.5)):
                    g, v = M.cell(ctx, "greedy", B, w), M.cell(ctx, "variant", B, w)
                    for key in ("caught_per_fold", "caught_fixed", "detection", "earliness"):
                        var_ge &= v[key] >= g[key] - 1e-12
                    var_ge &= v["placed"] >= g["placed"]
                pls = M.all_placements(ctx["candidates"], B)
                rnd_ok &= len(pls) == math.comb(len(ctx["candidates"]), min(B, len(ctx["candidates"])))
                direct = sum(evaluate_placement(x, ctx["population"])["detection"] for x in pls) / len(pls)
                rnd_ok &= abs(M.cell(ctx, "random", B)["detection"] - direct) < 1e-12
    finally:
        shutil.rmtree(td)
    check("per-fold form never gives centrality (both) or random more held-out catches than fixed (D51 item 16)",
          pf_le_fx)
    check("the variant never scores below greedy, and places at least as many decoys", var_ge)
    check("random: every placement of min(B, |L|) enumerated; its mean is the exact expectation", rnd_ok)

    # The variant's tie rule: completions over a tied cut-off, equally weighted.
    ctx = {"central_undirected": {1: 0.5, 2: 0.2, 3: 0.2, 4: 0.2, 5: 0.0}, "crit": {}, "risk": {}}
    orig = M.greedy_place
    try:
        M.greedy_place = lambda c, cands, paths, B, w: set()
        got = M.variant_place(ctx, [1, 2, 3, 4, 5], [], 2, M.DEFAULT)
    finally:
        M.greedy_place = orig
    check("variant fill: ties at the cut-off give every completion", sorted(sorted(x) for x in got)
          == [[1, 2], [1, 3], [1, 4]])

    # B2a's note: the conduit check refuses a testbed database whose conduits differ.
    td = tempfile.mkdtemp()
    try:
        net = generate(90101)
        db = to_sqlite(net, Path(td) / "n.db")
        alt = Path(td) / "testbed-copy.db"
        shutil.copy(DB_PATH, alt)
        c = sqlite3.connect(alt)
        c.execute("DELETE FROM conduits WHERE zone_a_id = (SELECT zone_id FROM zones WHERE name = 'Supervisory') "
                  "AND zone_b_id = (SELECT zone_id FROM zones WHERE name = 'Control')")
        c.commit()
        c.close()
        try:
            M.network_context(db, [2, 3], testbed_db=alt)
            conduit_ok = False
        except M.ConduitMismatch:
            pass
        conduit_ok &= M.network_context(db, [2, 3])["candidates"] == [2, 3]
    finally:
        shutil.rmtree(td)
    check("compute_criticality's conduit source: equal on generated networks, a mismatch refused (B2a's note)",
          conduit_ok)


def test_verdict_and_choice():
    log("\n== Sign test, interval and the choice rule")
    p27 = M.sign_test(27, 13)
    p21 = M.sign_test(21, 9)
    check("27 of 40 untied gives p = 0.038; 21 of 30 gives 0.043 (D51 item 12)",
          round(p27, 3) == 0.038 and round(p21, 3) == 0.043, f"{p27:.5f}, {p21:.5f}")
    check("26 of 40 is not significant; 20 of 30 is not", M.sign_test(26, 14) >= 0.05 and M.sign_test(20, 10) >= 0.05)
    need = PLAN["verdict"]["needed_one_way_of_untied"]
    check("wins needed match plan.json (40: 27, 30: 21)", M.needed_one_way(40) == need["40"] and
          M.needed_one_way(30) == need["30"])
    check("exact binomial tail: P(X >= 0) = 1, P(X >= n) = 2^-n", M.binom_tail_ge(10, 0) == 1.0
          and M.binom_tail_ge(10, 10) == 2 ** -10)
    vals = [i / 10 for i in range(40)]
    iv = M.median_interval(vals)
    j = iv["ranks"][0]
    nxt = 1 - 2 * sum(math.comb(40, i) for i in range(j + 1)) / 2 ** 40
    check("median interval: order statistics with coverage >= 95%, the narrowest such", iv["coverage"] >= 0.95
          and nxt < 0.95 and iv["low"] == vals[j - 1] and iv["high"] == vals[40 - j], f"ranks {iv['ranks']}")
    d = [0.1] * 27 + [-0.1] * 13
    v = M.verdict(d, [0.3] * 40, [0.3] * 40)
    check("verdict: 27 better of 40, equal exposure -> improves", v["outcome"] == "improves")
    v = M.verdict(d, [0.4] * 40, [0.3] * 40)
    check("verdict: the same with higher exposure -> improves, with more exposure",
          v["outcome"] == "improves, with more exposure")
    check("verdict: 13 better, 27 worse -> worsens", M.verdict([-x for x in d], [0.3] * 40, [0.3] * 40)["outcome"]
          == "worsens")
    check("verdict: all tied (the default chosen) -> no difference detected",
          M.verdict([0.0] * 40, [0.3] * 40, [0.3] * 40)["outcome"] == "no difference detected")
    check("verdict: losses under 0.01 counted", M.verdict([-0.005, -0.02, 0.0, 0.1], [0] * 4, [0] * 4)
          ["small_losses"] == 1)

    ws = M.grid()
    check("grid: 750 weightings, the default among them, (alpha, beta, gamma, delta, epsilon) order",
          len(ws) == 750 and M.DEFAULT in ws and ws[0] == (0.0, 0.0, 0.0, 0.0, 0.0))
    d_i = ws.index(M.DEFAULT)
    score = [0.5] * 750
    expo = [0.3] * 750
    hi = ws.index((1.0, 3.0, 3.0, 0.0, 0.0))
    score[hi], expo[hi] = 0.9, 0.5          # best, but more exposed than the default
    ok_i = ws.index((1.0, 2.0, 1.0, 1.0, 0.1))
    score[ok_i] = 0.7
    c = M.choose(ws, score, expo)
    check("choice: the cap excludes a more exposed weighting; the risk-blind choice takes it",
          tuple(c["chosen"]["weights"]) == ws[ok_i] and tuple(c["risk_blind"]["weights"]) == ws[hi] and c["cap_binds"])
    score = [0.5] * 750
    a, b = ws.index((1.0, 1.0, 1.0, 0.5, 0.1)), ws.index((1.0, 1.0, 0.5, 1.0, 0.1))
    score[a] = score[b] = 0.8
    c = M.choose(ws, score, [0.3] * 750)
    check("choice: ties within 1e-9 go to the least L1 distance, then the smallest tuple",
          tuple(c["chosen"]["weights"]) == min(ws[a], ws[b]))
    score = [0.5] * 750
    score[ws.index((1.0, 1.0, 1.0, 1.0, 0.5))] = 0.5 + 5e-10
    c = M.choose(ws, score, [0.3] * 750)
    check("choice: a gain under 1e-9 does not beat the default", c["chosen_is_default"])
    check("the default always qualifies under the cap", M.choose(ws, [0.1] * 750, [0.3] * 750)["chosen_is_default"]
          and d_i >= 0)


def test_freeze():
    log("\n== Freeze tool")
    td = Path(tempfile.mkdtemp())
    try:
        (td / "a.txt").write_text("a")
        (td / "b.txt").write_text("b")
        man = td / "m.json"
        fz.write("code", ["a.txt"], root=td, manifest=man)
        refused = False
        try:
            fz.write("code", ["a.txt"], root=td, manifest=man)
        except SystemExit:
            refused = True
        check("write refuses when the manifest exists", refused)
        fz.add("data", ["b.txt"], root=td, manifest=man)
        m = json.loads(man.read_text())
        check("add records a new file and its stage", set(m["files"]) == {"a.txt", "b.txt"}
              and [h["stage"] for h in m["history"]] == ["code", "data"])
        (td / "b.txt").write_text("changed")
        check("check finds a changed file", fz.check(None, root=td, manifest=man) == ["changed b.txt"])
        refused = False
        try:
            fz.add("again", ["b.txt"], root=td, manifest=man)
        except SystemExit:
            refused = True
        check("add refuses while a frozen file has changed", refused)
        (td / "b.txt").write_text("b")
        check("check passes again once restored", fz.check(None, root=td, manifest=man) == [])
        check("the code list names every study module and script, and Phase D's manifest",
              all((ROOT / f).exists() for f in fz.STUDY_CODE + fz.PHASE_D_READ + fz.OTHER_READ)
              and "data/freeze/manifest.json" in fz.OTHER_READ
              and all(f in fz.STUDY_CODE for f in ("src/tuning/measures.py", "scripts/tuning_run.py",
                                                   "scripts/tuning_score.py", "data/tuning/plan.json")))
        pd = json.loads((ROOT / "data" / "freeze" / "manifest.json").read_text())["files"]
        check("every Phase D file the study reads is in Phase D's own manifest",
              all(f in pd for f in fz.PHASE_D_READ))
    finally:
        shutil.rmtree(td)


def test_runner():
    log("\n== Runner: guards, resume, and a run end to end on self-test networks")
    tr = load_script("tuning_run")

    def refused(fn):
        try:
            with contextlib.redirect_stdout(_io.StringIO()):
                fn()
        except SystemExit:
            return True
        return False
    ns = argparse.Namespace
    check("study stages refuse without the right batch",
          all(refused(lambda s=s, b=b: tr.guard(s, b, "L")) for s, b in
              (("tune", None), ("tune", "B2b"), ("test", "B4"), ("stage2", "B3"), ("verdict", "V1"))))
    real_load = tr.fz.load

    def no_manifest(*a, **k):
        raise fz.FreezeError("no manifest (self-test)")
    tr.fz.load = no_manifest
    try:
        check("with the right batch, a study stage refuses when nothing is frozen",
              refused(lambda: tr.guard("tune", "B3", "L")))
    finally:
        tr.fz.load = real_load
    check("timing refuses study and trial seeds", refused(lambda: tr.cmd_timing(ns(stage="tune", seeds="50001-50002",
                                                                                     out=None, max_minutes=9)))
          and refused(lambda: tr.cmd_timing(ns(stage="tune", seeds="90001-90005", out=None, max_minutes=9))))
    empty = Path(tempfile.mkdtemp())
    real_run = tr.io.Run
    tr.io.Run = lambda run_id, root=empty: real_run(run_id, root=root)
    try:
        check("test refuses with no choice", refused(lambda: tr.load_choice(False, "L")))
    finally:
        tr.io.Run = real_run
        shutil.rmtree(empty)

    root = Path(tempfile.mkdtemp())
    try:
        ks_t, ks_s = [90121, 90122, 90123], [90124, 90125]
        pr = lambda k, rec: rio.path_rule_set(rec)  # noqa: E731
        weights = M.grid()[::25] + [M.DEFAULT]       # a reduced grid keeps the self-test short
        run = rio.Run("tune-path_rule", root=root)
        job = lambda c, r, i: {"k": r["k"], "inputs": i, **M.tune_network(c, weights)}  # noqa: E731
        done1, fin1 = tr.stage_networks(ks_t, job, None, pr, run, 1e-9)
        check("a command stops at its time limit after one network and says so", done1 == [90121] and not fin1)
        done2, fin2 = tr.stage_networks(ks_t, job, None, pr, run, 9)
        check("the same command resumes at the next network and finishes", done2 == [90122, 90123] and fin2)
        f = run.netdir / "90122.json"
        saved = json.loads(f.read_text())
        saved["inputs"]["candidates"] = [1]
        f.write_text(json.dumps(saved))
        check("a saved network computed from other inputs is refused on resume",
              refused(lambda: tr.stage_networks(ks_t, job, None, pr, run, 9)))
        saved["inputs"]["candidates"] = rio.path_rule_set(json.loads(canonical(record(generate(90122)))))
        f.write_text(json.dumps(saved))
        with contextlib.redirect_stdout(_io.StringIO()):
            h = tr.cmd_choose(ns(set="path_rule", cut60=False), root=root, ks=ks_t)
        choice = json.loads((run.dir / "choice.json").read_text())
        check("choose writes choice.json with its hash recorded in run.json",
              rio.Run("tune-path_rule", root=root).load_record()["choice_sha256"] == h and "chosen" in choice)
        check("choose refuses a second time", refused(lambda: tr.cmd_choose(ns(set="path_rule", cut60=False),
                                                                             root=root, ks=ks_t)))
        trun = rio.Run("test-path_rule", root=root)
        _, fin = tr.stage_networks(ks_s, lambda c, r, i: tr.test_job(c, r, i, choice), None, pr, trun, 9,
                                   {"choice_sha256": h})
        with contextlib.redirect_stdout(_io.StringIO()):
            tr.cmd_verdict(ns(set="path_rule", cut60=False), root=root, ks=ks_s)
        res = json.loads(trun.results.read_text())
        check("test and verdict run end to end; the verdict names one of the four outcomes",
              fin and res["primary"]["outcome"] in PLAN["verdict"]["outcomes"]
              and res["greedy_vs_exhaustive_f"]["cells"] == 2 * 3 * 4)
        check("verdict refuses a second time", refused(lambda: tr.cmd_verdict(ns(set="path_rule", cut60=False),
                                                                               root=root, ks=ks_s)))
        tnet = json.loads((trun.netdir / "90124.json").read_text())
        check("each test network records its inputs (network line, candidates, choice hash)",
              set(tnet["inputs"]) == {"network_line_sha256", "candidates", "choice_sha256"})
    finally:
        shutil.rmtree(root)


def test_stage2():
    log("\n== Stage 2's route-rule paths (self-test seeds)")
    import networkx as nx
    ok_valid, ok_det, ok_count, ok_distinct = True, True, True, True
    for k in SEEDS:
        rec = json.loads(canonical(record(generate(k))))
        a, b = stage2_paths(rec, selftest=True), stage2_paths(rec, selftest=True)
        ok_det &= a == b
        u = s2_graph(rec)
        types = {m["asset_id"]: m["type"] for m in rec["machines"]}
        ok_count &= len(a["paths"]) == min(len(rec["paths"]), a["routes_available"])
        seqs = [tuple(p["asset_sequence"]) for p in a["paths"]]
        ok_distinct &= len(set(seqs)) == len(seqs)
        for s in seqs:
            ok_valid &= (types[s[0]] in ("Firewall", "Jump host", "Engineering workstation")
                         and types[s[-1]] in ("PLC", "RTU", "Historian") and len(set(s)) == len(s)
                         and all(u.has_edge(x, y) for x, y in zip(s, s[1:]))
                         and len(s) - 1 <= nx.shortest_path_length(u, s[0], s[-1]) + 1
                         and "Attacker" not in (types[x] for x in s))
    check("every path: entry to controller or historian, loop-free, on recorded connections, <= shortest + 1",
          ok_valid)
    check("as many paths as the network has written paths (or every route)", ok_count)
    check("no path repeats on a network; the draw is deterministic", ok_distinct and ok_det)
    refusedd = False
    try:
        stage2_paths({"k": 90001, "paths": [], "machines": [], "edges": []})
    except ValueError:
        refusedd = True
    check("Stage 2 draws only study networks (52000 + k) or self-test seeds from 90101", refusedd)


def test_score_limit():
    log("\n== Laptop scoring: the time limit (10-minute rule)")
    ts = load_script("tuning_score")
    from src.tuning.export import packet
    td = Path(tempfile.mkdtemp())
    try:
        (td / "packets").mkdir()
        for k in (90126, 90127):
            net = generate(k)
            db = to_sqlite(net, td / f"{k}.db")
            (td / "packets" / f"{k}.json").write_text(json.dumps(packet(net, db)), encoding="utf-8")
        packets = ts.load_packets(td / "packets")
        t = [0.0]

        def clock():
            return t[0]

        def gen(messages):
            t[0] += 30.0      # each card "takes" 30 s
            return ('{"' + '": "Yes", "'.join(["Malice fidelity", "Interaction", "Feasibility", "Intel value"])
                    + '": "Yes"}')
        quiet = lambda *a, **k: None  # noqa: E731
        n1 = packets[0][1]["n_cards"]
        limit = n1 * ts.FIRST_CARD_ESTIMATE + 1.0
        r1 = ts.score_packets(packets, td / "out", gen, "stand-in", "x", log=quiet, max_seconds=limit, clock=clock)
        check("stops before a network that would pass the limit, and lists what is left",
              r1["stopped_at_limit"] and r1["scored_now"] == [packets[0][1]["network"]] and len(r1["remaining"]) == 1)
        r2 = ts.score_packets(packets, td / "out", gen, "stand-in", "x", log=quiet, max_seconds=None, clock=clock)
        check("the same command resumes and finishes", not r2["stopped_at_limit"]
              and r2["scored_now"] == [packets[1][1]["network"]])
    finally:
        shutil.rmtree(td)


def main():
    if not DB_PATH.exists():
        raise SystemExit(f"No testbed database at {DB_PATH}. Build it first (scripts/setup.py).")
    for t in (test_techniques, test_against_phase_d, test_properties, test_verdict_and_choice, test_freeze,
              test_runner, test_stage2, test_score_limit):
        try:
            t()
        except Exception as e:      # a crash is a failure, logged, not a silent stop
            check(f"{t.__name__} ran without an error", False, f"{type(e).__name__}: {e}")
    n_pass = sum(ok for _, ok in results)
    head = [f"tuning_study_selftest: {n_pass} of {len(results)} checks passed",
            "Measures computed on the testbed and self-test networks 90101-90127 only; no study network."]
    LOG.write_text("\n".join(head + lines) + "\n", encoding="utf-8", newline="\n")
    print(head[0] + f" (full log: {LOG.relative_to(ROOT)})")
    for name, ok in results:
        if not ok:
            print(f"FAIL  {name}")
    print("ALL TUNING STUDY CHECKS PASSED" if n_pass == len(results) else "SOME CHECKS FAILED")
    sys.exit(0 if n_pass == len(results) else 1)


if __name__ == "__main__":
    main()
