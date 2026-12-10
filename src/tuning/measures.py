"""
The tuning study's measures, 03-tuning-study.md §6, §8 and §9 (D51 items 8-12). Batch B2b.

Every number comes from Phase D's frozen functions, called unchanged:
greedy and centrality_baseline (src/optimizer/baselines.py), score
(src/optimizer/metrics.py), leave_one_path_out (src/evaluation/holdout.py),
build_population and evaluate_placement (src/evaluation/simulation.py),
coverage_maximal_placements (src/evaluation/comparators.py), and load_graph,
compute_criticality, compute_centrality, load_conduit_sl and load_attack_paths
(src/graph_model). This module only decides which candidates and paths each
call receives, and averages what comes back. It changes no method, weight, K
or input, and it never reads a study network by itself: the runner
(scripts/tuning_run.py) decides what it is run on (plan §9).

Terms, as the specification uses them:
- L: the network's candidate set (D51 item 7). The path-rule set is passed in
  its place when the study is repeated on it.
- held-out paths caught: leave-one-path-out (Phase D's function), in two
  forms (D51 item 10 (e)). *Per-fold, primary:* a fold's candidates are L
  restricted to machines on at least one training path. *Fixed, beside it:* L
  in every fold, Phase D's form.
- simulated detection and earliness: Phase D's primary population (slack 1,
  footholds every machine but the Attacker and the controllers, objectives
  every controller and path target, routes on the undirected graph without
  the Attacker), for the placement chosen on all paths.
- Score(w, network): the mean over budgets 1-4 of the mean of (held-out paths
  caught / paths, detection, earliness). Exposure(w, network): the mean over
  budgets of F's Risk term, sum of detectability over K = 4 (metrics.score).
"""
from __future__ import annotations

import math
import sqlite3
from itertools import combinations, product
from pathlib import Path

from src.evaluation.comparators import coverage_maximal_placements
from src.evaluation.holdout import leave_one_path_out
from src.evaluation.simulation import PRIMARY_SLACK, build_population, evaluate_placement, route_graph
from src.graph_model import (DB_PATH, compute_centrality, compute_criticality, load_attack_paths,
                             load_conduit_sl, load_graph)
from src.optimizer.baselines import centrality_baseline, greedy
from src.optimizer.metrics import score as f_metrics

from . import PLAN

TOL = PLAN["selection"]["tie_tolerance"]                 # 1e-9: Phase D's tolerance, D51 item 12 (f)
SMALL_LOSS = PLAN["verdict"]["small_loss_reported_below"]  # 0.01: losses under it are counted
SIG = PLAN["verdict"]["alpha"]                            # 0.05
BUDGETS = tuple(PLAN["budgets"])                          # (1, 2, 3, 4)
DEFAULT = tuple(float(v) for v in PLAN["weights"]["default"])
CENTRALITY_TIE = 1e-12   # betweenness values this close count as tied in the variant's fill (§8)


class ConduitMismatch(RuntimeError):
    """The frozen compute_criticality reads conduits from the testbed database's
    path, not the network's (B2a's note). The study refuses a network on which
    the two would give different ConduitSL values."""


def grid() -> list[tuple[float, float, float, float, float]]:
    """The 750 weightings of D51 item 8 (b), in the order (alpha, beta, gamma, delta, epsilon)."""
    w = PLAN["weights"]
    out = [tuple(float(v) for v in t) for t in product(w["alpha"], w["beta"], w["gamma"], w["delta"], w["epsilon"])]
    assert len(out) == w["combinations"] == 750
    return out


