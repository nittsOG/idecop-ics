"""Independent recomputation of B3's choice and verdicts from the committed per-network files.
Written by the independent check; does not import the runner or src.tuning."""
import json, hashlib, csv, itertools, sys
from fractions import Fraction
from math import comb
R = "data/tuning/runs"
EPS = 1e-9
DEF = (1.0, 1.0, 1.0, 1.0, 0.1)
def sha(p): return hashlib.sha256(open(p, "rb").read()).hexdigest()
out = {}
plan = json.load(open("data/tuning/plan.json"))
# frozen network lines and candidates
lines = {}
for ln in open("data/tuning/networks/networks.jsonl", encoding="utf-8").read().splitlines():
    if ln.strip(): lines[json.loads(ln)["k"]] = ln
cand = {}
for r in csv.DictReader(open("data/tuning/review/candidates.csv", encoding="utf-8", newline="")):
    d = cand.setdefault(int(r["network"]), {"L": set(), "path_rule": set()})
    if r["L"] == "1": d["L"].add(int(r["asset_id"]))
    if r["path_rule"] == "1": d["path_rule"].add(int(r["asset_id"]))
ident = all(cand[k]["L"] == cand[k]["path_rule"] for k in cand)
out["candidates"] = {"networks": len(cand), "L_total": sum(len(v["L"]) for v in cand.values()),
                     "pr_total": sum(len(v["path_rule"]) for v in cand.values()), "L_equals_path_rule_all": ident,
                     "L_min": min(len(v["L"]) for v in cand.values()), "L_max": max(len(v["L"]) for v in cand.values())}
# my own grid from the spec (§6)
grid = [(a, b, g, d, e) for a in (0.0, 1.0) for b in (0, .5, 1, 2, 3) for g in (0, .5, 1, 2, 3)
        for d in (0, .5, 1, 2, 3) for e in (0, .1, .5)]
grid = [tuple(float(x) for x in w) for w in grid]
assert len(set(grid)) == 750
# ---------------- tuning
choice = json.load(open(f"{R}/tune-L/choice.json"))
tres = json.load(open(f"{R}/tune-L/results.json"))
tune_ks = list(range(1, 41))
assert choice["tuning_networks"] == tune_ks
probs = []
S_pf = [0.0] * 750; S_fx = [0.0] * 750; EX = [0.0] * 750
widx = None
for k in tune_ks:
    p = f"{R}/tune-L/networks/{k}.json"
    if sha(p) != choice["tune_files_sha256"][str(k)]: probs.append(f"tune {k} file hash")
    n = json.load(open(p))
    if n["k"] != k: probs.append(f"tune {k} k")
    if n["inputs"]["network_line_sha256"] != hashlib.sha256(lines[k].encode()).hexdigest(): probs.append(f"tune {k} line hash")
    if set(n["inputs"]["candidates"]) != cand[k]["L"]: probs.append(f"tune {k} candidates")
    ws = [tuple(float(x) for x in w) for w in n["weightings"]]
    if set(ws) != set(grid) or len(ws) != 750: probs.append(f"tune {k} grid")
    if widx is None: widx = ws
    elif ws != widx: probs.append(f"tune {k} grid order")
    npaths = n["n_paths"]
    for i, row in enumerate(n["rows"]):
        per_b = row[3]
        assert len(per_b) == 4
        spf = sum((b[0] / npaths + b[2] + b[3]) / 3 for b in per_b) / 4
        sfx = sum((b[1] / npaths + b[2] + b[3]) / 3 for b in per_b) / 4
        ex = sum(b[4] for b in per_b) / 4
        if abs(spf - row[0]) > 1e-12 or abs(sfx - row[1]) > 1e-12 or abs(ex - row[2]) > 1e-12: probs.append(f"tune {k} row {i} aggregate")
        for B, b in zip((1, 2, 3, 4), per_b):
            if b[5] > min(B, len(cand[k]["L"])): probs.append(f"tune {k} row {i} B{B} placed>{B}")
        S_pf[i] += spf; S_fx[i] += sfx; EX[i] += ex
