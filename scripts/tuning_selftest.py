"""Self-tests for the tuning study's generator, packets and scoring script (batch B2a; D51 items 3-7).

    python scripts/tuning_selftest.py              # short summary here; full log in data/tuning/selftest-B2a.log

Needs the testbed database (data/deception_placement.db, built by scripts/setup.py
or from data/schema.sql and data/seed.sql). Computes no measure on any network:
no F, no greedy, no evaluation measure (plan §9). Crit is computed on the
testbed only, by Phase D's frozen functions, as D51 item 5 requires. Generated
networks use self-test seeds from 90001; no study network is generated.
"""
import csv
import json
import random
import re
import sqlite3
import sys
import tempfile
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.graph_model import DB_PATH, compute_criticality, load_attack_paths, load_graph  # noqa: E402
from src.plausibility import passes  # noqa: E402
from src.plausibility import prompt as pp  # noqa: E402
from src.tuning import PLAN, TYPES  # noqa: E402
from src.tuning import export as ex  # noqa: E402
from src.tuning.generator import (PROTOCOL, ForcedDraws, RandomDraws, build_topology, generate,  # noqa: E402
                                  network_rng, testbed_topology)
from src.tuning.profiles import PLANT_FACTS, profiles  # noqa: E402
from src.tuning.routes import ROUTE_IDS, ROUTES, TEMPLATES, instantiate, placements  # noqa: E402

LOG = ROOT / "data" / "tuning" / "selftest-B2a.log"
N_SEEDS = 300            # generator invariants over seeds 90001-90300
results, lines = [], []


def log(s=""):
    lines.append(s)


def check(name, ok, detail=""):
    results.append((name, bool(ok)))
    log(f"{'PASS' if ok else 'FAIL'}  {name}" + (f"  [{detail}]" if detail else ""))


def testbed_db():
    if not DB_PATH.exists():
        raise SystemExit(f"No testbed database at {DB_PATH}. Build it first (scripts/setup.py).")
    return sqlite3.connect(DB_PATH)


# ---------------------------------------------------------------- plan and spec
def test_plan():
    log("\n== plan.json against 03-tuning-study.md")
    spec = (ROOT / "docs" / "03-tuning-study.md").read_text(encoding="utf-8")
    w = PLAN["weights"]
    grid = len(w["alpha"]) * len(w["beta"]) * len(w["gamma"]) * len(w["delta"]) * len(w["epsilon"])
    check("grid size 750", grid == 750 == w["combinations"], str(grid))
    n = PLAN["networks"]
    check("80 networks, 1-40 tune, 41-80 test", n["total"] == 80 and n["tuning"] == [1, 40] and n["test"] == [41, 80])
    check("paths 7, or 8 at 15+ machines", (PLAN["paths"]["per_network"], PLAN["paths"]["per_network_if_machines_at_least_15"],
                                            PLAN["paths"]["machines_threshold"]) == (7, 8, 15))
    check("trial networks 90001-90005, inside the self-test seeds",
          n["trial_networks_lt_vt"] == [90001, 90005] and n["selftest_seeds_from"] == 90001)
    # The route table of spec §3: steps and target per route.
    rows = dict(re.findall(r"^\| (R\d\d) \| ([^|]+) \|", spec, flags=re.M))
    letters = {"W": "W", "P": "P", "H": "H", "J": "J", "R": "R", "F": "F", "Hs": "Hs"}
    ok, bad = True, []
    for r in ROUTE_IDS:
        cell = rows.get(r, "")
        steps_spec = [s.strip().split()[0].rstrip(",") for s in cell.split("(")[0].split(";")]
        steps_plan = [s.split("_")[0] for s in ROUTES[r]["steps"]]
        if [letters.get(s, s) for s in steps_spec] != steps_plan:
            ok = False
            bad.append(r)
    check("routes: plan.json steps match the spec's route table (12 routes, R06 and R14 dropped)",
          ok and set(rows) == set(ROUTE_IDS) and "R06" in PLAN["routes"]["dropped"], ",".join(bad))
    gen = PLAN["generator"]
    lo = sum(v[0] for v in gen["machines"].values())
    hi = sum(v[1] for v in gen["machines"].values())
    check("machine counts give 6-17", (lo, hi) == tuple(gen["machines_range"]) == (6, 17))