# ------------------------------------------------------------------ the network
def network_context(db_path: Path, candidates, paths: list[dict] | None = None,
                    testbed_db: Path = DB_PATH) -> dict:
    """Everything the measures read about one network, from its own database.

    `candidates`: asset ids of L (or of the path-rule set). `paths`: the
    network's own paths by default (load_attack_paths); Stage 2 passes its
    route-rule paths instead (03-tuning-study.md §10)."""
    db_path = Path(db_path)
    if not Path(testbed_db).exists():
        raise SystemExit(f"The testbed database is needed (B2a's note on compute_criticality): {testbed_db}")
    g = load_graph(db_path)
    own, testbed = load_conduit_sl(g, db_path), load_conduit_sl(g, testbed_db)
    if own != testbed:
        raise ConduitMismatch(f"{db_path.name}: ConduitSL from the network's own conduits differs from the "
                              "testbed database's, which the frozen compute_criticality reads (B2a's note).")
    crit = compute_criticality(g)
    conn = sqlite3.connect(db_path)
    risk = {a: (r or 0.0) for a, r in conn.execute("SELECT asset_id, detectability_risk FROM candidate_locations")}
    conn.close()
    P = load_attack_paths(db_path) if paths is None else paths
    for p in P:
        if p["length"] < 2 or p["target"] not in p["asset_sequence"]:
            raise ValueError(f"{p['name']}: a path needs two steps and its target among them (D33)")
    L = sorted(int(c) for c in candidates)
    missing = [c for c in L if c not in g]
    if missing:
        raise ValueError(f"candidates not in the network: {missing}")
    u = route_graph(g)
    return {"graph": g, "crit": crit, "risk": risk, "paths": P, "candidates": L,
            "central_undirected": compute_centrality(u),            # D49 (d): primary
            "central_directed": {n: crit[n]["central"] for n in crit},  # Phase D's, beside it
            "population": build_population(g, P, PRIMARY_SLACK),
            "names": {n: g.nodes[n]["name"] for n in g}}


def on_paths(paths: list[dict]) -> set[int]:
    return {a for p in paths for a in p["asset_sequence"]}


def fold_candidates(L, train: list[dict]) -> list[int]:
    """Per-fold form (D51 item 10 (e)): L restricted to machines on a training path."""
    keep = on_paths(train)
    return [c for c in L if c in keep]


# ------------------------------------------------------------------ placements
def greedy_place(ctx, cands, paths, budget, w) -> set[int]:
    return greedy(cands, paths, ctx["crit"], ctx["risk"], budget, w)[0]


def variant_place(ctx, cands, paths, budget, w) -> list[set[int]]:
    """§8: greedy's placement, its unused budget filled by the remaining
    candidates of highest undirected betweenness (no Attacker node). Ties at
    the cut-off: every completion, equally weighted."""
    x = greedy_place(ctx, cands, paths, budget, w)
    rest = [c for c in cands if c not in x]
    need = min(budget - len(x), len(rest))
    if need <= 0:
        return [set(x)]
    bc = ctx["central_undirected"]
    vals = sorted((bc.get(c, 0.0) for c in rest), reverse=True)
    cut = vals[need - 1]
    above = [c for c in rest if bc.get(c, 0.0) > cut + CENTRALITY_TIE]
    tied = [c for c in rest if abs(bc.get(c, 0.0) - cut) <= CENTRALITY_TIE]
    r = need - len(above)
    return [set(x) | set(above) | set(t) for t in combinations(tied, r)]


def centrality_place(ctx, cands, paths, budget, which: str) -> set[int]:
    """Phase D's centrality comparator (top B by score; ties by candidate order),
    with the undirected definition (primary, D49 (d)) or Phase D's directed one."""
    scores = ctx["central_undirected"] if which == "undirected" else ctx["central_directed"]
    return centrality_baseline(cands, scores, paths, ctx["crit"], ctx["risk"], budget, DEFAULT)[0]


def all_placements(cands, budget) -> list[set[int]]:
    """Random's population: every placement of min(B, |cands|) candidates (D49 (d))."""
    k = min(budget, len(cands))
    return [set(c) for c in combinations(sorted(cands), k)]


# ------------------------------------------------------------------ measures
def sim_mean(ctx, placements: list[set[int]]) -> dict:
    vals = [evaluate_placement(x, ctx["population"]) for x in placements]
    return {k: sum(v[k] for v in vals) / len(vals) for k in ("detection", "before_objective", "earliness")}