S_pf = [s / 40 for s in S_pf]; S_fx = [s / 40 for s in S_fx]; EX = [s / 40 for s in EX]
def l1(w): return sum(abs(a - b) for a, b in zip(w, DEF))
def pick(idx, S):
    top = max(S[i] for i in idx)
    tied = sorted((i for i in idx if S[i] >= top - EPS), key=lambda i: (l1(widx[i]), widx[i]))
    return tied[0], len(tied), [widx[i] for i in tied]
d = widx.index(DEF)
eligible = [i for i in range(750) if EX[i] <= EX[d] + EPS]
c, ct, ctied = pick(eligible, S_pf)
r, rt, rtied = pick(range(750), S_pf)
cf, _, _ = pick(eligible, S_fx); rf, _, _ = pick(range(750), S_fx)
forms_equal = all(abs(a - b) < 1e-15 for a, b in zip(S_pf, S_fx))
out["choice"] = {"default": [DEF, S_pf[d], EX[d]], "chosen": [widx[c], S_pf[c], EX[c], ct], "eligible": len(eligible),
                 "risk_blind": [widx[r], S_pf[r], EX[r], rt, rtied], "cap_binds": widx[c] != widx[r] and S_pf[r] > S_pf[c] + EPS,
                 "fixed_form_choice": [widx[cf], widx[rf]], "forms_equal_all_750": forms_equal,
                 "max_abs_pf_minus_fx": max(abs(a - b) for a, b in zip(S_pf, S_fx))}
# compare with choice.json
cj = choice
match = (tuple(cj["chosen"]["weights"]) == widx[c] and tuple(cj["risk_blind"]["weights"]) == widx[r]
         and abs(cj["chosen"]["mean_score"] - S_pf[c]) < 1e-12 and abs(cj["chosen"]["mean_exposure"] - EX[c]) < 1e-12
         and abs(cj["risk_blind"]["mean_score"] - S_pf[r]) < 1e-12 and abs(cj["default"]["mean_score"] - S_pf[d]) < 1e-12
         and abs(cj["default"]["mean_exposure"] - EX[d]) < 1e-12 and cj["chosen"]["tied_at_top"] == ct
         and cj["risk_blind"]["tied_at_top"] == rt and cj["chosen"]["eligible_under_cap"] == len(eligible)
         and cj["cap_binds"] == out["choice"]["cap_binds"] and cj["chosen_is_default"] == (widx[c] == DEF))
out["choice"]["matches_choice_json"] = match
out["choice"]["results_json_means_match"] = (max(abs(a - b) for a, b in zip(tres["mean_score_per_fold"], S_pf)) < 1e-12
    and max(abs(a - b) for a, b in zip(tres["mean_exposure"], EX)) < 1e-12 and [tuple(w) for w in tres["weightings"]] == widx)
out["choice"]["results_json_beside"] = [tres["choice_if_fixed_form_beside"]["chosen"]["weights"], tres["choice_if_fixed_form_beside"]["risk_blind"]["weights"]]
out["choice"]["results_choice_sha"] = tres["choice_sha256"] == sha(f"{R}/tune-L/choice.json")
# second-best under cap, margin
ordered = sorted(eligible, key=lambda i: -S_pf[i])
out["choice"]["top3_under_cap"] = [(widx[i], round(S_pf[i], 6), round(EX[i], 6)) for i in ordered[:3]]
ordr = sorted(range(750), key=lambda i: -S_pf[i])
out["choice"]["top3_overall"] = [(widx[i], round(S_pf[i], 6), round(EX[i], 6)) for i in ordr[:3]]
# ---------------- test
res = json.load(open(f"{R}/test-L/results.json"))
ch_sha = sha(f"{R}/tune-L/choice.json")
test_ks = list(range(41, 81))
assert res["networks"] == test_ks
nets = {}
for k in test_ks:
    p = f"{R}/test-L/networks/{k}.json"
    if sha(p) != res["inputs_sha256"][str(k)]: probs.append(f"test {k} file hash")
    n = json.load(open(p)); nets[k] = n
    if n["inputs"]["network_line_sha256"] != hashlib.sha256(lines[k].encode()).hexdigest(): probs.append(f"test {k} line hash")
    if set(n["inputs"]["candidates"]) != cand[k]["L"]: probs.append(f"test {k} candidates")
    if n["inputs"]["choice_sha256"] != ch_sha: probs.append(f"test {k} choice sha")
    if [tuple(x) for x in (n["weightings"]["default"], n["weightings"]["chosen"], n["weightings"]["risk_blind"])] != [DEF, widx[c], widx[r]]:
        probs.append(f"test {k} weightings")
