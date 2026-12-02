"""Post-hoc descriptive counts for the results document (docs/03-tuning-study-results.md).

POST HOC. Written on 2 December 2026, after B3 and B4 ran and were independently
checked, at the user's request that the results document include the
after-the-fact observations, clearly labelled. Nothing here was declared before
the runs, nothing here is a test, and nothing here changes a verdict (D53, D54).

It reads saved files only and computes no measure: every number is a count, mean,
median or comparison of numbers the frozen runner saved in
    data/tuning/runs/test-L/networks/41-80.json   (B3's test, written paths)
    data/tuning/runs/stage2/networks/41-80.json   (B4's Stage 2, route-rule paths)
plus machine types from data/tuning/networks/networks.jsonl, and one exact
binomial power table. It imports nothing from src/ or the runner, so its counts
are a second, independent count of the post-hoc figures that the B4 check thread
reported in its thesis analysis (project files, tuning/B3-B4-thesis-analysis.md).
"Higher" means a > b + 1e-9, the study's tie tolerance (plan.json).

    python scripts/tuning_posthoc.py
        writes data/tuning/analysis/posthoc-counts.json (refuses to overwrite it)
        and prints a short summary
    python scripts/tuning_posthoc.py --out FILE
        writes elsewhere (for a re-count that must not touch the committed file)
"""
from __future__ import annotations

import argparse
import json
import math
import statistics
import sys
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TUNING = ROOT / "data" / "tuning"
OUT = TUNING / "analysis" / "posthoc-counts.json"
TOL = json.loads((TUNING / "plan.json").read_text())["selection"]["tie_tolerance"]
TEST = range(41, 81)
METHODS = ("greedy@default", "greedy@chosen", "greedy@risk_blind", "variant@default",
           "variant@chosen", "centrality_undirected", "centrality_directed", "random",
           "coverage_max")
SCORE_KEY = {"greedy@default": "default", "greedy@chosen": "chosen",
             "greedy@risk_blind": "risk_blind"}


def load(folder: str, k: int) -> dict:
    return json.loads((TUNING / "runs" / folder / "networks" / f"{k}.json").read_text())


def cmp(a: float, b: float) -> int:
    return 1 if a > b + TOL else (-1 if a < b - TOL else 0)


def tally(pairs) -> dict:
    """pairs: list of (a, b). Counts a higher / equal / lower, and the differences a - b."""
    signs = [cmp(a, b) for a, b in pairs]
    diffs = [a - b for a, b in pairs]
    return {"higher": signs.count(1), "equal": signs.count(0), "lower": signs.count(-1),
            "mean_diff": round(statistics.fmean(diffs), 6),
            "median_diff": round(statistics.median(diffs), 6)}


def cell_score(c: dict) -> float:
    # 03-tuning-study.md §6: mean of held-out catches (per-fold form), detection, earliness
    return (c["caught_per_fold"] + c["detection"] + c["earliness"]) / 3.0


def cells_by(net: dict) -> dict:
    out = {}
    for c in net["cells"]:
        out[(c["key"], c["budget"])] = c
    return out


def net_score(net: dict, method: str) -> float:
    s = net["scores"]
    return s[SCORE_KEY.get(method, method)]["score"]