# ---------------------------------------------------------------- the testbed
def test_testbed():
    log("\n== The testbed as an output (D51 item 5; spec §2.5)")
    net, draws = testbed_topology()
    check("every scripted draw used, none missing", not draws.unused(), str(draws.unused()))
    conn = testbed_db()
    names = {r[0]: r[1] for r in conn.execute("SELECT asset_id, name FROM assets")}
    check("machines in the testbed's order and names",
          [(m["asset_id"], m["name"]) for m in net["machines"]] == sorted(names.items()))
    types_db = {r[0]: r[1] for r in conn.execute("SELECT name, asset_type FROM assets")}
    check("asset types and zones as the seed",
          all(types_db[m["name"]] == m["asset_type"] for m in net["machines"])
          and all(z == m["zone"] for m in net["machines"] for n_, z in conn.execute(
              "SELECT a.name, z.name FROM assets a JOIN zones z ON z.zone_id=a.zone_id WHERE a.name=?", (m["name"],))))
    seed_edges = {(names[a], names[b], p) for a, b, p in
                  conn.execute("SELECT source_asset_id, target_asset_id, protocol FROM edges")}
    gn = {m["asset_id"]: m["name"] for m in net["machines"]}
    gen_edges = {(gn[a], gn[b], p) for a, b, p in net["edges"]}
    check("rebuilds the testbed's 18 connections, protocols included",
          len(net["edges"]) == 18 and gen_edges == seed_edges, f"{len(net['edges'])} edges; diff {seed_edges ^ gen_edges}")

    # P1-P4 from R01, R03, R04, R05 on the testbed's own machines.
    seed_paths = {}
    for pid, pname, desc, tgt in conn.execute("SELECT path_id, name, description, target_asset_id FROM attack_paths"):
        steps = conn.execute("SELECT asset_id, tactic, technique_id, technique_name FROM attack_path_steps "
                             "WHERE path_id=? ORDER BY step_order", (pid,)).fetchall()
        seed_paths[pname] = {"description": desc, "target": tgt,
                             "steps": [{"asset_id": a, "tactic": t, "technique_id": i, "technique_name": n}
                                       for a, t, i, n in steps]}
    by_name = {m["name"]: m["asset_id"] for m in net["machines"]}
    wanted = {"P1": ("R01", ("Engineering WS", "PLC-01", "HMI")), "P2": ("R03", ("DMZ Jump Host", "PLC-03 (RTU)")),
              "P3": ("R04", ("OT Firewall", "Engineering WS-2")), "P4": ("R05", ("Engineering WS", "Historian"))}
    built = {}
    for p, (r, machines) in wanted.items():
        combo = tuple(by_name[x] for x in machines)
        fits = combo in placements(net, r)
        path = instantiate(net, r, combo, p)
        same = (path["steps"] == seed_paths[p]["steps"] and path["target"] == seed_paths[p]["target"]
                and path["description"] == seed_paths[p]["description"])
        check(f"{p} rebuilt from {r} (placement fits; steps, techniques, target, description equal)", fits and same)
        built[p] = path
    check("step templates in code equal the seed's P1-P4",
          all([(s["tactic"], s["technique_id"], s["technique_name"]) for s in seed_paths[p]["steps"]] == TEMPLATES[p]
              for p in ("P1", "P2", "P3", "P4")))
    # P5 supplied as the testbed's own path, not drawn from the catalogue.
    built["P5"] = {"name": "P5", "route": None, **seed_paths["P5"]}
    check("no catalogue route can produce P5 (R06 dropped)", "R06" not in ROUTES)

    with tempfile.TemporaryDirectory() as td:
        db = ex.to_sqlite(net, Path(td) / "testbed.db", paths=[built[p] for p in ("P1", "P2", "P3", "P4", "P5")])
        g2 = sqlite3.connect(db)
        same_z = (list(g2.execute("SELECT zone_id, name, purdue_level, sl_t_vector FROM zones ORDER BY zone_id"))
                  == list(conn.execute("SELECT zone_id, name, purdue_level, sl_t_vector FROM zones ORDER BY zone_id")))
        same_c = (list(g2.execute("SELECT zone_a_id, zone_b_id, description FROM conduits ORDER BY conduit_id"))
                  == list(conn.execute("SELECT zone_a_id, zone_b_id, description FROM conduits ORDER BY conduit_id")))
        check("zones, SL-T vectors and the four conduits equal the seed's", same_z and same_c)
        check("plant facts equal the seed's",
              [r[0] for r in g2.execute("SELECT text FROM plant_facts ORDER BY fact_id")]
              == [r[0] for r in conn.execute("SELECT text FROM plant_facts ORDER BY fact_id")] == list(PLANT_FACTS))
        prof_gen = {r[0]: r[1:] for r in g2.execute("SELECT asset_id, role, runs, routine_activity FROM asset_profiles")}
        prof_seed = {r[0]: r[1:] for r in conn.execute("SELECT asset_id, role, runs, routine_activity FROM asset_profiles")}
        diff = [names[a] for a in prof_seed if prof_gen.get(a) != prof_seed[a]]
        check("profile templates (j1) reproduce the seed's ten profiles exactly", not diff and len(prof_gen) == 10,
              ", ".join(diff))
        share_ok = all(abs((a or 0) - (b or 0)) < 1e-15 for (a,), (b,) in zip(
            g2.execute("SELECT process_share FROM assets ORDER BY asset_id"),
            conn.execute("SELECT process_share FROM assets ORDER BY asset_id")))
        check("Damage shares equal the seed's (equal thirds over the controllers)", share_ok)

        # Path-rule candidates, risk values, Crit.
        paths_gen = load_attack_paths(db)
        on_path = {a for p in paths_gen for a in p["asset_sequence"]}
        on_path_seed = {a for p in load_attack_paths(DB_PATH) for a in p["asset_sequence"]}
        check("nine path-rule candidates, equal to the testbed's",
              on_path == on_path_seed and len(on_path) == 9, ", ".join(sorted(names[a] for a in on_path)))
        risk_gen = dict(g2.execute("SELECT asset_id, detectability_risk FROM candidate_locations"))
        risk_seed = dict(conn.execute("SELECT asset_id, detectability_risk FROM candidate_locations"))
        check("risk values (detectability, D33's exposure exception) equal the seed's for all ten machines",
              risk_gen == risk_seed, str({names[a]: (risk_gen.get(a), risk_seed[a]) for a in risk_seed
                                          if risk_gen.get(a) != risk_seed[a]}))
        g2.close()
        # Crit by Phase D's frozen functions. compute_criticality reads conduits from the
        # testbed database (load_conduit_sl's default path); the check above shows that the
        # generated database's zones and conduits are identical, so the result is the same.
        crit_gen = compute_criticality(load_graph(db))
        crit_seed = compute_criticality(load_graph(DB_PATH))
        worst = max(abs(crit_gen[a]["criticality"] - crit_seed[a]["criticality"]) for a in crit_seed)
        check("Crit equals the testbed's on every machine (frozen compute_criticality)",
              set(crit_gen) == set(crit_seed) and worst < 1e-12, f"max |diff| {worst:.1e}")
        # The packet context of every testbed card equals the seed database's.
        c_gen, c_seed = sqlite3.connect(db), testbed_db()
        # Connections are listed in edge order; the generator writes edges in its rule order, the
        # seed in the order D30 appended them, so only the order of the neighbour list may differ
        # (Engineering WS-2 and the HMI). Everything else must be identical.
        def norm(ctx):
            return {**ctx, "neighbours": sorted(ctx["neighbours"], key=lambda n: json.dumps(n, sort_keys=True))}
        exact, same = [], True
        for a in pp.assets_to_score(c_seed):
            x, y = pp.asset_context(c_gen, a), pp.asset_context(c_seed, a)
            same &= norm(x) == norm(y)
            if x == y:
                exact.append(a)
        c_gen.close()
        c_seed.close()
        check("every testbed card's prompt context equals the seed database's, up to the order of its "
              "connections", same, f"{len(exact)} of 10 identical in order too")
    conn.close()