def lopo(ctx, method, budget, w, form: str) -> dict:
    """Held-out paths caught, leave-one-path-out (Phase D's function), for one
    method in one form. Returns Phase D's dict (hits, earliness, crit_weighted, folds)."""
    L, P = ctx["candidates"], ctx["paths"]

    def cands(train):
        return fold_candidates(L, train) if form == "per_fold" else L

    if method == "greedy":
        place = lambda train: [greedy_place(ctx, cands(train), train, budget, w)]  # noqa: E731
    elif method == "variant":
        place = lambda train: variant_place(ctx, cands(train), train, budget, w)  # noqa: E731
    elif method in ("centrality_undirected", "centrality_directed"):
        which = method.split("_")[1]
        place = lambda train: [centrality_place(ctx, cands(train), train, budget, which)]  # noqa: E731
    elif method == "random":
        place = lambda train: all_placements(cands(train), budget)  # noqa: E731
    elif method == "coverage_max":
        place = lambda train: coverage_maximal_placements(cands(train), train, budget)  # noqa: E731
    else:
        raise ValueError(method)
    return leave_one_path_out(place, P, ctx["crit"])


def full_placements(ctx, method, budget, w) -> list[set[int]]:
    """The placement(s) a method makes knowing every path, with L."""
    L, P = ctx["candidates"], ctx["paths"]
    if method == "greedy":
        return [greedy_place(ctx, L, P, budget, w)]
    if method == "variant":
        return variant_place(ctx, L, P, budget, w)
    if method in ("centrality_undirected", "centrality_directed"):
        return [centrality_place(ctx, L, P, budget, method.split("_")[1])]
    if method == "random":
        return all_placements(L, budget)
    if method == "coverage_max":
        return coverage_maximal_placements(L, P, budget)
    raise ValueError(method)


def cell(ctx, method, budget, w=DEFAULT) -> dict:
    """One method at one budget: both hold-out forms, the simulation, exposure
    and decoy counts (means over equally likely placements)."""
    n = len(ctx["paths"])
    full = full_placements(ctx, method, budget, w)
    sim = sim_mean(ctx, full)
    pf, fx = lopo(ctx, method, budget, w, "per_fold"), lopo(ctx, method, budget, w, "fixed")
    exposure = sum(f_metrics(x, ctx["paths"], ctx["crit"], ctx["risk"], w).risk for x in full) / len(full)
    placed = sum(len(x) for x in full) / len(full)
    return {"method": method, "budget": budget, "weights": list(w), "n_paths": n,
            "hits_per_fold": pf["hits"], "hits_fixed": fx["hits"],
            "caught_per_fold": pf["hits"] / n, "caught_fixed": fx["hits"] / n,
            "lopo_earliness_per_fold": pf["earliness"], "lopo_earliness_fixed": fx["earliness"],
            "detection": sim["detection"], "before_objective": sim["before_objective"],
            "earliness": sim["earliness"], "exposure": exposure, "placed": placed,
            "n_placements": len(full),
            "placement": sorted(full[0]) if len(full) == 1 else None,
            "stops_early": (placed < min(budget, len(ctx["candidates"])) - TOL) if method == "greedy" else None}


def cell_score(c: dict, form: str = "per_fold") -> float:
    """§6: the mean of (held-out paths caught / paths, detection, earliness) at one budget."""
    caught = c["caught_per_fold"] if form == "per_fold" else c["caught_fixed"]
    return (caught + c["detection"] + c["earliness"]) / 3.0


def network_score(cells_by_budget: list[dict], form: str = "per_fold") -> float:
    return sum(cell_score(c, form) for c in cells_by_budget) / len(cells_by_budget)


def network_exposure(cells_by_budget: list[dict]) -> float:
    return sum(c["exposure"] for c in cells_by_budget) / len(cells_by_budget)


# ------------------------------------------------------------------ tuning
def tune_network(ctx, weightings=None) -> dict:
    """Greedy under every weighting at every budget (§6), as compact rows:
    for each weighting, [score per-fold, score fixed, exposure] and per budget
    [hits per-fold, hits fixed, detection, earliness, exposure, placed]."""
    ws = grid() if weightings is None else weightings
    n = len(ctx["paths"])
    rows, sim_cache = [], {}
    for w in ws:
        per_b = []
        for B in BUDGETS:
            x = greedy_place(ctx, ctx["candidates"], ctx["paths"], B, w)
            key = frozenset(x)
            if key not in sim_cache:
                sim_cache[key] = evaluate_placement(x, ctx["population"])
            s = sim_cache[key]
            pf = lopo(ctx, "greedy", B, w, "per_fold")["hits"]
            fx = lopo(ctx, "greedy", B, w, "fixed")["hits"]
            risk = f_metrics(x, ctx["paths"], ctx["crit"], ctx["risk"], w).risk
            per_b.append([pf, fx, s["detection"], s["earliness"], risk, len(x)])
        sc_pf = sum((b[0] / n + b[2] + b[3]) / 3.0 for b in per_b) / len(per_b)
        sc_fx = sum((b[1] / n + b[2] + b[3]) / 3.0 for b in per_b) / len(per_b)
        ex = sum(b[4] for b in per_b) / len(per_b)
        rows.append([sc_pf, sc_fx, ex, per_b])
    return {"n_paths": n, "n_candidates": len(ctx["candidates"]), "weightings": [list(w) for w in ws], "rows": rows}