def sign_power(n: int, p_true: float, alpha: float = 0.05) -> float:
    """Exact probability that the two-sided exact sign test rejects at alpha, with n
    untied networks each better with probability p_true."""
    def two_sided_p(k):
        lo = min(k, n - k)
        tail = sum(math.comb(n, i) for i in range(lo + 1))
        return min(Fraction(1), Fraction(2 * tail, 2 ** n))
    pf = Fraction(p_true).limit_denominator(1000)
    return float(sum(math.comb(n, k) * pf ** k * (1 - pf) ** (n - k)
                     for k in range(n + 1) if two_sided_p(k) < Fraction(alpha).limit_denominator(1000)))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, default=OUT)
    args = ap.parse_args()
    if args.out.exists():
        print(f"refusing to overwrite {args.out}", file=sys.stderr)
        return 2

    types = {}
    for line in (TUNING / "networks" / "networks.jsonl").read_text().splitlines():
        d = json.loads(line)
        types[d["k"]] = {m["asset_id"]: m["type"] for m in d["machines"]}

    b3 = {k: load("test-L", k) for k in TEST}
    s2 = {k: load("stage2", k) for k in TEST}
    out: dict = {"label": "POST HOC: counted after B3 and B4 ran and were checked; "
                          "descriptive; no test; changes no verdict",
                 "tie_tolerance": TOL, "networks": [TEST.start, TEST.stop - 1]}

    # 1. Mean network score and exposure of every method, B3 (a check against D53 item 4)
    out["b3_method_means"] = {
        m: {"score": round(statistics.fmean(net_score(b3[k], m) for k in TEST), 4),
            "exposure": round(statistics.fmean(
                b3[k]["scores"][SCORE_KEY.get(m, m)]["exposure"] for k in TEST), 4)}
        for m in METHODS}

    # 2. Per-network comparisons of network scores, B3
    pairs = {
        "centrality_undirected vs greedy@default": ("centrality_undirected", "greedy@default"),
        "centrality_undirected vs greedy@chosen": ("centrality_undirected", "greedy@chosen"),
        "centrality_undirected vs greedy@risk_blind": ("centrality_undirected", "greedy@risk_blind"),
        "centrality_undirected vs variant@default": ("centrality_undirected", "variant@default"),
        "centrality_directed vs greedy@default": ("centrality_directed", "greedy@default"),
        "greedy@default vs random": ("greedy@default", "random"),
        "greedy@chosen vs random": ("greedy@chosen", "random"),
        "greedy@default vs coverage_max": ("greedy@default", "coverage_max"),
        "centrality_undirected vs random": ("centrality_undirected", "random"),
    }
    out["b3_network_comparisons"] = {
        name: tally([(net_score(b3[k], a), net_score(b3[k], b)) for k in TEST])
        for name, (a, b) in pairs.items()}

    # 3. Centrality (undirected) against greedy at the default weights, budget by budget, B3
    per_budget = {}
    for B in (1, 2, 3, 4):
        g = [cells_by(b3[k])[("greedy@default", B)] for k in TEST]
        c = [cells_by(b3[k])[("centrality_undirected", B)] for k in TEST]
        row = {}
        for name, cells in (("greedy@default", g), ("centrality_undirected", c)):
            row[name] = {f: round(statistics.fmean(x[f] for x in cells), 4)
                         for f in ("caught_per_fold", "detection", "earliness", "exposure", "placed")}
            row[name]["cell_score"] = round(statistics.fmean(cell_score(x) for x in cells), 4)
        row["centrality_vs_greedy_cell_score"] = tally(
            [(cell_score(cc), cell_score(gg)) for cc, gg in zip(c, g)])
        for f in ("caught_per_fold", "detection", "earliness", "exposure"):
            row[f"centrality_vs_greedy_{f}"] = tally([(cc[f], gg[f]) for cc, gg in zip(c, g)])
        row["same_placement"] = sum(1 for cc, gg in zip(c, g)
                                    if cc["placement"] is not None and gg["placement"] is not None
                                    and sorted(cc["placement"]) == sorted(gg["placement"]))
        for name, cells in (("greedy@default", g), ("centrality_undirected", c)):
            tcount: dict = {}
            for k, x in zip(TEST, cells):
                for a in x["placement"] or []:
                    t = types[k][a]
                    tcount[t] = tcount.get(t, 0) + 1
            row[name]["decoy_types"] = dict(sorted(tcount.items()))
        per_budget[str(B)] = row
    out["b3_centrality_vs_greedy_by_budget"] = per_budget

    # 4. Where D comes from: identical vs changed full placements (every path known)
    def split(nets, kind):
        groups = {"identical": [0, 0, 0], "changed": [0, 0, 0]}
        d_by_k = {}
        for k in TEST:
            cb = cells_by(nets[k])
            same = all(sorted(cb[("greedy@default", B)]["placement"])
                       == sorted(cb[("greedy@chosen", B)]["placement"]) for B in (1, 2, 3, 4))
            d = nets[k]["scores"]["chosen"]["score"] - nets[k]["scores"]["default"]["score"]
            s = cmp(d, 0.0)
            d_by_k[k] = s
            groups["identical" if same else "changed"][{1: 0, 0: 1, -1: 2}[s]] += 1
        return ({g: {"networks": sum(v), "better": v[0], "equal": v[1], "worse": v[2]}
                 for g, v in groups.items()}, d_by_k)
    split_b3, sign_b3 = split(b3, "B3")
    split_s2, sign_s2 = split(s2, "Stage 2")
    both = {g: {f: split_b3[g][f] + split_s2[g][f] for f in split_b3[g]} for g in split_b3}
    out["placement_split"] = {"B3": split_b3, "stage2": split_s2, "both_stages_summed": both}

    # 5. Does a network's D keep its sign between B3 and Stage 2?
    agree = sum(1 for k in TEST if sign_b3[k] == sign_s2[k])
    n = len(TEST)
    marg = lambda sg, v: sum(1 for k in TEST if sg[k] == v) / n  # noqa: E731
    chance = n * sum(marg(sign_b3, v) * marg(sign_s2, v) for v in (1, 0, -1))
    cross = {f"B3 {a} / Stage 2 {b}": sum(1 for k in TEST if sign_b3[k] == va and sign_s2[k] == vb)
             for a, va in (("better", 1), ("equal", 0), ("worse", -1))
             for b, vb in (("better", 1), ("equal", 0), ("worse", -1))}
    out["sign_agreement"] = {"agree": agree, "of": n, "chance_expectation": round(chance, 2),
                             "crosstab": cross}

    # 6. Power of the pre-declared sign test (exact), at the untied counts that occurred
    out["sign_test_power"] = {f"untied {m}": {f"p_true {p}": round(sign_power(m, p), 3)
                                              for p in (0.6, 0.7, 0.75, 0.8)}
                              for m in (31, 25, 40)}

    # 7. Greedy's rank among every placement of the same size (saved by the runner, D49 (d) T1)
    rank = {}
    for w in ("default", "chosen"):
        for B in ("1", "2", "3", "4"):
            for f in ("detection", "earliness"):
                tot = {"above": 0, "equal": 0, "below": 0}
                for k in TEST:
                    for key, v in b3[k]["greedy_rank"][w][B][f].items():
                        tot[key] += v
                allp = sum(tot.values())
                rank[f"{w} B={B} {f}"] = {**tot, "share_at_or_below_greedy":
                                          round((tot["equal"] + tot["below"]) / allp, 3)}
    out["b3_greedy_rank_pooled"] = rank

    text = json.dumps(out, indent=1, sort_keys=False) + "\n"
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(text)

    c = out["b3_network_comparisons"]
    print("POST HOC, descriptive, no test.")
    print("centrality_undirected vs greedy@default:", c["centrality_undirected vs greedy@default"])
    print("greedy@default vs random:", c["greedy@default vs random"])
    print("B=1,2 cell score:", {B: (per_budget[B]["centrality_undirected"]["cell_score"],
                                    per_budget[B]["greedy@default"]["cell_score"]) for B in ("1", "2")})
    print("placement split both stages:", both)
    print("sign agreement:", out["sign_agreement"]["agree"], "chance", out["sign_agreement"]["chance_expectation"])
    print("wrote", args.out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