# ---------------------------------------------------------------- invariants
def rule_edges(net):
    """Classify every edge by the rule that may make it; return unclassified ones."""
    t = {m["asset_id"]: m["type"] for m in net["machines"]}
    bad = [e for e in net["edges"] if (t[e[0]], t[e[1]]) not in PROTOCOL or PROTOCOL[(t[e[0]], t[e[1]])] != e[2]]
    return bad


def test_invariants():
    log(f"\n== Generator invariants over self-test seeds 90001-{90000 + N_SEEDS}")
    problems = Counter()
    n_paths, shortfall, machines, route_use, exp_hmi, exp_plc, exp_ws = 0, 0, [], Counter(), 0, 0, 0
    for k in range(90001, 90001 + N_SEEDS):
        net = generate(k)
        ms = net["machines"]
        n = sum(1 for m in ms if m["type"] != "Attacker")
        machines.append(n)
        by = Counter(m["type"] for m in ms)
        for tname in TYPES:
            lo, hi = PLAN["generator"]["machines"][tname]
            if not lo <= by[tname] <= hi:
                problems["count out of range"] += 1
        if [m["asset_id"] for m in ms] != list(range(1, len(ms) + 1)):
            problems["asset ids"] += 1
        order = PLAN["generator"]["machine_order"]
        if [order.index(m["type"]) for m in ms] != sorted(order.index(m["type"]) for m in ms):
            problems["machine order"] += 1
        if rule_edges(net):
            problems["edge of no rule or wrong protocol"] += 1
        if len({(a, b) for a, b, _ in net["edges"]}) != len(net["edges"]):
            problems["duplicate edge"] += 1
        t = {m["asset_id"]: m["type"] for m in ms}
        indeg = Counter((b, t[a]) for a, b, _ in net["edges"])
        outdeg = Counter((a, t[b]) for a, b, _ in net["edges"])
        for m in ms:
            a = m["asset_id"]
            if m["type"] == "PLC" and (indeg[(a, "Engineering workstation")] != 1 or indeg[(a, "HMI")] != 1):
                problems["PLC not programmed and polled once"] += 1
            if m["type"] == "RTU" and indeg[(a, "HMI")] != 1:
                problems["RTU not polled once"] += 1
            if m["type"] == "HMI" and outdeg[(a, "Historian")] != 1:
                problems["HMI not forwarding once"] += 1
            if m["type"] == "Historian" and indeg[(a, "Engineering workstation")] != 1:
                problems["historian not queried once"] += 1
            if m["type"] == "Jump host" and outdeg[(a, "Engineering workstation")] < 1:
                problems["jump host reaches no workstation"] += 1
        # exposure and detectability
        exposed = set(net["exposed"])
        fw = next(m["asset_id"] for m in ms if m["type"] == "Firewall")
        from_fw = {b for a, b, _ in net["edges"] if a == fw and t[b] in ("Engineering workstation", "HMI", "PLC")}
        if exposed != from_fw:
            problems["exposed set differs from firewall-to-device edges"] += 1
        exp_ws += any(t[a] == "Engineering workstation" for a in exposed)
        exp_hmi += any(t[a] == "HMI" for a in exposed)
        exp_plc += any(t[a] == "PLC" for a in exposed)
        for m in ms:
            if m["type"] == "Attacker":
                continue
            d = PLAN["generator"]["detectability"][m["type"]]
            want = d if not isinstance(d, dict) else d["exposed" if m["exposed"] else "unexposed"]
            if m["detectability"] != want:
                problems["detectability"] += 1
        # paths
        want = 8 if n >= 15 else 7
        if net["paths_wanted"] != want or len(net["paths"]) + net["shortfall"] != want:
            problems["path count"] += 1
        adj = {frozenset((a, b)) for a, b, _ in net["edges"]}
        seen = set()
        per_route = Counter()
        for p in net["paths"]:
            seq = [s["asset_id"] for s in p["steps"]]
            if any(a != b and frozenset((a, b)) not in adj for a, b in zip(seq, seq[1:])):
                problems["path move off the recorded connections"] += 1
            if p["target"] not in seq or len(seq) < 2:
                problems["path target or length"] += 1
            key = (p["route"], tuple(seq))
            if key in seen:
                problems["placement repeated on one network"] += 1
            seen.add(key)
            per_route[p["route"]] += 1
            route_use[p["route"]] += 1
        if per_route and max(per_route.values()) - min(per_route.values()) > 1 and net["shortfall"] == 0:
            # Even spread: a route may fall behind only when its placements ran out.
            short = [r for r in per_route if per_route[r] < max(per_route.values()) - 1
                     and per_route[r] < net["placements_available"][r]]
            if short:
                problems["uneven spread over routes"] += 1
        if len(net["routes_fitting"]) >= want and max(per_route.values()) > 1:
            problems["a route repeated although enough routes fit"] += 1
        n_paths += len(net["paths"])
        shortfall += net["shortfall"]
        if ex.network_hash(net) != ex.network_hash(generate(k)) if k < 90011 else False:
            problems["not deterministic"] += 1
    for name in ("count out of range", "asset ids", "machine order", "edge of no rule or wrong protocol",
                 "duplicate edge", "PLC not programmed and polled once", "RTU not polled once",
                 "HMI not forwarding once", "historian not queried once", "jump host reaches no workstation",
                 "exposed set differs from firewall-to-device edges", "detectability", "path count",
                 "path move off the recorded connections", "path target or length",
                 "placement repeated on one network", "uneven spread over routes",
                 "a route repeated although enough routes fit", "not deterministic"):
        check(f"no network with: {name}", problems[name] == 0, str(problems[name]) if problems[name] else "")
    check("machines span 6-17", min(machines) >= 6 and max(machines) <= 17, f"{min(machines)}-{max(machines)}")
    log(f"  info (self-test seeds only, not a study result): mean machines {sum(machines) / len(machines):.2f}; "
        f"paths {n_paths} over {N_SEEDS} networks ({n_paths / N_SEEDS:.2f} each); total shortfall {shortfall}; "
        f"networks with exposed workstation / HMI / PLC: {exp_ws} / {exp_hmi} / {exp_plc}")
    log("  info: paths per route: " + ", ".join(f"{r} {route_use[r]}" for r in ROUTE_IDS))
    check("every route is drawn somewhere", all(route_use[r] > 0 for r in ROUTE_IDS))

    # The conduit check of Phase D's loader accepts every generated network.
    with tempfile.TemporaryDirectory() as td:
        ok = True
        for k in range(90001, 90021):
            net = generate(k)
            db = ex.to_sqlite(net, Path(td) / f"{k}.db")
            try:
                g = load_graph(db)
                load_attack_paths(db)
                ok &= g.number_of_edges() == len(net["edges"])
            except ValueError as e:
                ok = False
                log(f"  {k}: {e}")
        check("Phase D's loaders accept 20 generated databases (conduit check, path checks)", ok)

    # Seeds: study network k uses Random(50000 + k); self-tests Random(k). Only the
    # seeding is checked: no study network is generated.
    check("seeding: study k -> Random(50000 + k), self-test k -> Random(k)",
          network_rng(1).random() == random.Random(50001).random()
          and network_rng(90001).random() == random.Random(90001).random())
    try:
        network_rng(81)
        check("seeding refuses networks outside 1-80 and below 90001", False)
    except ValueError:
        check("seeding refuses networks outside 1-80 and below 90001", True)
    # ForcedDraws refuses an unscripted draw.
    try:
        build_topology(ForcedDraws({}))
        check("a forced draw script cannot fall back to chance", False)
    except KeyError:
        check("a forced draw script cannot fall back to chance", True)