def l1_to_default(w) -> float:
    return sum(abs(a - b) for a, b in zip(w, DEFAULT))


def choose(weightings: list, mean_score: list[float], mean_exposure: list[float]) -> dict:
    """§7: the chosen weighting (highest mean score with mean exposure no higher
    than the default's + 1e-9) and the risk-blind one (highest over all); ties
    within 1e-9 to the least L1 distance to the default, then the
    lexicographically smallest (alpha, beta, gamma, delta, epsilon)."""
    ws = [tuple(float(v) for v in w) for w in weightings]
    if DEFAULT not in ws:
        raise ValueError("the grid has no default weighting")
    d = ws.index(DEFAULT)
    cap = mean_exposure[d] + TOL

    def best(idx):
        top = max(mean_score[i] for i in idx)
        tied = [i for i in idx if mean_score[i] >= top - TOL]
        return min(tied, key=lambda i: (l1_to_default(ws[i]), ws[i])), len(tied)

    capped = [i for i in range(len(ws)) if mean_exposure[i] <= cap]
    c, c_tied = best(capped)
    r, r_tied = best(range(len(ws)))
    return {"default": {"weights": list(ws[d]), "mean_score": mean_score[d], "mean_exposure": mean_exposure[d]},
            "chosen": {"weights": list(ws[c]), "mean_score": mean_score[c], "mean_exposure": mean_exposure[c],
                       "tied_at_top": c_tied, "eligible_under_cap": len(capped)},
            "risk_blind": {"weights": list(ws[r]), "mean_score": mean_score[r], "mean_exposure": mean_exposure[r],
                           "tied_at_top": r_tied},
            "cap_binds": ws[c] != ws[r] and mean_score[r] > mean_score[c] + TOL,
            "chosen_is_default": ws[c] == DEFAULT}


# ------------------------------------------------------------------ test-stage extras
def exhaustive_f(ctx, budget, w) -> dict:
    """The best F over every placement of at most B candidates (the exhaustive
    F check, D51 item 12), against greedy's F."""
    L, P = ctx["candidates"], ctx["paths"]
    best = -math.inf
    for k in range(0, min(budget, len(L)) + 1):
        for combo in combinations(L, k):
            best = max(best, f_metrics(set(combo), P, ctx["crit"], ctx["risk"], w).f_score)
    g = greedy(L, P, ctx["crit"], ctx["risk"], budget, w)[1].f_score
    return {"budget": budget, "weights": list(w), "optimum_f": best, "greedy_f": g,
            "greedy_optimal": g >= best - TOL, "gap": best - g}


def greedy_rank(ctx, budget, w=DEFAULT) -> dict:
    """D49 (d), T1: greedy's rank among every random placement, on simulated
    detection and earliness: how many placements score above, equal, below."""
    x = greedy_place(ctx, ctx["candidates"], ctx["paths"], budget, w)
    gv = evaluate_placement(x, ctx["population"])
    out = {}
    for key in ("detection", "earliness"):
        above = equal = below = 0
        for y in all_placements(ctx["candidates"], budget):
            v = evaluate_placement(y, ctx["population"])[key]
            if v > gv[key] + TOL:
                above += 1
            elif v < gv[key] - TOL:
                below += 1
            else:
                equal += 1
        out[key] = {"above": above, "equal": equal, "below": below}
    return out


def compare(a: float, b: float) -> str:
    return "win" if a > b + TOL else ("loss" if a < b - TOL else "tie")


