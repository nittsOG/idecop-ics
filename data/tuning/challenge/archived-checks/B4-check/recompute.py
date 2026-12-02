"""B4 independent check (tasks/B4.md section 7, items 5, 7, 9): recompute Stage 2's verdict and
D54's numbers from the saved per-network files and the frozen inputs, with code written for this
check. It imports nothing from src/tuning or the runner. Run from the repository root:
    python recompute.py OUT.json
"""
import csv, json, math, sys, statistics
from fractions import Fraction
from collections import Counter

EPS = 1e-9
NETS = range(41, 81)
BUDGETS = (1, 2, 3, 4)


def load(run):
    return {k: json.load(open(f"data/tuning/runs/{run}/networks/{k}.json")) for k in NETS}


S2, B3 = load("stage2"), load("test-L")
NETW = {}
for line in open("data/tuning/networks/networks.jsonl"):
    n = json.loads(line)
    NETW[n["k"]] = n
STAGE2 = {}
for line in open("data/tuning/paths/stage2.jsonl"):
    s = json.loads(line)
    STAGE2[s["k"]] = s
CAND = {}
for r in csv.DictReader(open("data/tuning/review/candidates.csv")):
    CAND.setdefault(int(r["network"]), {"L": set(), "P": set()})
    if r["L"] == "1":
        CAND[int(r["network"])]["L"].add(int(r["asset_id"]))
    if r["path_rule"] == "1":
        CAND[int(r["network"])]["P"].add(int(r["asset_id"]))


def cell(f, key, b):
    (c,) = [c for c in f["cells"] if c["key"] == key and c["budget"] == b]
    return c


def score(f, w, form="per_fold"):
    key = f"greedy@{w}"
    parts = []
    for b in BUDGETS:
        c = cell(f, key, b)
        parts.append((c[f"caught_{form}"] + c["detection"] + c["earliness"]) / 3)
    return sum(parts) / len(parts)


def exposure(f, w):
    return sum(cell(f, f"greedy@{w}", b)["exposure"] for b in BUDGETS) / 4


def sign_p(better, worse):
    n = better + worse
    m = min(better, worse)
    tail = sum(Fraction(math.comb(n, i), 2 ** n) for i in range(m + 1))
    return min(Fraction(1), 2 * tail)


