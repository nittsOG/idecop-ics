"""B4's pre-declared descriptive analysis of Stage 2 (data/tuning/tasks/B4.md §5). Batch B4.

Written, self-tested on self-test networks and frozen (stage "B4 opening") before
Stage 2 runs on any study network, so what it reports cannot follow the result.

It reads saved files only: Stage 2's per-network results and results.json, B3's
test per-network results (the same 40 networks under the written paths), and the
frozen inputs (networks.jsonl, stage2.jsonl, candidates.csv). It computes no
measure: every number is a count, mean, correlation or comparison of numbers the
frozen runner saved, or a property of a frozen input. Comparisons use the
runner's own functions (measures.compare, measures.verdict), so "higher" and
"better" mean exactly what they mean in the runner (a > b + 1e-9). Nothing here
is a verdict except the runner's own primary, which it re-derives as a check;
D51 item 12 gives every other comparison as counts without tests.

    python scripts/tuning_b4_analysis.py --batch B4
        reads data/tuning/runs/stage2/ and data/tuning/runs/test-L/, writes
        data/tuning/analysis/B4-analysis.json (refuses to overwrite it)
    python scripts/tuning_b4_analysis.py --selftest STAGE2_DIR TEST_DIR 90101-90110 --out FILE
        the same on the `tuning_run.py timing stage2|test --seeds ... --out DIR` folders
        of self-test networks (regenerated here; their path-rule set stands in for L)
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.tuning import measures as M  # noqa: E402
from src.tuning import runio as io  # noqa: E402

OUT = ROOT / "data" / "tuning" / "analysis" / "B4-analysis.json"
KEYS = ("caught_per_fold", "caught_fixed", "detection", "earliness", "exposure", "placed")
ENTRY_TYPES = ("Firewall", "Jump host", "Engineering workstation")
TARGET_TYPES = ("PLC", "RTU", "Historian")


# ------------------------------------------------------------------ small helpers
def mean(v):
    return sum(v) / len(v) if v else None


def ranks(v):
    """Average ranks (1-based), ties shared."""
    order = sorted(range(len(v)), key=lambda i: v[i])
    r = [0.0] * len(v)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and abs(v[order[j + 1]] - v[order[i]]) <= M.TOL:
            j += 1
        for t in range(i, j + 1):
            r[order[t]] = (i + j) / 2 + 1
        i = j + 1
    return r


def pearson(a, b):
    ma, mb = mean(a), mean(b)
    sa = math.sqrt(sum((x - ma) ** 2 for x in a))
    sb = math.sqrt(sum((y - mb) ** 2 for y in b))
    if sa == 0 or sb == 0:
        return None
    return sum((x - ma) * (y - mb) for x, y in zip(a, b)) / (sa * sb)


def sign(d):
    return "better" if d > M.TOL else ("worse" if d < -M.TOL else "equal")


def cmp_counts(a, b):
    out = {"higher": 0, "equal": 0, "lower": 0}
    for x, y in zip(a, b):
        out[{"win": "higher", "tie": "equal", "loss": "lower"}[M.compare(x, y)]] += 1
    return out


def cell(net, key, B):
    return next(c for c in net["cells"] if c["key"] == key and c["budget"] == B)


def load_dir(d: Path, ks):
    out = {}
    for k in ks:
        p = d / "networks" / f"{k}.json"
        if p.exists():
            out[k] = json.loads(p.read_text(encoding="utf-8"))
    return out


def written_paths(rec):
    out = []
    for p in rec["paths"]:
        seq = [s["asset_id"] for s in p["steps"]]
        out.append({"asset_sequence": seq, "length": len(seq), "target": p.get("target", seq[-1])})
    return out


# ------------------------------------------------------------------ A1: the inputs
def inputs_analysis(recs, s2, L):
    per, agg = [], {"entry_s2": {}, "target_s2": {}, "entry_written": {}, "target_written": {}}
    for k in sorted(s2):
        rec = recs[k]
        types = {m["asset_id"]: m["type"] for m in rec["machines"]}
        directed = {(a, b) for a, b, _ in rec["edges"]}
        W = written_paths(rec)
        S = s2[k]["paths"]
        on_s = sorted({a for p in S for a in p["asset_sequence"]})
        on_w = sorted({a for p in W for a in p["asset_sequence"]})
        Lk = sorted(L[k])
        inter = sorted(set(Lk) & set(on_s))
        union = sorted(set(Lk) | set(on_s))
        wseqs = {tuple(p["asset_sequence"]) for p in W}
        reverse_hops = reverse_paths = switch_paths = 0
        for p in S:
            seq = p["asset_sequence"]
            rev = sum(1 for a, b in zip(seq, seq[1:]) if (a, b) not in directed and (b, a) in directed)
            reverse_hops += rev
            reverse_paths += 1 if rev else 0
            switch_paths += 1 if any(types[a] == "Backup switch" for a in seq) else 0
        for name, paths in (("s2", S), ("written", W)):
            for p in paths:
                e, t = types[p["asset_sequence"][0]], types[p["target"]]
                agg[f"entry_{name}"][e] = agg[f"entry_{name}"].get(e, 0) + 1
                agg[f"target_{name}"][t] = agg[f"target_{name}"].get(t, 0) + 1
        per.append({"k": k, "machines": sum(1 for m in rec["machines"] if m["type"] != "Attacker"),
                    "paths_written": len(W), "paths_s2": len(S),
                    "mean_len_written": mean([p["length"] for p in W]), "mean_len_s2": mean([p["length"] for p in S]),
                    "two_step_s2": sum(1 for p in S if p["length"] == 2),
                    "routes_available_s2": s2[k].get("routes_available"), "shortfall_s2": s2[k].get("shortfall"),
                    "L": len(Lk), "on_written": len(on_w), "L_equals_on_written": Lk == on_w,
                    "s2_candidates": len(on_s), "both": len(inter), "s2_only": len(on_s) - len(inter),
                    "L_only": len(Lk) - len(inter), "jaccard": len(inter) / len(union) if union else None,
                    "s2_paths_equal_to_a_written_path": sum(1 for p in S if tuple(p["asset_sequence"]) in wseqs),
                    "s2_reverse_hops": reverse_hops, "s2_paths_with_reverse_hop": reverse_paths,
                    "s2_paths_through_backup_switch": switch_paths})

    def summ(key):
        v = [r[key] for r in per if r[key] is not None]
        return {"min": min(v), "max": max(v), "mean": mean(v), "total": sum(v)}
    keys = ("machines", "paths_written", "paths_s2", "mean_len_written", "mean_len_s2", "two_step_s2",
            "routes_available_s2", "shortfall_s2", "L", "s2_candidates", "both", "s2_only", "L_only", "jaccard",
            "s2_paths_equal_to_a_written_path", "s2_reverse_hops", "s2_paths_with_reverse_hop",
            "s2_paths_through_backup_switch")
    return {"per_network": per, "summary": {k: summ(k) for k in keys},
            "L_equals_on_written_all": all(r["L_equals_on_written"] for r in per),
            "s2_candidates_superset_of_L": sum(1 for r in per if r["L_only"] == 0),
            "first_step_types": {"stage2": agg["entry_s2"], "written": agg["entry_written"]},
            "target_types": {"stage2": agg["target_s2"], "written": agg["target_written"]}}


# ------------------------------------------------------------------ A2-A5, A7: Stage 2's results
def stage2_analysis(nets, ks, recs, saved_results):
    d = [nets[k]["scores"]["chosen"]["score"] - nets[k]["scores"]["default"]["score"] for k in ks]
    dfx = [nets[k]["scores"]["chosen"]["score_fixed"] - nets[k]["scores"]["default"]["score_fixed"] for k in ks]
    ec = [nets[k]["scores"]["chosen"]["exposure"] for k in ks]
    ed = [nets[k]["scores"]["default"]["exposure"] for k in ks]
    primary = M.verdict(d, ec, ed)
    out = {"primary_rederived": primary,
           "primary_equals_runner": (saved_results or {}).get("primary") == primary if saved_results else None,
           "fixed_form_beside": M.verdict(dfx, ec, ed),
           "per_network": [{"k": k, "D": a, "D_fixed": b, "exposure_chosen": x, "exposure_default": y,
                            "score_default": nets[k]["scores"]["default"]["score"],
                            "score_chosen": nets[k]["scores"]["chosen"]["score"]}
                           for k, a, b, x, y in zip(ks, d, dfx, ec, ed)],
           "chosen_more_exposed_networks": sum(1 for x, y in zip(ec, ed) if x > y + M.TOL),
           "chosen_less_exposed_networks": sum(1 for x, y in zip(ec, ed) if x < y - M.TOL)}
    # A3: per measure and budget, chosen against default (higher / equal / lower), and the means
    pm, means = {}, {}
    for B in M.BUDGETS:
        a = [cell(nets[k], "greedy@chosen", B) for k in ks]
        b = [cell(nets[k], "greedy@default", B) for k in ks]
        for key in KEYS:
            pm[f"B={B} | {key}"] = cmp_counts([c[key] for c in a], [c[key] for c in b])
            means[f"B={B} | {key}"] = {"chosen": mean([c[key] for c in a]), "default": mean([c[key] for c in b])}
    out["per_measure_per_budget"] = pm
    out["means_per_budget"] = means
    # A4: early stops, decoys, identical placements
    out["greedy_stops_early"] = {w: {B: sum(1 for k in ks if cell(nets[k], f"greedy@{w}", B)["stops_early"])
                                     for B in M.BUDGETS} for w in ("default", "chosen")}
    out["identical_placement"] = {B: sum(1 for k in ks if cell(nets[k], "greedy@chosen", B)["placement"]
                                         == cell(nets[k], "greedy@default", B)["placement"]) for B in M.BUDGETS}
    out["networks_identical_at_every_budget"] = sum(
        1 for k in ks if all(cell(nets[k], "greedy@chosen", B)["placement"] == cell(nets[k], "greedy@default", B)["placement"]
                             for B in M.BUDGETS))
    # A5: the score's three parts, averaged over budgets, per weighting; and their signs per network
    parts = {}
    for w in ("default", "chosen"):
        for key in ("caught_per_fold", "detection", "earliness"):
            parts[f"{w} | {key}"] = mean([mean([cell(nets[k], f"greedy@{w}", B)[key] for B in M.BUDGETS]) for k in ks])
    out["score_parts_mean"] = parts
    out["score_parts_signs"] = {key: cmp_counts([mean([cell(nets[k], "greedy@chosen", B)[key] for B in M.BUDGETS]) for k in ks],
                                                [mean([cell(nets[k], "greedy@default", B)[key] for B in M.BUDGETS]) for k in ks])
                                for key in ("caught_per_fold", "caught_fixed", "detection", "earliness")}
    out["placement_roles"] = placement_roles(nets, ks, recs)
    return out


def placement_roles(nets, ks, recs):
    """A7: where greedy's decoys sit, with every path known (the cells' `placement`):
    on an entry machine (a path's possible first step), a target type, or elsewhere; and
    on an exposed device."""
    out = {}
    for w in ("default", "chosen"):
        c = {"entry": 0, "target": 0, "other": 0, "exposed": 0, "decoys": 0}
        for k in ks:
            types = {m["asset_id"]: m["type"] for m in recs[k]["machines"]}
            exposed = set(recs[k]["exposed"])
            for B in M.BUDGETS:
                for a in cell(nets[k], f"greedy@{w}", B)["placement"] or []:
                    c["decoys"] += 1
                    t = types[a]
                    c["entry" if t in ENTRY_TYPES else "target" if t in TARGET_TYPES else "other"] += 1
                    c["exposed"] += 1 if a in exposed else 0
        out[w] = c
    return out


# ------------------------------------------------------------------ A6: against B3, the same networks
def against_b3(s2nets, b3nets, ks, recs):
    ks = [k for k in ks if k in b3nets]
    if not ks:
        return {"networks": 0}
    d2 = [s2nets[k]["scores"]["chosen"]["score"] - s2nets[k]["scores"]["default"]["score"] for k in ks]
    d3 = [b3nets[k]["scores"]["chosen"]["score"] - b3nets[k]["scores"]["default"]["score"] for k in ks]
    table = {f"B3 {a} / Stage 2 {b}": sum(1 for x, y in zip(d3, d2) if sign(x) == a and sign(y) == b)
             for a in ("better", "equal", "worse") for b in ("better", "equal", "worse")}
    same_place = {B: sum(1 for k in ks if cell(s2nets[k], "greedy@default", B)["placement"]
                         == cell(b3nets[k], "greedy@default", B)["placement"]) for B in M.BUDGETS}
    sd2 = [s2nets[k]["scores"]["default"]["score"] for k in ks]
    sd3 = [b3nets[k]["scores"]["default"]["score"] for k in ks]
    return {"networks": len(ks), "sign_table": table,
            "same_sign": sum(1 for x, y in zip(d3, d2) if sign(x) == sign(y)),
            "pearson_D": pearson(d3, d2), "spearman_D": pearson(ranks(d3), ranks(d2)),
            "mean_D": {"B3": mean(d3), "stage2": mean(d2)},
            "mean_score": {"B3 default": mean(sd3), "B3 chosen": mean([b3nets[k]["scores"]["chosen"]["score"] for k in ks]),
                           "stage2 default": mean(sd2), "stage2 chosen": mean([s2nets[k]["scores"]["chosen"]["score"] for k in ks])},
            "default_score_higher_in_stage2": cmp_counts(sd2, sd3),
            "pearson_default_score": pearson(sd3, sd2),
            "same_default_placement_per_budget": same_place,
            "b3_placement_roles": placement_roles(b3nets, ks, recs),
            "per_network": [{"k": k, "D_B3": x, "D_stage2": y} for k, x, y in zip(ks, d3, d2)]}


# ------------------------------------------------------------------ main
def run(s2dir: Path, b3dir: Path, ks, recs, s2, L, saved_results):
    s2nets = load_dir(s2dir, ks)
    missing = [k for k in ks if k not in s2nets]
    if missing:
        raise SystemExit(f"REFUSED: Stage 2 results missing for networks {missing}")
    for k in ks:   # the saved results were computed from these inputs
        on_s = sorted({a for p in s2[k]["paths"] for a in p["asset_sequence"]})
        if s2nets[k]["inputs"]["candidates"] != on_s:
            raise SystemExit(f"REFUSED: network {k}'s saved candidates are not the path rule on its Stage 2 paths")
        if s2nets[k]["stats"]["paths"] != len(s2[k]["paths"]):
            raise SystemExit(f"REFUSED: network {k}'s saved path count differs from its Stage 2 paths")
    b3nets = load_dir(b3dir, ks)
    return {"label": "B4's pre-declared descriptive analysis (tasks/B4.md §5); counts and means of saved numbers, "
                     "no measure computed, no verdict but the runner's own primary, re-derived as a check",
            "networks": ks,
            "A1_inputs": inputs_analysis(recs, s2, L),
            "A2_A5_A7_stage2": stage2_analysis(s2nets, ks, recs, saved_results),
            "A6_against_B3": against_b3(s2nets, b3nets, ks, recs)}


def summary_lines(res):
    p = res["A2_A5_A7_stage2"]["primary_rederived"]
    f = res["A2_A5_A7_stage2"]["fixed_form_beside"]
    a6 = res["A6_against_B3"]
    a1 = res["A1_inputs"]["summary"]
    yield (f"Stage 2 primary: {p['outcome']} (better {p['better']}, equal {p['equal']}, worse {p['worse']}, "
           f"p = {p['p']:.4f}); equals the runner's: {res['A2_A5_A7_stage2']['primary_equals_runner']}")
    yield f"fixed form beside: {f['outcome']} ({f['better']}/{f['equal']}/{f['worse']})"
    yield (f"inputs: Stage 2 candidates mean {a1['s2_candidates']['mean']:.2f} vs L {a1['L']['mean']:.2f}; "
           f"Jaccard mean {a1['jaccard']['mean']:.3f}; paths equal to a written path {a1['s2_paths_equal_to_a_written_path']['total']}")
    if a6.get("networks"):
        yield (f"against B3 ({a6['networks']} networks): same sign {a6['same_sign']}; "
               f"Spearman D {a6['spearman_D'] if a6['spearman_D'] is None else round(a6['spearman_D'], 3)}")


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--batch")
    ap.add_argument("--selftest", nargs=3, metavar=("STAGE2_DIR", "TEST_DIR", "SEEDS"))
    ap.add_argument("--out")
    args = ap.parse_args()
    if args.selftest:
        from src.tuning.export import canonical, record as net_record
        from src.tuning.generator import generate
        from src.tuning.stage2 import stage2_paths
        lo, hi = (int(x) for x in args.selftest[2].split("-"))
        if lo < 90101:
            raise SystemExit("REFUSED: --selftest takes self-test seeds from 90101 only")
        ks = list(range(lo, hi + 1))
        recs = {k: json.loads(canonical(net_record(generate(k))).decode("utf-8")) for k in ks}
        s2 = {k: stage2_paths(recs[k], selftest=True) for k in ks}
        L = {k: io.path_rule_set(recs[k]) for k in ks}
        res = run(Path(args.selftest[0]), Path(args.selftest[1]), ks, recs, s2, L, None)
        out = Path(args.out) if args.out else None
    else:
        if args.batch != "B4":
            raise SystemExit("REFUSED: the study's Stage 2 results are read only with --batch B4")
        tuning, ks = io.network_ranges(False)
        frozen = io.frozen_records()
        recs = {k: json.loads(frozen[k]) for k in ks}
        s2 = io.frozen_stage2()
        L = {}
        with open(io.CANDIDATES, encoding="utf-8", newline="") as fh:
            for r in csv.DictReader(fh):
                if r["L"] == "1":
                    L.setdefault(int(r["network"]), []).append(int(r["asset_id"]))
        s2dir, b3dir = io.RUNS / "stage2", io.RUNS / "test-L"
        if not (s2dir / "results.json").exists():
            raise SystemExit("REFUSED: run `tuning_run.py stage2-verdict --batch B4` first")
        saved = json.loads((s2dir / "results.json").read_text(encoding="utf-8"))
        res = run(s2dir, b3dir, ks, recs, s2, L, saved)
        out = Path(args.out) if args.out else OUT
        if out.exists():
            raise SystemExit(f"REFUSED: {out} exists; the analysis is written once")
    if out:
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(res, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    for line in summary_lines(res):
        print(line)
    if out:
        print(f"full analysis: {out}")


if __name__ == "__main__":
    main()