def cellof(n, key, B):
    m = [x for x in n["cells"] if x["key"] == key and x["budget"] == B]
    assert len(m) == 1, (key, B); return m[0]
def myscore(n, key, form="per_fold"):
    tot = 0.0
    for B in (1, 2, 3, 4):
        x = cellof(n, key, B)
        hits = x["hits_per_fold"] if form == "per_fold" else x["hits_fixed"]
        tot += (hits / x["n_paths"] + x["detection"] + x["earliness"]) / 3
    return tot / 4
def myexp(n, key): return sum(cellof(n, key, B)["exposure"] for B in (1, 2, 3, 4)) / 4
KEY = {"default": "greedy@default", "chosen": "greedy@chosen", "risk_blind": "greedy@risk_blind",
       "variant@default": "variant@default", "variant@chosen": "variant@chosen"}
for k, n in nets.items():
    for name, key in KEY.items():
        if abs(myscore(n, key) - n["scores"][name]["score"]) > 1e-12: probs.append(f"test {k} {name} score")
        if abs(myscore(n, key, "fixed") - n["scores"][name]["score_fixed"]) > 1e-12: probs.append(f"test {k} {name} score_fixed")
        if abs(myexp(n, key) - n["scores"][name]["exposure"]) > 1e-12: probs.append(f"test {k} {name} exposure")
    for x in n["cells"]:
        if abs(x["caught_per_fold"] - x["hits_per_fold"] / x["n_paths"]) > 1e-12: probs.append(f"test {k} caught")
        if x["placed"] > x["budget"] + 1e-9: probs.append(f"test {k} placed>B")
        if x["placement"] is not None and not set(x["placement"]) <= cand[k]["L"]: probs.append(f"test {k} placement outside L")
def p_two_sided(b, w):
    n = b + w
    if n == 0: return Fraction(1)
    m = max(b, w)
    return min(Fraction(1), 2 * Fraction(sum(comb(n, i) for i in range(m, n + 1)), 2 ** n))