def needed_one_way(n):
    for m in range(n // 2, n + 1):
        if sign_p(m, n - m) < Fraction(5, 100):
            return m
    return None


def median_interval(ds):
    n = len(ds)
    s = sorted(ds)
    best = None
    for k in range(1, n // 2 + 1):
        cov = sum(Fraction(math.comb(n, i), 2 ** n) for i in range(k, n - k + 1))
        if cov >= Fraction(95, 100):
            best = (k, n - k + 1, cov)
    lo, hi, cov = best
    return {"low": s[lo - 1], "high": s[hi - 1], "ranks": [lo, hi], "coverage": float(cov)}


def verdict(files, form="per_fold"):
    D, ex_new, ex_def = {}, [], []
    for k, f in files.items():
        D[k] = score(f, "chosen", form) - score(f, "default", form)
        ex_new.append(exposure(f, "chosen"))
        ex_def.append(exposure(f, "default"))
    better = sum(d > EPS for d in D.values())
    worse = sum(d < -EPS for d in D.values())
    equal = len(D) - better - worse
    p = sign_p(better, worse)
    mexn, mexd = sum(ex_new) / len(ex_new), sum(ex_def) / len(ex_def)
    if p < Fraction(5, 100) and better > worse:
        outcome = "improves" if mexn <= mexd + EPS else "improves, with more exposure"
    elif p < Fraction(5, 100) and worse > better:
        outcome = "worsens"
    else:
        outcome = "no difference detected"
    ds = list(D.values())
    return {
        "outcome": outcome, "p": float(p), "better": better, "equal": equal, "worse": worse,
        "untied": better + worse, "needed_one_way": needed_one_way(better + worse),
        "mean_d": sum(ds) / len(ds), "median_d": statistics.median(ds),
        "median_interval_95": median_interval(ds),
        "small_losses": sum(-0.01 < d < -EPS for d in ds),
        "mean_exposure_new": mexn, "mean_exposure_default": mexd,
        "more_exposed": sum(exposure(f, "chosen") > exposure(f, "default") + EPS for f in files.values()),
        "less_exposed": sum(exposure(f, "chosen") < exposure(f, "default") - EPS for f in files.values()),
    }, D


def hel(a, b):
    return "higher" if a > b + EPS else "lower" if a < b - EPS else "equal"


def pearson(x, y):
    mx, my = sum(x) / len(x), sum(y) / len(y)
    sxy = sum((a - mx) * (b - my) for a, b in zip(x, y))
    sx = math.sqrt(sum((a - mx) ** 2 for a in x))
    sy = math.sqrt(sum((b - my) ** 2 for b in y))
    return sxy / (sx * sy)


def ranks(x):
    order = sorted(range(len(x)), key=lambda i: x[i])
    r = [0.0] * len(x)
    i = 0
    while i < len(x):
        j = i
        while j + 1 < len(x) and x[order[j + 1]] == x[order[i]]:
            j += 1
        for t in range(i, j + 1):
            r[order[t]] = (i + j) / 2 + 1
        i = j + 1
    return r


def sgn(d):
    return 1 if d > EPS else -1 if d < -EPS else 0


out = {}
# ---- item 5: the verdict, both forms; scores rebuilt from cells equal the saved scores
v, D2 = verdict(S2)
vf, _ = verdict(S2, "fixed")
saved = json.load(open("data/tuning/runs/stage2/results.json"))["primary"]
maxdiff = 0.0
for k, f in S2.items():
    for w in ("default", "chosen"):
        maxdiff = max(maxdiff, abs(score(f, w) - f["scores"][w]["score"]),
                      abs(score(f, w, "fixed") - f["scores"][w]["score_fixed"]),
                      abs(exposure(f, w) - f["scores"][w]["exposure"]))
out["verdict"] = v
out["verdict_fixed"] = {k: vf[k] for k in ("outcome", "better", "equal", "worse", "p")}
out["scores_rebuilt_max_abs_diff"] = maxdiff
cmp = {}
for k, sv in saved.items():
    mine = v[k]
    if isinstance(sv, dict):
        cmp[k] = all(abs(mine[j] - sv[j]) < 1e-12 if isinstance(sv[j], float) else mine[j] == sv[j] for j in sv)
    elif isinstance(sv, float):
        cmp[k] = abs(mine - sv) < 1e-12
    else:
        cmp[k] = mine == sv
out["verdict_equals_results_json"] = cmp
fixed_catch_equal = all(cell(f, f"greedy@{w}", b)["caught_fixed"] == cell(f, f"greedy@{w}", b)["caught_per_fold"]
                        for f in S2.values() for w in ("default", "chosen") for b in BUDGETS)
out["fixed_equals_per_fold_every_cell"] = fixed_catch_equal

# ---- A3: per measure and budget
a3 = {}
for meas in ("caught_per_fold", "caught_fixed", "detection", "earliness", "exposure", "placed"):
    a3[meas] = {}
    for b in BUDGETS:
        c = Counter(hel(cell(f, "greedy@chosen", b)[meas], cell(f, "greedy@default", b)[meas]) for f in S2.values())
        a3[meas][b] = [c["higher"], c["equal"], c["lower"]]
out["A3"] = a3
placed_diff = {b: Counter(int(cell(f, "greedy@chosen", b)["placed"] - cell(f, "greedy@default", b)["placed"]) for f in S2.values()) for b in BUDGETS}
out["A3_placed_diffs"] = {b: dict(c) for b, c in placed_diff.items()}

# ---- A4: early stops, identical placements
def a4(files):
    r = {"stops_early": {}, "identical_placement": {}}
    for w in ("default", "chosen"):
        r["stops_early"][w] = [sum(cell(f, f"greedy@{w}", b)["stops_early"] for f in files.values()) for b in BUDGETS]
    r["identical_placement"] = [sum(sorted(cell(f, "greedy@chosen", b)["placement"]) == sorted(cell(f, "greedy@default", b)["placement"]) for f in files.values()) for b in BUDGETS]
    r["identical_every_budget"] = sorted(k for k, f in files.items() if all(sorted(cell(f, "greedy@chosen", b)["placement"]) == sorted(cell(f, "greedy@default", b)["placement"]) for b in BUDGETS))
    return r
out["A4"] = a4(S2)
out["A4_B3"] = {k: v for k, v in a4(B3).items() if k != "identical_every_budget"}

# ---- A5: the three parts, averaged over budgets
a5 = {}
for meas in ("caught_per_fold", "earliness", "detection"):
    ch = {k: sum(cell(f, "greedy@chosen", b)[meas] for b in BUDGETS) / 4 for k, f in S2.items()}
    de = {k: sum(cell(f, "greedy@default", b)[meas] for b in BUDGETS) / 4 for k, f in S2.items()}
    c = Counter(hel(ch[k], de[k]) for k in S2)
    a5[meas] = {"chosen": sum(ch.values()) / 40, "default": sum(de.values()) / 40, "higher": c["higher"], "lower": c["lower"]}
out["A5"] = a5

# ---- A6: against B3
_, D3 = verdict(B3)
tab = Counter((sgn(D3[k]), sgn(D2[k])) for k in NETS)
out["A6_table_B3sign_S2sign"] = {f"{a},{b}": n for (a, b), n in sorted(tab.items())}
out["A6_same_sign"] = sum(n for (a, b), n in tab.items() if a == b)
x, y = [D3[k] for k in NETS], [D2[k] for k in NETS]
out["A6_pearson_D"] = pearson(x, y)
out["A6_spearman_D"] = pearson(ranks(x), ranks(y))
out["A6_mean_D"] = {"B3": sum(x) / 40, "S2": sum(y) / 40}
d3 = [score(B3[k], "default") for k in NETS]
d2 = [score(S2[k], "default") for k in NETS]
out["A6_default_mean_score"] = {"B3": sum(d3) / 40, "S2": sum(d2) / 40,
                                "S2_higher": sum(b > a + EPS for a, b in zip(d3, d2)),
                                "S2_lower": sum(b < a - EPS for a, b in zip(d3, d2)),
                                "pearson": pearson(d3, d2)}
out["A6_same_default_placement"] = [sum(sorted(cell(S2[k], "greedy@default", b)["placement"]) == sorted(cell(B3[k], "greedy@default", b)["placement"]) for k in NETS) for b in BUDGETS]
cnt3 = Counter(sgn(d) for d in x); cnt2 = Counter(sgn(d) for d in y)
out["A6_chance_same_sign"] = sum(cnt3[s] * cnt2[s] for s in (1, 0, -1)) / 40

# ---- A1: the paths and candidates
ENTRY = {"Firewall", "Jump host", "Engineering workstation"}
def mtype(k, a):
    (m,) = [m for m in NETW[k]["machines"] if m["asset_id"] == a]
    return m["type"]
a1 = {"paths_S2": 0, "paths_written": 0, "len_S2": [], "len_written": [], "two_step_S2": 0,
      "cand_S2": [], "cand_L": [], "L_in_S2": 0, "only_S2": 0, "only_L": 0, "jaccard": [],
      "S2_equal_written": 0, "first_S2": Counter(), "first_written": Counter(), "target_S2": Counter(),
      "target_written": Counter(), "against_paths": 0, "against_hops": 0, "backup_paths": 0, "shortfall": 0,
      "P_equals_L": 0}
for k in NETS:
    n, s = NETW[k], STAGE2[k]
    directed = {(e[0], e[1]) for e in n["edges"]}
    wseq = [tuple(st["asset_id"] for st in p["steps"]) for p in n["paths"]]
    sseq = [tuple(p["asset_sequence"]) for p in s["paths"]]
    a1["paths_S2"] += len(sseq); a1["paths_written"] += len(wseq)
    a1["len_S2"] += [len(q) for q in sseq]; a1["len_written"] += [len(q) for q in wseq]
    a1["two_step_S2"] += sum(len(q) == 2 for q in sseq)
    a1["shortfall"] += s["shortfall"]
    cs = set(a for q in sseq for a in q)
    L = CAND[k]["L"]
    a1["P_equals_L"] += CAND[k]["P"] == L
    a1["cand_S2"].append(len(cs)); a1["cand_L"].append(len(L))
    a1["L_in_S2"] += L <= cs
    a1["only_S2"] += len(cs - L); a1["only_L"] += len(L - cs)
    a1["jaccard"].append(len(cs & L) / len(cs | L))
    a1["S2_equal_written"] += sum(q in set(wseq) for q in sseq)
    for q in sseq:
        a1["first_S2"][mtype(k, q[0])] += 1; a1["target_S2"][mtype(k, q[-1])] += 1
        hops = [(q[i], q[i + 1]) for i in range(len(q) - 1)]
        ag = [h for h in hops if h not in directed]
        assert all((h[1], h[0]) in directed for h in ag), "a hop on no edge"
        a1["against_hops"] += len(ag); a1["against_paths"] += bool(ag)
        a1["backup_paths"] += any(mtype(k, a) == "Backup switch" for a in q)
    for q in wseq:
        a1["first_written"][mtype(k, q[0])] += 1; a1["target_written"][mtype(k, q[-1])] += 1
for key in ("len_S2", "len_written", "cand_S2", "cand_L", "jaccard"):
    a1[key] = sum(a1[key]) / len(a1[key])
for key in list(a1):
    if isinstance(a1[key], Counter):
        a1[key] = dict(a1[key])
out["A1"] = a1

# ---- A7: where decoys sit, with every path known (summed over budgets)
def a7(files, pathsrc):
    r = {}
    for w in ("default", "chosen"):
        tot = ent = tgt = exp = 0
        for k, f in files.items():
            n = NETW[k]
            targets = ({p["asset_sequence"][-1] for p in STAGE2[k]["paths"]} if pathsrc == "S2"
                       else {p["steps"][-1]["asset_id"] for p in n["paths"]})
            exposed = set(n["exposed"])
            for b in BUDGETS:
                for a in cell(f, f"greedy@{w}", b)["placement"]:
                    tot += 1
                    t = mtype(k, a)
                    ent += t in ENTRY
                    tgt += (a in targets) and t not in ENTRY
                    exp += a in exposed
        r[w] = {"placed": tot, "entry": ent, "target_not_entry": tgt, "exposed": exp}
    return r
out["A7_S2"] = a7(S2, "S2")
out["A7_B3"] = a7(B3, "B3")

# ---- post hoc (D54 item 6), recounted
def split(files, D):
    ident = [k for k, f in files.items() if all(sorted(cell(f, "greedy@chosen", b)["placement"]) == sorted(cell(f, "greedy@default", b)["placement"]) for b in BUDGETS)]
    other = [k for k in files if k not in ident]
    cnt = lambda ks: dict(Counter({1: "better", 0: "equal", -1: "worse"}[sgn(D[k])] for k in ks))
    # where placements are identical, detection and earliness must be equal: D comes from the folds only
    folds_only = all(cell(files[k], "greedy@chosen", b)["detection"] == cell(files[k], "greedy@default", b)["detection"]
                     and cell(files[k], "greedy@chosen", b)["earliness"] == cell(files[k], "greedy@default", b)["earliness"]
                     for k in ident for b in BUDGETS)
    return {"identical": len(ident), "identical_counts": cnt(ident), "changed": len(other), "changed_counts": cnt(other), "identical_D_from_folds_only": folds_only}
out["posthoc_S2"] = split(S2, D2)
out["posthoc_B3"] = split(B3, D3)
f63 = S2[63]
out["net63"] = {"D": D2[63], "B1_default": {kk: cell(f63, "greedy@default", 1)[kk] for kk in ("placement", "hits_per_fold", "n_paths")},
                "B1_chosen": {kk: cell(f63, "greedy@chosen", 1)[kk] for kk in ("placement", "hits_per_fold", "n_paths")},
                "historian_target_count": Counter(p["asset_sequence"][-1] for p in STAGE2[63]["paths"]).most_common(2),
                "min_D": min(D2, key=D2.get)}

json.dump(out, open(sys.argv[1], "w"), indent=1, default=str)
print(json.dumps({"verdict": {k: v[k] for k in ("outcome", "better", "equal", "worse", "p", "needed_one_way")},
                  "equals_results_json": cmp, "max_abs_diff": maxdiff}, default=str))
