"""Run the tuning study (D51, D52; 03-tuning-study.md §6-§10; plan §9). Written in batch B2b; run in B3 and B4.

    python scripts/tuning_run.py check                                   # the study's manifest; runs nothing
    python scripts/tuning_run.py tune    --batch B3 [--set L] [--cut60]  # greedy x 750 weightings x 4 budgets, tuning networks
    python scripts/tuning_run.py choose  --batch B3 [--set L] [--cut60]  # §7: choice.json, hashed; commit it before `test`
    python scripts/tuning_run.py test    --batch B3 [--set L] [--cut60]  # §9: every method on the test networks
    python scripts/tuning_run.py verdict --batch B3 [--set L] [--cut60]  # §9: the sign test and the report numbers
    python scripts/tuning_run.py testbed --batch B3 [--cut60]            # §9: Phase D's inputs, P1-P5, seen data
    python scripts/tuning_run.py stage2  --batch B4 [--cut60]            # §10: Stage 2's paths, test networks
    python scripts/tuning_run.py stage2-verdict --batch B4 [--cut60]
    python scripts/tuning_run.py timing tune|test|stage2 --seeds 90101-90140   # self-test networks only

--set L (primary) or path_rule (D51 item 7: every primary result repeated on the
path-rule set). --cut60: the declared 60-network subset (plan.json
networks.g1_cut_to_60), which G1 allows only before the first V thread.

Rules it enforces (plan §9; D51 items 14-15):
- it refuses to start unless every file in data/freeze/tuning-manifest.json and
  Phase D's manifest matches, and the inputs it reads are among them;
- study networks are read only with --batch B3 (B4 for Stage 2);
- `test` refuses unless choice.json is committed, unchanged, and has the hash
  `choose` recorded, so the choice is saved and hashed before any test network
  is scored; every run records its commit, the manifest's hash, the plan's hash
  and its inputs' hashes;
- a stage that has written results.json is never run again;
- the 10-minute rule (D51 by addition): each command stops cleanly before
  --max-minutes (default 9) and resumes at the next network when run again
  (exit code 3 means "not finished; run the same command again").
The screen gets a short summary; the full output goes to the run folder.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.graph_model import DB_PATH, candidates_or_exit  # noqa: E402
from src.tuning import PLAN, PLAN_PATH  # noqa: E402
from src.tuning import freeze as fz  # noqa: E402
from src.tuning import measures as M  # noqa: E402
from src.tuning import runio as io  # noqa: E402
from src.tuning.export import sha256_file  # noqa: E402
from src.tuning.stage2 import stage2_paths  # noqa: E402

STUDY_BATCH = {"tune": "B3", "choose": "B3", "test": "B3", "verdict": "B3", "testbed": "B3",
               "stage2": "B4", "stage2-verdict": "B4"}
METHODS = ("greedy", "variant", "centrality_undirected", "centrality_directed", "random", "coverage_max")
# For `timing` only: two fixed non-default weightings stand in for a choice, so
# the test stage's work can be timed before any choice exists. Not a result.
TIMING_CHOICE = {"chosen": [1.0, 3.0, 3.0, 0.0, 0.0], "risk_blind": [0.0, 3.0, 3.0, 0.0, 0.5]}


# ------------------------------------------------------------------ guards
def guard(stage: str, batch: str | None, set_name: str) -> dict:
    want = STUDY_BATCH[stage]
    if batch != want:
        raise SystemExit(f"REFUSED: `{stage}` reads study networks and runs only in batch {want} "
                         f"(plan §6, §9; D51 item 15). Pass --batch {want} only in that batch.")
    m = fz.load()
    problems = fz.check(m)
    if problems:
        raise SystemExit("REFUSED: frozen files changed: " + "; ".join(problems)
                         + ". A change after the freeze needs its own decisions-log entry (D39 item 1).")
    need = [io.NETWORKS, PLAN_PATH]
    if stage in ("tune", "choose", "test", "verdict", "testbed"):
        need.append(io.CANDIDATES)
    if stage.startswith("stage2"):
        need.append(io.STAGE2)
    rel = lambda p: str(Path(p).resolve().relative_to(ROOT))  # noqa: E731
    absent = [rel(p) for p in need if rel(p) not in m["files"]]
    if absent:
        raise SystemExit("REFUSED: not yet frozen in the study's manifest: " + ", ".join(absent))
    if set_name not in ("L", "path_rule"):
        raise SystemExit("--set is L or path_rule")
    return m


def session_header(run, stage, set_name, cut60, batch, extra=None) -> tuple[dict, dict]:
    commit, dirty = io.commit_and_dirty()
    rec = run.start({"run_id": run.id, "stage": stage, "set": set_name, "cut60": cut60, **(extra or {})})
    sess = {"stage": stage, "set": set_name, "batch": batch, "started": io.now(), "commit": commit, "dirty": dirty,
            "manifest_sha256": fz.manifest_sha256() if fz.MANIFEST.exists() else "",
            "plan_sha256": sha256_file(PLAN_PATH),
            "inputs_sha256": io.input_hashes({"networks.jsonl": io.NETWORKS, "candidates.csv": io.CANDIDATES,
                                              "stage2.jsonl": io.STAGE2})}
    return rec, sess


def run_id(stage, set_name, cut60) -> str:
    return f"{stage}-{set_name}" + ("-cut60" if cut60 else "")


# ------------------------------------------------------------------ per-network work
def tune_job(ctx, rec, inputs) -> dict:
    out = M.tune_network(ctx)
    return {"k": rec["k"], "inputs": inputs, **out}


def weightings_of(choice: dict) -> dict:
    return {"default": list(M.DEFAULT), "chosen": choice["chosen"]["weights"],
            "risk_blind": choice["risk_blind"]["weights"]}


def test_job(ctx, rec, inputs, choice) -> dict:
    W = {k: tuple(v) for k, v in weightings_of(choice).items()}
    cells, scores = [], {}
    by = {}
    for B in M.BUDGETS:
        for name, w in W.items():
            by[(f"greedy@{name}", B)] = M.cell(ctx, "greedy", B, w)
        for name in ("default", "chosen"):
            by[(f"variant@{name}", B)] = M.cell(ctx, "variant", B, W[name])
        for m in METHODS[2:]:
            by[(m, B)] = M.cell(ctx, m, B)
    for key, c in by.items():
        cells.append({"key": key[0], **c})
    for name in list(W) + ["variant@default", "variant@chosen"]:
        key = name if name.startswith("variant") else f"greedy@{name}"
        cb = [by[(key, B)] for B in M.BUDGETS]
        scores[name] = {"score": M.network_score(cb, "per_fold"), "score_fixed": M.network_score(cb, "fixed"),
                        "exposure": M.network_exposure(cb),
                        "placed": [c["placed"] for c in cb]}
    for m in METHODS[2:]:
        cb = [by[(m, B)] for B in M.BUDGETS]
        scores[m] = {"score": M.network_score(cb, "per_fold"), "score_fixed": M.network_score(cb, "fixed"),
                     "exposure": M.network_exposure(cb)}
    hyp_cells = {("greedy", B): by[("greedy@default", B)] for B in M.BUDGETS}
    hyp_cells.update({(m, B): by[(m, B)] for m in METHODS[2:] for B in M.BUDGETS})
    exhaustive = [M.exhaustive_f(ctx, B, W[n]) | {"weighting": n} for n in W for B in M.BUDGETS]
    ranks = {n: {B: M.greedy_rank(ctx, B, W[n]) for B in M.BUDGETS} for n in ("default", "chosen")}
    n_machines = sum(1 for m in rec["machines"] if m["type"] != "Attacker")
    stats = {"machines": n_machines, "edges": len(rec["edges"]), "paths": len(ctx["paths"]),
             "candidates": len(ctx["candidates"]), "routes": ctx["population"]["n_routes"],
             "pairs": len(ctx["population"]["pairs"]), "exposed": len(rec["exposed"])}
    return {"k": rec["k"], "inputs": inputs, "weightings": weightings_of(choice), "scores": scores,
            "cells": cells, "exhaustive_f": exhaustive, "greedy_rank": ranks,
            "hypotheses": M.hypotheses_on_network(hyp_cells), "stats": stats}


def stage2_job(ctx, rec, inputs, choice) -> dict:
    W = {"default": M.DEFAULT, "chosen": tuple(choice["chosen"]["weights"])}
    scores, cells = {}, []
    for name, w in W.items():
        cb = [M.cell(ctx, "greedy", B, w) for B in M.BUDGETS]
        cells += [{"key": f"greedy@{name}", **c} for c in cb]
        scores[name] = {"score": M.network_score(cb, "per_fold"), "score_fixed": M.network_score(cb, "fixed"),
                        "exposure": M.network_exposure(cb)}
    return {"k": rec["k"], "inputs": inputs, "scores": scores, "cells": cells,
            "stats": {"paths": len(ctx["paths"]), "candidates": len(ctx["candidates"])}}


def run_networks(run, ks, make, max_minutes, log=print) -> tuple[list[int], bool]:
    """make(k) -> (job callable, inputs dict). Saves each network as it
    finishes; on a re-run, skips a network already saved if its inputs match,
    and refuses if they do not. Stops before a network that would pass the limit."""
    t0, longest, done_now = time.monotonic(), 0.0, []
    done = run.done()
    for k in ks:
        job, inputs = make(k)
        if k in done:
            if done[k].get("inputs") != inputs:
                raise SystemExit(f"REFUSED: {run.id}/networks/{k}.json was computed from other inputs.")
            continue
        if max_minutes and done_now and (time.monotonic() - t0) + 1.5 * longest > max_minutes * 60:
            return done_now, False
        t = time.monotonic()
        res = job()
        dt = time.monotonic() - t
        res["seconds"] = round(dt, 3)
        run.save_network(k, res)
        run.log(f"network {k}: {dt:.1f} s")
        longest = max(longest, dt)
        done_now.append(k)
    return done_now, True


# ------------------------------------------------------------------ stages
def stage_networks(ks, job_of, frozen, cands_of, run, max_minutes, extra_inputs=None, paths_of=None):
    """job_of(ctx, rec, inputs) for each network k. The inputs (the network's
    frozen line, its candidates, the choice) are fixed before the job runs, so
    a resumed command can check them against the saved result."""
    from src.tuning.export import canonical, record as net_record
    from src.tuning.generator import generate
    workdir = io.scratch_dir()

    def make(k):
        line = frozen[k] if frozen is not None else canonical(net_record(generate(k))).decode("utf-8")
        rec = json.loads(line)
        cands = cands_of(k, rec)
        inputs = {"network_line_sha256": io.line_hash(line), "candidates": cands, **(extra_inputs or {})}

        def job():
            rec2, db = io.build_network(k, workdir, line)
            ctx = M.network_context(db, cands, paths=paths_of(k, rec2) if paths_of else None)
            return job_of(ctx, rec2, inputs)
        return job, inputs
    return run_networks(run, ks, make, max_minutes)


def cmd_check(args):
    m = fz.load()
    problems = fz.check(m)
    print(f"{fz.MANIFEST.relative_to(ROOT)}: {len(m['files'])} files, stages "
          + ", ".join(h["stage"] for h in m["history"]))
    if problems:
        raise SystemExit("FAILED: " + "; ".join(problems))
    print("every frozen file matches, and Phase D's manifest too")


def load_choice(cut60, set_name="L") -> tuple[dict, str, Path]:
    tune = io.Run(run_id("tune", set_name, cut60))
    path = tune.dir / "choice.json"
    if not path.exists():
        raise SystemExit(f"REFUSED: no {path}; run `choose` first.")
    rec = tune.load_record()
    h = sha256_file(path)
    if rec.get("choice_sha256") != h:
        raise SystemExit("REFUSED: choice.json does not have the hash `choose` recorded.")
    if not io.committed_unchanged(path):
        raise SystemExit("REFUSED: commit choice.json (unchanged) before the test stage, so the commit order "
                         "proves the choice came before any test network was scored (plan §9).")
    return json.loads(path.read_text(encoding="utf-8")), h, path


def cmd_study(args):
    stage = args.cmd
    guard(stage, args.batch, args.set)
    tuning, test = io.network_ranges(args.cut60)
    frozen = io.frozen_records()
    cands = io.read_candidates()

    def cands_of(k, rec):
        if k not in cands:
            raise SystemExit(f"REFUSED: network {k} has no rows in candidates.csv")
        return cands[k][args.set]

    if stage == "tune":
        run = io.Run(run_id("tune", args.set, args.cut60))
        if run.complete() or (run.dir / "choice.json").exists():
            raise SystemExit(f"REFUSED: {run.id} is complete; nothing is re-run (plan §9).")
        rec, sess = session_header(run, stage, args.set, args.cut60, args.batch)
        done_now, finished = stage_networks(tuning, tune_job, frozen, cands_of, run, args.max_minutes)
        total = tuning
    elif stage == "test":
        choice, ch, _ = load_choice(args.cut60, args.set)
        run = io.Run(run_id("test", args.set, args.cut60))
        if run.complete():
            raise SystemExit(f"REFUSED: {run.id} is complete; nothing is re-run (plan §9).")
        rec, sess = session_header(run, stage, args.set, args.cut60, args.batch, {"choice_sha256": ch})
        done_now, finished = stage_networks(test, lambda c, r, i: test_job(c, r, i, choice), frozen, cands_of,
                                            run, args.max_minutes, {"choice_sha256": ch})
        total = test
    elif stage == "testbed":
        choice, ch, _ = load_choice(args.cut60, "L")
        run = io.Run("testbed" + ("-cut60" if args.cut60 else ""))
        if run.complete():
            raise SystemExit(f"REFUSED: {run.id} is complete; nothing is re-run (plan §9).")
        rec, sess = session_header(run, stage, "L", args.cut60, args.batch, {"choice_sha256": ch})
        ctx = M.network_context(DB_PATH, candidates_or_exit(DB_PATH))
        g = ctx["graph"]
        tb = {"k": "testbed", "machines": [{"type": g.nodes[n]["asset_type"]} for n in g],
              "edges": [list(e) for e in g.edges()], "exposed": []}
        res = test_job(ctx, tb, {"choice_sha256": ch, "candidates": ctx["candidates"]}, choice)
        res["label"] = "seen data: Phase D's frozen inputs and P1-P5 (03-tuning-study.md §9)"
        io.write_json(run.results, res)
        done_now, finished, total = ["testbed"], True, ["testbed"]
    else:   # stage2
        choice, ch, _ = load_choice(args.cut60, "L")
        run = io.Run("stage2" + ("-cut60" if args.cut60 else ""))
        if run.complete():
            raise SystemExit(f"REFUSED: {run.id} is complete; nothing is re-run (plan §9).")
        s2 = io.frozen_stage2()
        rec, sess = session_header(run, stage, "path_rule_stage2", args.cut60, args.batch, {"choice_sha256": ch})

        def s2_cands(k, r):
            if stage2_paths(r) != s2[k]:
                raise SystemExit(f"REFUSED: Stage 2 paths of network {k} regenerated differ from stage2.jsonl")
            return sorted({a for p in s2[k]["paths"] for a in p["asset_sequence"]})
        done_now, finished = stage_networks(test, lambda c, r, i: stage2_job(c, r, i, choice), frozen, s2_cands,
                                            run, args.max_minutes, {"choice_sha256": ch},
                                            paths_of=lambda k, r: s2[k]["paths"])
        total = test
    sess.update({"finished": io.now(), "networks_done": len(run.done()) if stage != "testbed" else 1,
                 "networks_total": len(total), "status": "complete" if finished else "stopped at the time limit"})
    run.close_session(rec, sess)
    print(f"{run.id}: {sess['networks_done']} of {len(total)} done ({len(done_now)} in this command)."
          + ("" if finished else " Not finished: run the same command again to continue."))
    if not finished:
        sys.exit(3)


def per_weighting_means(run, ks) -> tuple[list, list, list, list]:
    done = run.done()
    missing = [k for k in ks if k not in done]
    if missing:
        raise SystemExit(f"REFUSED: networks not yet tuned: {missing}")
    ws = done[ks[0]]["weightings"]
    n = len(ks)
    s_pf = [sum(done[k]["rows"][i][0] for k in ks) / n for i in range(len(ws))]
    s_fx = [sum(done[k]["rows"][i][1] for k in ks) / n for i in range(len(ws))]
    ex = [sum(done[k]["rows"][i][2] for k in ks) / n for i in range(len(ws))]
    return ws, s_pf, s_fx, ex


def cmd_choose(args, root=None, ks=None):
    """`root` and `ks` are given only by the self-test, on a scratch folder of self-test networks."""
    if root is None:
        guard("choose", args.batch, args.set)
    tuning = io.network_ranges(args.cut60)[0] if ks is None else ks
    run = io.Run(run_id("tune", args.set, args.cut60), **({"root": root} if root else {}))
    path = run.dir / "choice.json"
    if path.exists():
        raise SystemExit(f"REFUSED: {path.name} exists; the choice is made once (plan §9).")
    ws, s_pf, s_fx, ex = per_weighting_means(run, tuning)
    c = M.choose(ws, s_pf, ex)
    beside = M.choose(ws, s_fx, ex)
    files = {k: sha256_file(run.netdir / f"{k}.json") for k in tuning}
    choice = {"set": args.set, "cut60": args.cut60, "tuning_networks": tuning, "rule": "03-tuning-study.md §7",
              "score_form": "per-fold (primary)", **c, "tune_files_sha256": files}
    io.write_json(path, choice)
    h = sha256_file(path)
    io.write_json(run.results, {"weightings": ws, "mean_score_per_fold": s_pf, "mean_score_fixed": s_fx,
                                "mean_exposure": ex, "choice": c, "choice_if_fixed_form_beside": beside,
                                "choice_sha256": h})
    rec = run.load_record()
    rec["choice_sha256"] = h
    io.write_json(run.record, rec)
    print(f"choice.json written, SHA-256 {h}. Commit it before the test stage.")
    return h


def compare_measure(a: list, b: list, key: str) -> dict:
    out = {"better": 0, "equal": 0, "worse": 0}
    for x, y in zip(a, b):
        r = M.compare(x[key], y[key])
        out[{"win": "better", "tie": "equal", "loss": "worse"}[r]] += 1
    return out


def summarise_test(done: dict, ks: list[int]) -> dict:
    nets = [done[k] for k in ks]

    def pair(new, old, field="score"):
        d = [n["scores"][new][field] - n["scores"][old][field] for n in nets]
        return M.verdict(d, [n["scores"][new]["exposure"] for n in nets], [n["scores"][old]["exposure"] for n in nets])

    def cells_of(n, key, B):
        return next(c for c in n["cells"] if c["key"] == key and c["budget"] == B)
    per_measure = {}
    for new, old in (("greedy@chosen", "greedy@default"), ("greedy@risk_blind", "greedy@default"),
                     ("variant@default", "greedy@default"), ("variant@chosen", "greedy@chosen")):
        for B in M.BUDGETS:
            a = [cells_of(n, new, B) for n in nets]
            b = [cells_of(n, old, B) for n in nets]
            for key in ("caught_per_fold", "caught_fixed", "detection", "earliness", "exposure", "placed"):
                per_measure[f"{new} vs {old} | B={B} | {key}"] = compare_measure(a, b, key)
    hyp = {h: {o: sum(1 for n in nets if n["hypotheses"][h]["outcome"] == o)
               for o in ("supported", "mixed", "not supported")} for h in ("H1", "H2", "H3")}
    ex = [e for n in nets for e in n["exhaustive_f"]]
    early = {B: sum(1 for n in nets if cells_of(n, "greedy@default", B)["stops_early"]) for B in M.BUDGETS}
    stats = {k: [n["stats"][k] for n in nets] for k in nets[0]["stats"]}
    return {"networks": ks,
            "primary": pair("chosen", "default"),
            "primary_fixed_form_beside": pair("chosen", "default", "score_fixed"),
            "secondary_risk_blind": pair("risk_blind", "default"),
            "variant_default_vs_greedy_default": pair("variant@default", "default"),
            "variant_chosen_vs_greedy_chosen": pair("variant@chosen", "chosen"),
            "per_measure_per_budget": per_measure,
            "hypotheses_per_network": hyp,
            "greedy_vs_exhaustive_f": {"cells": len(ex), "greedy_optimal": sum(1 for e in ex if e["greedy_optimal"]),
                                       "largest_gap": max(e["gap"] for e in ex)},
            "greedy_stops_early_default": early,
            "network_stats": {k: {"min": min(v), "max": max(v), "mean": sum(v) / len(v)} for k, v in stats.items()}}


def cmd_verdict(args, stage="verdict", root=None, ks=None):
    """`root` and `ks` are given only by the self-test, on a scratch folder of self-test networks."""
    if root is None:
        guard(stage, args.batch, args.set)
    test = io.network_ranges(args.cut60)[1] if ks is None else ks
    if stage == "verdict":
        run = io.Run(run_id("test", args.set, args.cut60), **({"root": root} if root else {}))
    else:
        run = io.Run("stage2" + ("-cut60" if args.cut60 else ""), **({"root": root} if root else {}))
    if run.complete():
        raise SystemExit(f"REFUSED: {run.id}/results.json exists; nothing is re-run (plan §9).")
    done = run.done()
    missing = [k for k in test if k not in done]
    if missing:
        raise SystemExit(f"REFUSED: test networks not yet run: {missing}")
    if stage == "verdict":
        res = summarise_test(done, test)
    else:
        nets = [done[k] for k in test]
        d = [n["scores"]["chosen"]["score"] - n["scores"]["default"]["score"] for n in nets]
        res = {"networks": test, "label": "Stage 2, robustness (D51 item 11)",
               "primary": M.verdict(d, [n["scores"]["chosen"]["exposure"] for n in nets],
                                    [n["scores"]["default"]["exposure"] for n in nets])}
    res["inputs_sha256"] = {k: sha256_file(run.netdir / f"{k}.json") for k in test}
    io.write_json(run.results, res)
    p = res["primary"]
    print(f"{run.id}: {p['outcome']} (better {p['better']}, equal {p['equal']}, worse {p['worse']}, "
          f"p = {p['p']:.4f}). Full results in {run.results}.")


# ------------------------------------------------------------------ timing (self-test networks only)
def cmd_timing(args):
    lo, hi = (int(x) for x in args.seeds.split("-"))
    first = PLAN["networks"]["selftest_seeds_from"] + 100
    if lo < first:
        raise SystemExit(f"REFUSED: timing uses self-test seeds from {first} (never the study's, never the trial's).")
    ks = list(range(lo, hi + 1))
    root = io.scratch_dir() if not args.out else Path(args.out)
    run = io.Run(f"timing-{args.stage}", root=root)
    choice = {"chosen": {"weights": TIMING_CHOICE["chosen"]}, "risk_blind": {"weights": TIMING_CHOICE["risk_blind"]}}
    pr = lambda k, rec: io.path_rule_set(rec)  # noqa: E731
    t0 = time.monotonic()
    if args.stage == "tune":
        done_now, fin = stage_networks(ks, tune_job, None, pr, run, args.max_minutes)
    elif args.stage == "test":
        done_now, fin = stage_networks(ks, lambda c, r, i: test_job(c, r, i, choice), None, pr, run, args.max_minutes)
    else:
        s2 = {}

        def s2_cands(k, rec):
            s2[k] = stage2_paths(rec, selftest=True)
            return sorted({a for p in s2[k]["paths"] for a in p["asset_sequence"]})
        done_now, fin = stage_networks(ks, lambda c, r, i: stage2_job(c, r, i, choice), None, s2_cands, run,
                                       args.max_minutes, paths_of=lambda k, r: s2[k]["paths"])
    wall = time.monotonic() - t0
    secs = {k: v["seconds"] for k, v in run.done().items()}
    print(json.dumps({"stage": args.stage, "networks": len(secs), "finished": fin, "wall_seconds": round(wall, 1),
                      "per_network_max": max(secs.values()), "per_network_mean": round(sum(secs.values()) / len(secs), 3),
                      "slowest": max(secs, key=secs.get), "out": str(run.dir)}))


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("check")
    for name in ("tune", "choose", "test", "verdict", "testbed", "stage2", "stage2-verdict"):
        p = sub.add_parser(name)
        p.add_argument("--batch")
        p.add_argument("--set", default="L", choices=["L", "path_rule"])
        p.add_argument("--cut60", action="store_true")
        p.add_argument("--max-minutes", type=float, default=9.0)
    t = sub.add_parser("timing")
    t.add_argument("stage", choices=["tune", "test", "stage2"])
    t.add_argument("--seeds", required=True)
    t.add_argument("--out")
    t.add_argument("--max-minutes", type=float, default=9.0)
    args = ap.parse_args()
    if args.cmd == "check":
        cmd_check(args)
    elif args.cmd in ("tune", "test", "testbed", "stage2"):
        cmd_study(args)
    elif args.cmd == "choose":
        cmd_choose(args)
    elif args.cmd == "verdict":
        cmd_verdict(args)
    elif args.cmd == "stage2-verdict":
        cmd_verdict(args, stage="stage2-verdict")
    else:
        cmd_timing(args)


if __name__ == "__main__":
    main()