# ---------------------------------------------------------------- packets and scoring
def fake_answer(ctx, mode):
    if mode == "garbage":
        return "I cannot answer that."
    inter = [{"path": p["path"], "pattern": "Seek", "level": "Mostly Yes", "reason": "r"} for p in ctx["paths"]]
    if not ctx["paths"]:
        return json.dumps({"feasibility": {"level": "Yes", "reason": "r"}, "interaction": [],
                           "intelligence_yield": None, "malice_fidelity": None})
    return json.dumps({"feasibility": {"level": "Yes", "reason": "r"}, "interaction": inter,
                       "intelligence_yield": {"level": "Mostly Yes", "reason": "r"},
                       "malice_fidelity": {"benign_activity": "none", "level": "Yes", "reason": "r"}})


def test_packets_and_scoring():
    log("\n== Packet export and the scoring script, with a stand-in model")
    sys.path.insert(0, str(ROOT / "scripts"))
    import tuning_packets
    import tuning_score
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        res = tuning_packets.export(range(90101, 90104), td / "out")
        pk_dir = td / "out" / "packets"
        sums_ok = all(ex.sha256_file(td / "out" / p) == h for h, p in
                      (ln.split("  ") for ln in (td / "out" / "SHA256SUMS").read_text().splitlines()))
        check("export writes networks.jsonl, packets and matching SHA256SUMS", sums_ok and len(res["networks"]) == 3)
        try:
            tuning_packets.export(range(90101, 90102), td / "out")
            check("export refuses to overwrite", False)
        except SystemExit:
            check("export refuses to overwrite", True)
        packets = tuning_score.load_packets(pk_dir)
        recs = [json.loads(ln) for ln in (td / "out" / "networks.jsonl").read_text().splitlines()]
        ok_cards = all(pk["n_cards"] == sum(1 for m in r["machines"] if m["type"] != "Attacker")
                       and all(c["name"] != "Attacker" for c in pk["cards"]) for (_, pk), r in zip(packets, recs))
        check("one card per machine, the Attacker excluded", ok_cards)
        on_path_ok = all(c["n_paths"] == sum(1 for p in r["paths"] if c["asset_id"] in
                                             {s["asset_id"] for s in p["steps"]})
                         for (_, pk), r in zip(packets, recs) for c in pk["cards"])
        check("each card lists exactly the paths through its machine", on_path_ok)
        # A tampered context is refused.
        bad = td / "bad"
        bad.mkdir()
        pk0 = json.loads((pk_dir / "90101.json").read_text())
        pk0["cards"][0]["context"]["name"] = "something else"
        (bad / "90101.json").write_text(json.dumps(pk0))
        try:
            tuning_score.load_packets(bad)
            check("the scorer refuses a context that does not match its hash", False)
        except SystemExit:
            check("the scorer refuses a context that does not match its hash", True)

        # Stand-in model: card 2 of each network is garbage twice (-> failed), card 3 garbage once (-> retried ok).
        state = {"n": 0}
        names_garbage_twice, names_garbage_once = set(), set()
        for _, pk in packets:
            names_garbage_twice.add((pk["network"], pk["cards"][1]["name"]))
            names_garbage_once.add((pk["network"], pk["cards"][2]["name"]))
        current = {}

        def gen(messages):
            state["n"] += 1
            user = messages[1]["content"]
            name = re.search(r"^Asset: (.+?) — ", user, flags=re.M).group(1)
            k = current["k"]
            retry = len(messages) > 2
            ctx = next(c["context"] for c in current["pk"]["cards"] if c["name"] == name)
            if (k, name) in names_garbage_twice or ((k, name) in names_garbage_once and not retry):
                return fake_answer(ctx, "garbage")
            return fake_answer(ctx, "ok")
        gen.calls = []

        out = td / "laptop"
        # Score only the first network, then "stop"; then resume.
        current.update(k=packets[0][1]["network"], pk=packets[0][1])
        r1 = tuning_score.score_packets(packets[:1], out, gen, "stand-in", "test", log=lambda s: None)
        calls_first = state["n"]

        def run_rest():
            res = {"scored_now": [], "skipped_already_scored": []}
            for p in packets:
                current.update(k=p[1]["network"], pk=p[1])
                r = tuning_score.score_packets([p], out, gen, "stand-in", "test", log=lambda s: None)
                res["scored_now"] += r["scored_now"]
                res["skipped_already_scored"] += r["skipped_already_scored"]
            return res
        r2 = run_rest()
        check("resume: the finished network is skipped, the rest scored",
              r1["scored_now"] == [90101] and r2["skipped_already_scored"] == [90101]
              and r2["scored_now"] == [90102, 90103])
        rows = [r for k in (90101, 90102, 90103) for r in csv.DictReader(open(out / f"{k}.csv", encoding="utf-8"))]
        failed = {(int(r["network"]), r["asset_name"]) for r in rows if r["parse_status"] != "ok"}
        check("an answer unparseable twice is marked failed, with no levels filled in",
              failed == names_garbage_twice and all(
                  not any(r[f"ai_suggested_{c}"] for c in ("decoy_exists", "attacker_reach", "useful_signal",
                                                           "reliable_indicator"))
                  for r in rows if r["parse_status"] != "ok"))
        raws = [json.loads(ln) for k in (90101, 90102, 90103)
                for ln in (out / f"{k}.raw.jsonl").read_text().splitlines()[1:]]
        once = {(r["network"], r["asset_name"]): r["attempts"] for r in raws}
        check("an answer unparseable once is retried once and kept",
              all(once[x] == 2 for x in names_garbage_once) and all(
                  r["parse_status"] == "ok" for r in rows if (int(r["network"]), r["asset_name"]) in names_garbage_once))
        # Path rule: off-path cards get Interaction No and pass nothing; on-path cards follow the answers.
        npaths = {(pk["network"], c["name"]): c["n_paths"] for _, pk in packets for c in pk["cards"]}
        rule_ok = True
        for r in rows:
            if r["parse_status"] != "ok":
                continue
            vals = {c: r[f"ai_suggested_{c}"] or None for c in ("decoy_exists", "attacker_reach", "useful_signal",
                                                                "reliable_indicator")}
            n = npaths[(int(r["network"]), r["asset_name"])]
            rule_ok &= (passes(vals, n) == (n > 0))
        check("answers respect D26's path rule (off-path cards fail Interaction)", rule_ok)
        summ = tuning_score.summarise(packets, out)
        check("summary counts every card", summ["cards"] == sum(pk["n_cards"] for _, pk in packets)
              and summ["failed"] == len(names_garbage_twice))
        # Rescoring the same folder from a different packet is refused.
        pk1 = json.loads((pk_dir / "90101.json").read_text())
        pk1["n_cards"] += 0
        alt = td / "alt"
        alt.mkdir()
        (alt / "90101.json").write_text(json.dumps(pk1) + " ")
        try:
            tuning_score.score_packets(tuning_score.load_packets(alt), out, gen, "stand-in", "test", log=lambda s: None)
            check("answers are never attached to another packet", False)
        except SystemExit:
            check("answers are never attached to another packet", True)
        check("no measure computed (no optimiser or evaluation module imported)",
              not any(m.startswith(("src.optimizer", "src.evaluation")) for m in sys.modules))


def main():
    test_plan()
    test_testbed()
    test_invariants()
    test_packets_and_scoring()
    failed = [n for n, ok in results if not ok]
    lines.insert(0, f"tuning_selftest: {len(results) - len(failed)} of {len(results)} checks passed")
    LOG.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    print(lines[0] + f" (full log: {LOG.relative_to(ROOT)})")
    for n in failed:
        print("FAIL", n)
    print("ALL TUNING CHECKS PASSED" if not failed else f"{len(failed)} CHECK(S) FAILED")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