def hypotheses_on_network(cells: dict) -> dict:
    """H1-H3 per network, reported with no verdict (D51 item 12), by the rules
    of 03-evaluation-methodology.md §5 at the default weights: a comparison holds
    at a budget when greedy is not below its comparator (ties hold). Primary
    forms: per-fold held-out catches, the undirected centrality, random's exact
    expectation, coverage-only with ties averaged."""
    rules = {"H1": [("hits_per_fold", "centrality_undirected"), ("hits_per_fold", "random")],
             "H2": [("detection", "centrality_undirected"), ("earliness", "centrality_undirected"),
                    ("detection", "random"), ("earliness", "random")],
             "H3": [("detection", "coverage_max"), ("earliness", "coverage_max"), ("hits_per_fold", "coverage_max")]}
    out = {}
    for h, comps in rules.items():
        holds = []
        for B in BUDGETS:
            if all(compare(cells[("greedy", B)][k], cells[(m, B)][k]) != "loss" for k, m in comps):
                holds.append(B)
        out[h] = {"holds_at": holds,
                  "outcome": "supported" if len(holds) == len(BUDGETS) else ("not supported" if not holds else "mixed")}
    return out


# ------------------------------------------------------------------ the verdict
def binom_tail_ge(n: int, k: int) -> float:
    """P(X >= k) for X ~ Binomial(n, 1/2), exactly (fractions of 2**n)."""
    return sum(math.comb(n, i) for i in range(k, n + 1)) / 2 ** n


def sign_test(n_better: int, n_worse: int) -> float:
    """Two-sided exact sign test over the untied networks (D51 item 12 (g))."""
    n = n_better + n_worse
    if n == 0:
        return 1.0
    return min(1.0, 2.0 * binom_tail_ge(n, max(n_better, n_worse)))


def needed_one_way(n: int, alpha: float = SIG) -> int | None:
    """The fewest wins one way, out of n untied, that reach p < alpha."""
    for k in range(n // 2 + 1, n + 1):
        if sign_test(k, n - k) < alpha:
            return k
    return None


def median(vals: list[float]) -> float:
    s = sorted(vals)
    m = len(s)
    return s[m // 2] if m % 2 else (s[m // 2 - 1] + s[m // 2]) / 2


def median_interval(vals: list[float], level: float = 0.95) -> dict:
    """Distribution-free interval for the median from order statistics: the
    widest-j interval [x_(j), x_(n+1-j)] whose binomial coverage is at least
    `level`. Needs no seed."""
    s, n = sorted(vals), len(vals)
    best = None
    for j in range(1, n // 2 + 1):
        cover = 1.0 - 2.0 * sum(math.comb(n, i) for i in range(0, j)) / 2 ** n
        if cover >= level:
            best = (j, cover)
    if best is None:
        return {"low": None, "high": None, "coverage": None, "ranks": None}
    j, cover = best
    return {"low": s[j - 1], "high": s[n - j], "coverage": cover, "ranks": [j, n + 1 - j]}


def verdict(d_values: list[float], exp_new: list[float], exp_default: list[float]) -> dict:
    """D51 item 12 (g): D = score(new) - score(default) per test network; a
    two-sided exact sign test at 0.05 over |D| > 1e-9; four outcomes."""
    better = sum(1 for d in d_values if d > TOL)
    worse = sum(1 for d in d_values if d < -TOL)
    equal = len(d_values) - better - worse
    p = sign_test(better, worse)
    mean_new, mean_def = sum(exp_new) / len(exp_new), sum(exp_default) / len(exp_default)
    if p < SIG and better > worse:
        outcome = "improves" if mean_new <= mean_def + TOL else "improves, with more exposure"
    elif p < SIG and worse > better:
        outcome = "worsens"
    else:
        outcome = "no difference detected"
    return {"outcome": outcome, "p": p, "better": better, "equal": equal, "worse": worse,
            "untied": better + worse, "needed_one_way": needed_one_way(better + worse),
            "mean_d": sum(d_values) / len(d_values), "median_d": median(d_values),
            "median_interval_95": median_interval(d_values),
            "small_losses": sum(1 for d in d_values if -SMALL_LOSS < d < -TOL),
            "mean_exposure_new": mean_new, "mean_exposure_default": mean_def}