def median(v):
    s = sorted(v); m = len(s)
    return s[m // 2] if m % 2 else (s[m // 2 - 1] + s[m // 2]) / 2
def med_ci(v):
    s = sorted(v); n = len(s); best = None
    for j in range(1, n // 2 + 1):
        cov = 1 - 2 * Fraction(sum(comb(n, i) for i in range(j)), 2 ** n)
        if cov >= Fraction(95, 100): best = (j, cov)
    j, cov = best
    return [s[j - 1], s[n - j], float(cov), [j, n + 1 - j]]
def need(n):
    for kk in range(n // 2 + 1, n + 1):
        if p_two_sided(kk, n - kk) < Fraction(5, 100): return kk
def verdict(new, old, field="score", newexp=None, oldexp=None):
    D = [nets[k]["scores"][new][field] - nets[k]["scores"][old][field] for k in test_ks]
    b = sum(x > EPS for x in D); w = sum(x < -EPS for x in D); e = 40 - b - w
    p = p_two_sided(b, w)
    en = sum(nets[k]["scores"][new]["exposure"] for k in test_ks) / 40
    eo = sum(nets[k]["scores"][old]["exposure"] for k in test_ks) / 40
    if p < Fraction(5, 100) and b > w: o = "improves" if en <= eo + EPS else "improves, with more exposure"
    elif p < Fraction(5, 100) and w > b: o = "worsens"
    else: o = "no difference detected"
    return {"outcome": o, "p": float(p), "better": b, "equal": e, "worse": w, "untied": b + w, "needed_one_way": need(b + w),
            "mean_d": sum(D) / 40, "median_d": median(D), "ci": med_ci(D),
            "small_losses": sum(1 for x in D if -0.01 < x < -EPS), "exp_new": en, "exp_old": eo,
            "worst_loss": min(D), "losses_sorted": sorted(x for x in D if x < -EPS)[:3]}
V = {"primary": verdict("chosen", "default"), "primary_fixed": verdict("chosen", "default", "score_fixed"),
     "secondary_risk_blind": verdict("risk_blind", "default"),
     "variant_default": verdict("variant@default", "default"), "variant_chosen": verdict("variant@chosen", "chosen")}
rk = {"primary": "primary", "primary_fixed": "primary_fixed_form_beside", "secondary_risk_blind": "secondary_risk_blind",
      "variant_default": "variant_default_vs_greedy_default", "variant_chosen": "variant_chosen_vs_greedy_chosen"}
for name, v in V.items():
    rr = res[rk[name]]
    ok = (rr["outcome"] == v["outcome"] and rr["better"] == v["better"] and rr["equal"] == v["equal"] and rr["worse"] == v["worse"]
          and abs(rr["p"] - v["p"]) < 1e-12 and abs(rr["mean_d"] - v["mean_d"]) < 1e-12 and abs(rr["median_d"] - v["median_d"]) < 1e-12
          and rr["small_losses"] == v["small_losses"] and rr["needed_one_way"] == v["needed_one_way"]
          and abs(rr["mean_exposure_new"] - v["exp_new"]) < 1e-12 and abs(rr["mean_exposure_default"] - v["exp_old"]) < 1e-12
          and rr["median_interval_95"]["ranks"] == v["ci"][3] and abs(rr["median_interval_95"]["low"] - v["ci"][0]) < 1e-12
          and abs(rr["median_interval_95"]["high"] - v["ci"][1]) < 1e-12)
    v["matches_results_json"] = ok
out["verdicts"] = V
# per-measure, per-budget counts (chosen vs default) and others
def cmp(a, b): return "better" if a > b + EPS else ("worse" if a < b - EPS else "equal")
pm = {}
for new, old in (("greedy@chosen", "greedy@default"), ("greedy@risk_blind", "greedy@default"),
                 ("variant@default", "greedy@default"), ("variant@chosen", "greedy@chosen")):
    for B in (1, 2, 3, 4):
        for key in ("caught_per_fold", "caught_fixed", "detection", "earliness", "exposure", "placed"):
            cnt = {"better": 0, "equal": 0, "worse": 0}
            for k in test_ks: cnt[cmp(cellof(nets[k], new, B)[key], cellof(nets[k], old, B)[key])] += 1
            pm[f"{new} vs {old} | B={B} | {key}"] = cnt
out["per_measure_matches"] = pm == res["per_measure_per_budget"]
out["pm_chosen_vs_default"] = {key: [tuple(pm[f"greedy@chosen vs greedy@default | B={B} | {key}"].values()) for B in (1, 2, 3, 4)]
                               for key in ("caught_per_fold", "detection", "earliness", "placed")}
hyp = {h: {o: sum(1 for k in test_ks if nets[k]["hypotheses"][h]["outcome"] == o) for o in ("supported", "mixed", "not supported")} for h in ("H1", "H2", "H3")}
out["hyp"] = hyp; out["hyp_matches"] = hyp == res["hypotheses_per_network"]
ex = [e for k in test_ks for e in nets[k]["exhaustive_f"]]
out["exhaustive"] = [len(ex), sum(e["greedy_optimal"] for e in ex), max(e["gap"] for e in ex),
                     all((e["gap"] <= EPS) == e["greedy_optimal"] for e in ex), all(abs(e["optimum_f"] - e["greedy_f"] - e["gap"]) < 1e-9 for e in ex)]
early = {B: sum(1 for k in test_ks if cellof(nets[k], "greedy@default", B)["stops_early"]) for B in (1, 2, 3, 4)}
out["early_default"] = early; out["early_matches"] = {str(k): v for k, v in early.items()} == {str(k): v for k, v in res["greedy_stops_early_default"].items()}
# greedy forms identical on test
out["greedy_forms_identical_test"] = all(abs(x["hits_per_fold"] - x["hits_fixed"]) < 1e-12 for k in test_ks for x in nets[k]["cells"] if x["method"] == "greedy")
out["greedy_cells"] = sum(1 for k in test_ks for x in nets[k]["cells"] if x["method"] == "greedy")
# centrality/random per-fold <= fixed
cr = [(x["hits_per_fold"], x["hits_fixed"]) for k in test_ks for x in nets[k]["cells"] if x["key"] in ("centrality_undirected", "centrality_directed", "random")]
out["cent_random_pf_gt_fx"] = sum(1 for a, b in cr if a > b + EPS); out["cent_random_pf_lt_fx"] = sum(1 for a, b in cr if a < b - EPS); out["cent_random_cells"] = len(cr)
# B=1 zero catch counts
out["B1_zero_catch"] = {nm: sum(1 for k in test_ks if cellof(nets[k], nm, 1)["hits_per_fold"] == 0) for nm in ("greedy@default", "greedy@chosen")}
# decoy means
out["decoys"] = {nm: [round(sum(nets[k]["scores"][nm]["placed"][i] for k in test_ks) / 40, 4) for i in range(4)] for nm in ("default", "chosen")}
# mean score/exposure of every method
out["method_means"] = {nm: (round(sum(nets[k]["scores"][nm]["score"] for k in test_ks) / 40, 4), round(sum(nets[k]["scores"][nm]["exposure"] for k in test_ks) / 40, 4)) for nm in nets[41]["scores"]}
# network stats
st = {key: [nets[k]["stats"][key] for k in test_ks] for key in nets[41]["stats"]}
out["stats"] = {key: (min(v), max(v), round(sum(v) / 40, 3)) for key, v in st.items()}
# exposed decoys of greedy (every path known: placement)
exposed = {k: set(json.loads(lines[k])["exposed"]) for k in test_ks}
ed = {}
for nm in ("greedy@default", "greedy@chosen", "greedy@risk_blind"):
    tot = on = 0
    for k in test_ks:
        for B in (1, 2, 3, 4):
            pl = cellof(nets[k], nm, B)["placement"]; tot += len(pl); on += len(set(pl) & exposed[k])
    ed[nm] = (on, tot)
out["exposed_decoys"] = ed
# ---------------- testbed
tb = json.load(open(f"{R}/testbed/results.json"))
tbr = {"label": tb.get("label"), "choice_sha_ok": tb["inputs"]["choice_sha256"] == ch_sha,
       "weightings_ok": [tuple(tb["weightings"][x]) for x in ("default", "chosen", "risk_blind")] == [DEF, widx[c], widx[r]]}
tbs = {}
for name, key in list(KEY.items()) + [(m, m) for m in ("centrality_undirected", "centrality_directed", "random", "coverage_max")]:
    s = myscore(tb, key); e = myexp(tb, key)
    tbs[name] = (round(s, 4), round(e, 4))
    if abs(s - tb["scores"][name]["score"]) > 1e-12 or abs(e - tb["scores"][name]["exposure"]) > 1e-12: probs.append(f"testbed {name}")
tbr["scores"] = tbs
tbr["chosen_equals_default_all_budgets"] = all(cellof(tb, "greedy@chosen", B)["placement"] == cellof(tb, "greedy@default", B)["placement"]
    and abs(myscore({"cells": [cellof(tb, "greedy@chosen", B)]}, "greedy@chosen") if False else 0) == 0 for B in (1, 2, 3, 4))
tbr["chosen_cells_equal_default"] = all(all(cellof(tb, "greedy@chosen", B)[f] == cellof(tb, "greedy@default", B)[f]
    for f in ("hits_per_fold", "hits_fixed", "detection", "earliness", "exposure", "placed", "placement")) for B in (1, 2, 3, 4))
tbr["placements"] = {nm: [cellof(tb, nm, B)["placement"] for B in (1, 2, 3, 4)] for nm in ("greedy@default", "greedy@chosen", "greedy@risk_blind")}
tbr["exhaustive"] = [len(tb["exhaustive_f"]), sum(e["greedy_optimal"] for e in tb["exhaustive_f"])]
tbr["hyp"] = {h: (tb["hypotheses"][h]["outcome"], tb["hypotheses"][h]["holds_at"]) for h in ("H1", "H2", "H3")}
tbr["candidates"] = tb["inputs"]["candidates"]
out["testbed"] = tbr
out["problems"] = probs
json.dump(out, open(sys.argv[1], "w"), indent=1, default=str)
print("problems:", probs[:20], len(probs))
print("choice:", out["choice"]["chosen"], "risk-blind:", out["choice"]["risk_blind"][:4], "match:", match, "cap_binds:", out["choice"]["cap_binds"], "eligible:", len(eligible))
for nm, v in V.items(): print(nm, v["outcome"], v["better"], v["equal"], v["worse"], round(v["p"], 6), "match:", v["matches_results_json"])
