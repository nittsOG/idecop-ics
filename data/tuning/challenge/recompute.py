"""Challenge thread X: independent recomputation of the tuning study's numbers.

Reads only saved files (runs/, networks.jsonl, review/, candidates.csv).
Imports nothing from src/ or scripts/. Writes a JSON summary to argv[1].
Every score is rebuilt from the per-budget cells/rows, not read from the saved
'score' fields.
"""
import json, sys, math, csv, statistics, itertools, random
from fractions import Fraction
from pathlib import Path

R = Path('data/tuning')
TOL = 1e-9
DEF = (1.0, 1.0, 1.0, 1.0, 0.1)
OUT = {}


def binom_cdf_le(n, k):
    return Fraction(sum(math.comb(n, i) for i in range(0, k + 1)), 2 ** n)


def sign_p(b, w):
    n = b + w
    if n == 0:
        return 1.0
    k = max(b, w)
    tail = Fraction(sum(math.comb(n, i) for i in range(k, n + 1)), 2 ** n)
    return float(min(Fraction(1), 2 * tail))


def needed(n, a=0.05):
    for k in range(n // 2, n + 1):
        if sign_p(k, n - k) < a:
            return k
    return None


def med_ci(vals, level=0.95):
    v = sorted(vals); n = len(v)
    best = None
    for k in range(1, n // 2 + 1):
        cov = 1 - 2 * float(binom_cdf_le(n, k - 1))
        if cov >= level:
            best = (k, n + 1 - k, cov)
    k, j, cov = best
    return {'low': v[k - 1], 'high': v[j - 1], 'ranks': [k, j], 'coverage': cov}


def verdict(d, en, ed):
    b = sum(1 for x in d if x > TOL); w = sum(1 for x in d if x < -TOL); e = len(d) - b - w
    p = sign_p(b, w)
    mn, md = sum(en) / len(en), sum(ed) / len(ed)
    if p < 0.05 and b > w:
        out = 'improves' if mn <= md + TOL else 'improves, with more exposure'
    elif p < 0.05 and w > b:
        out = 'worsens'
    else:
        out = 'no difference detected'
    return {'outcome': out, 'better': b, 'equal': e, 'worse': w, 'p': p, 'untied': b + w,
            'needed': needed(b + w), 'mean_d': sum(d) / len(d), 'median_d': statistics.median(d),
            'ci': med_ci(d), 'small_losses': sum(1 for x in d if -0.01 < x < -TOL),
            'exp_new': mn, 'exp_def': md}


def cell_score(c, form='per_fold'):
    caught = c['hits_per_fold'] / c['n_paths'] if form == 'per_fold' else c['hits_fixed'] / c['n_paths']
    return (caught + c['detection'] + c['earliness']) / 3


def net_scores(cells):
    by = {}
    for c in cells:
        by.setdefault(c['key'], []).append(c)
    out = {}
    for k, cs in by.items():
        cs = sorted(cs, key=lambda c: c['budget'])
        assert [c['budget'] for c in cs] == [1, 2, 3, 4]
        out[k] = {'score': sum(cell_score(c) for c in cs) / 4,
                  'score_fixed': sum(cell_score(c, 'fixed') for c in cs) / 4,
                  'exposure': sum(c['exposure'] for c in cs) / 4, 'cells': cs}
    return out


# ---------------------------------------------------------------- tuning
grid = [(a, b, g, d, e) for a in (0.0, 1.0) for b in (0, .5, 1, 2, 3) for g in (0, .5, 1, 2, 3)
        for d in (0, .5, 1, 2, 3) for e in (0, .1, .5)]
assert len(grid) == 750
tune = [json.load(open(R / f'runs/tune-L/networks/{k}.json')) for k in range(1, 41)]
W = [tuple(w) for w in tune[0]['weightings']]
assert sorted(W) == sorted(tuple(map(float, g)) for g in grid)
S = [0.0] * 750; SF = [0.0] * 750; X = [0.0] * 750
per_net_score = [[None] * 40 for _ in range(750)]
max_dev = 0.0
for j, net in enumerate(tune):
    n = net['n_paths']
    assert [tuple(w) for w in net['weightings']] == W
    for i, row in enumerate(net['rows']):
        pb = row[3]
        sc = sum((b[0] / n + b[2] + b[3]) / 3 for b in pb) / 4
        sf = sum((b[1] / n + b[2] + b[3]) / 3 for b in pb) / 4
        ex = sum(b[4] for b in pb) / 4
        max_dev = max(max_dev, abs(sc - row[0]), abs(ex - row[2]), abs(sf - row[1]))
        S[i] += sc / 40; SF[i] += sf / 40; X[i] += ex / 40
        per_net_score[i][j] = sc
idef = W.index(DEF)
l1 = lambda w: sum(abs(a - b) for a, b in zip(w, DEF))


def best(idx):
    top = max(S[i] for i in idx)
    tied = [i for i in idx if S[i] >= top - TOL]
    tied.sort(key=lambda i: (l1(W[i]), W[i]))
    return tied[0], len(tied)


elig = [i for i in range(750) if X[i] <= X[idef] + TOL]
ic, nt_c = best(elig)
ir, nt_r = best(range(750))
ch = json.load(open(R / 'runs/tune-L/choice.json'))
OUT['tune'] = {
    'max_rebuild_dev': max_dev,
    'default': [S[idef], X[idef]], 'chosen': [W[ic], S[ic], X[ic], nt_c, len(elig)],
    'risk_blind': [W[ir], S[ir], X[ir], nt_r],
    'equals_choice_json': (list(W[ic]) == ch['chosen']['weights'] and list(W[ir]) == ch['risk_blind']['weights']
                           and abs(S[ic] - ch['chosen']['mean_score']) < 1e-12
                           and abs(X[ic] - ch['chosen']['mean_exposure']) < 1e-12
                           and len(elig) == ch['chosen']['eligible_under_cap']),
    'fixed_equals_perfold_all750': all(abs(S[i] - SF[i]) < 1e-12 for i in range(750)),
    # selection: how much in-sample gain is expected just from picking the best of many
    'n_weightings_above_default_in_sample': sum(1 for i in range(750) if S[i] > S[idef] + TOL),
    'n_eligible_above_default_in_sample': sum(1 for i in elig if S[i] > S[idef] + TOL),
    'distinct_mean_scores_eligible': len({round(S[i], 12) for i in elig}),
    'in_sample_gain_chosen': S[ic] - S[idef],
    'chosen_in_sample_sign': [sum(1 for j in range(40) if per_net_score[ic][j] - per_net_score[idef][j] > TOL),
                              sum(1 for j in range(40) if abs(per_net_score[ic][j] - per_net_score[idef][j]) <= TOL),
                              sum(1 for j in range(40) if per_net_score[ic][j] - per_net_score[idef][j] < -TOL)],
}
# the runner-up eligible weightings, and their exposure margins
rank = sorted(elig, key=lambda i: -S[i])[:5]
OUT['tune']['top5_eligible'] = [[W[i], round(S[i], 5), round(X[i], 5)] for i in rank]
OUT['tune']['cap_margin_chosen'] = X[idef] - X[ic]

# ---------------------------------------------------------------- test (B3)
test = {k: json.load(open(R / f'runs/test-L/networks/{k}.json')) for k in range(41, 81)}
NS = {k: net_scores(v['cells']) for k, v in test.items()}
dev = 0.0
keymap = {'default': 'greedy@default', 'chosen': 'greedy@chosen', 'risk_blind': 'greedy@risk_blind'}
for k, v in test.items():
    for name, sv in v['scores'].items():
        key = keymap.get(name, name)
        dev = max(dev, abs(sv['score'] - NS[k][key]['score']), abs(sv['exposure'] - NS[k][key]['exposure']),
                  abs(sv['score_fixed'] - NS[k][key]['score_fixed']))
OUT['b3_rebuild_dev'] = dev
ks = list(range(41, 81))


def vd(ns, a, b, form='score'):
    d = [ns[k][a][form] - ns[k][b][form] for k in ks]
    return verdict(d, [ns[k][a]['exposure'] for k in ks], [ns[k][b]['exposure'] for k in ks]), d


OUT['b3_primary'], D3 = vd(NS, 'greedy@chosen', 'greedy@default')
OUT['b3_primary_fixed'], _ = vd(NS, 'greedy@chosen', 'greedy@default', 'score_fixed')
OUT['b3_secondary'], Drb = vd(NS, 'greedy@risk_blind', 'greedy@default')
res = json.load(open(R / 'runs/test-L/results.json'))
p = res['primary']
OUT['b3_equals_results'] = (p['better'], p['equal'], p['worse'], round(p['p'], 10), round(p['mean_d'], 12), round(p['median_d'], 12)) == \
    (OUT['b3_primary']['better'], OUT['b3_primary']['equal'], OUT['b3_primary']['worse'], round(OUT['b3_primary']['p'], 10),
     round(OUT['b3_primary']['mean_d'], 12), round(OUT['b3_primary']['median_d'], 12))
# exposure per network: how many networks the chosen is more exposed on (B3)
OUT['b3_exposure_more_less'] = [sum(1 for k in ks if NS[k]['greedy@chosen']['exposure'] > NS[k]['greedy@default']['exposure'] + TOL),
                               sum(1 for k in ks if NS[k]['greedy@chosen']['exposure'] < NS[k]['greedy@default']['exposure'] - TOL)]

# ---------------------------------------------------------------- Stage 2 (B4)
st = {k: json.load(open(R / f'runs/stage2/networks/{k}.json')) for k in ks}
NS2 = {k: net_scores(v['cells']) for k, v in st.items()}
OUT['s2_primary'], D2 = vd(NS2, 'greedy@chosen', 'greedy@default')
OUT['s2_primary_fixed'], _ = vd(NS2, 'greedy@chosen', 'greedy@default', 'score_fixed')
r2 = json.load(open(R / 'runs/stage2/results.json'))['primary']
OUT['s2_equals_results'] = (r2['better'], r2['equal'], r2['worse'], round(r2['p'], 10)) == \
    (OUT['s2_primary']['better'], OUT['s2_primary']['equal'], OUT['s2_primary']['worse'], round(OUT['s2_primary']['p'], 10))

# ---------------------------------------------------------------- power of the sign test


def power(n, q, a=0.05):
    k = needed(n, a)
    lo = n - k
    return sum(math.comb(n, i) * q ** i * (1 - q) ** (n - i) for i in range(n + 1) if i >= k or i <= lo)


OUT['power'] = {n: {q: round(power(n, q), 3) for q in (0.6, 0.65, 0.7, 0.75, 0.8)} for n in (31, 25, 40)}

# ---------------------------------------------------------------- sensitivity: other tests (POST HOC)


def wilcoxon(d):
    """Two-sided Wilcoxon signed-rank, zeros dropped (|d| <= TOL), average ranks for
    ties within TOL; exact null by enumeration over sign assignments (DP on doubled ranks)."""
    x = [v for v in d if abs(v) > TOL]
    n = len(x)
    a = sorted(range(n), key=lambda i: abs(x[i]))
    ranks = [0.0] * n
    i = 0
    while i < n:
        j = i
        while j + 1 < n and abs(abs(x[a[j + 1]]) - abs(x[a[i]])) <= TOL:
            j += 1
        r = (i + j + 2) / 2
        for t in range(i, j + 1):
            ranks[a[t]] = r
        i = j + 1
    wplus = sum(r for r, v in zip(ranks, x) if v > 0)
    r2 = [int(round(2 * r)) for r in ranks]
    tot = sum(r2)
    dist = {0: 1}
    for r in r2:
        nd = {}
        for s, c in dist.items():
            nd[s] = nd.get(s, 0) + c
            nd[s + r] = nd.get(s + r, 0) + c
        dist = nd
    w2 = int(round(2 * wplus))
    mean2 = tot / 2
    dev = abs(w2 - mean2)
    pv = sum(c for s, c in dist.items() if abs(s - mean2) >= dev - 1e-9) / 2 ** n
    return {'n': n, 'W_plus': wplus, 'W_max': tot / 2, 'p_exact': pv}


def signflip(d, reps=200000, seed=20261202):
    """Paired sign-flip permutation test on the mean of D (two-sided), Monte Carlo with a fixed seed."""
    rng = random.Random(seed)
    obs = abs(sum(d))
    c = 0
    for _ in range(reps):
        s = sum(v if rng.random() < 0.5 else -v for v in d)
        if abs(s) >= obs - 1e-15:
            c += 1
    return {'p_mc': (c + 1) / (reps + 1), 'reps': reps, 'seed': seed}


def tstat(d):
    n = len(d); m = sum(d) / n; s = statistics.stdev(d)
    return {'mean': m, 'sd': s, 't': m / (s / math.sqrt(n)), 'df': n - 1,
            'ci95_mean': [m - 2.0227 * s / math.sqrt(n), m + 2.0227 * s / math.sqrt(n)]}


OUT['sensitivity_post_hoc'] = {
    'b3': {'wilcoxon': wilcoxon(D3), 'signflip_mean': signflip(D3), 't': tstat(D3)},
    's2': {'wilcoxon': wilcoxon(D2), 'signflip_mean': signflip(D2), 't': tstat(D2)},
}
# win/loss sizes
for name, d in (('b3', D3), ('s2', D2)):
    wins = [v for v in d if v > TOL]; losses = [v for v in d if v < -TOL]
    OUT['sensitivity_post_hoc'][name]['wins_mean'] = sum(wins) / len(wins)
    OUT['sensitivity_post_hoc'][name]['losses_mean'] = sum(losses) / len(losses)
    OUT['sensitivity_post_hoc'][name]['wins_median'] = statistics.median(wins)
    OUT['sensitivity_post_hoc'][name]['losses_median'] = statistics.median(losses)
    OUT['sensitivity_post_hoc'][name]['min_d'] = min(d); OUT['sensitivity_post_hoc'][name]['max_d'] = max(d)

# ---------------------------------------------------------------- post-hoc counts (recount)


def cmp_counts(ns, a, b):
    g = [ns[k][a]['score'] - ns[k][b]['score'] for k in ks]
    return [sum(1 for x in g if x > TOL), sum(1 for x in g if abs(x) <= TOL), sum(1 for x in g if x < -TOL),
            round(statistics.median(g), 4), round(sum(g) / len(g), 4)]


OUT['posthoc'] = {
    'cu_vs_gdef': cmp_counts(NS, 'centrality_undirected', 'greedy@default'),
    'cu_vs_gch': cmp_counts(NS, 'centrality_undirected', 'greedy@chosen'),
    'cu_vs_grb': cmp_counts(NS, 'centrality_undirected', 'greedy@risk_blind'),
    'cu_vs_var': cmp_counts(NS, 'centrality_undirected', 'variant@default'),
    'cd_vs_gdef': cmp_counts(NS, 'centrality_directed', 'greedy@default'),
    'gdef_vs_cov': cmp_counts(NS, 'greedy@default', 'coverage_max'),
    'gdef_vs_rand': cmp_counts(NS, 'greedy@default', 'random'),
    'gch_vs_rand': cmp_counts(NS, 'greedy@chosen', 'random'),
    'cu_vs_rand': cmp_counts(NS, 'centrality_undirected', 'random'),
}
byb = {}
for B in (1, 2, 3, 4):
    cu = [NS[k]['centrality_undirected']['cells'][B - 1] for k in ks]
    gd = [NS[k]['greedy@default']['cells'][B - 1] for k in ks]
    sc = [cell_score(a) - cell_score(b) for a, b in zip(cu, gd)]
    byb[B] = {'score_cu': round(sum(map(cell_score, cu)) / 40, 3), 'score_g': round(sum(map(cell_score, gd)) / 40, 3),
              'hel': [sum(1 for x in sc if x > TOL), sum(1 for x in sc if abs(x) <= TOL), sum(1 for x in sc if x < -TOL)],
              'exp_cu': round(sum(c['exposure'] for c in cu) / 40, 3), 'exp_g': round(sum(c['exposure'] for c in gd) / 40, 3),
              'caught_cu': round(sum(c['caught_per_fold'] for c in cu) / 40, 3), 'caught_g': round(sum(c['caught_per_fold'] for c in gd) / 40, 3),
              'det_cu': round(sum(c['detection'] for c in cu) / 40, 3), 'det_g': round(sum(c['detection'] for c in gd) / 40, 3),
              'ear_cu': round(sum(c['earliness'] for c in cu) / 40, 3), 'ear_g': round(sum(c['earliness'] for c in gd) / 40, 3),
              'placed_cu': sum(c['placed'] for c in cu) / 40, 'placed_g': sum(c['placed'] for c in gd) / 40,
              'same_decoys': sum(1 for a, b in zip(cu, gd) if a['placement'] == b['placement']),
              'exp_cu_higher': sum(1 for a, b in zip(cu, gd) if a['exposure'] > b['exposure'] + TOL)}
OUT['posthoc']['cu_vs_gdef_by_budget'] = byb

# placement split and sign agreement


def same_full(ns, k):
    return all(ns[k]['greedy@chosen']['cells'][b]['placement'] == ns[k]['greedy@default']['cells'][b]['placement'] for b in range(4))


def split(ns, d):
    out = {'same': [0, 0, 0], 'changed': [0, 0, 0]}
    for k, x in zip(ks, d):
        g = 'same' if same_full(ns, k) else 'changed'
        out[g][0 if x > TOL else (2 if x < -TOL else 1)] += 1
    return out


OUT['posthoc']['split_b3'] = split(NS, D3)
OUT['posthoc']['split_s2'] = split(NS2, D2)
sg = lambda x: 1 if x > TOL else (-1 if x < -TOL else 0)
OUT['posthoc']['sign_agree'] = sum(1 for a, b in zip(D3, D2) if sg(a) == sg(b))
p3 = [OUT['b3_primary'][x] / 40 for x in ('better', 'equal', 'worse')]
p2 = [OUT['s2_primary'][x] / 40 for x in ('better', 'equal', 'worse')]
OUT['posthoc']['sign_agree_chance'] = 40 * sum(a * b for a, b in zip(p3, p2))
# exact-ish null for the agreement count: permutation of stage-2 signs over networks (fixed seed MC)
rng = random.Random(7)
s3 = [sg(x) for x in D3]; s2 = [sg(x) for x in D2]
cnt = 0; reps = 100000
for _ in range(reps):
    rng.shuffle(s2)
    if sum(1 for a, b in zip(s3, s2) if a == b) <= OUT['posthoc']['sign_agree']:
        cnt += 1
OUT['posthoc']['sign_agree_perm_p_le'] = cnt / reps
# the 17 vs 11 split, as a sign test (descriptive; the two stages share networks, so not independent)
ch_b = OUT['posthoc']['split_b3']['changed'][0] + OUT['posthoc']['split_s2']['changed'][0]
ch_w = OUT['posthoc']['split_b3']['changed'][2] + OUT['posthoc']['split_s2']['changed'][2]
OUT['posthoc']['changed_both'] = [ch_b, ch_w, sign_p(ch_b, ch_w)]
OUT['posthoc']['changed_b3_signp'] = sign_p(OUT['posthoc']['split_b3']['changed'][0], OUT['posthoc']['split_b3']['changed'][2])
# networks changed in both stages (overlap)
chg3 = {k for k in ks if not same_full(NS, k)}; chg2 = {k for k in ks if not same_full(NS2, k)}
OUT['posthoc']['changed_networks'] = [len(chg3), len(chg2), len(chg3 & chg2), len(chg3 | chg2)]

# A6: same placement under written vs Stage 2 at default
OUT['posthoc']['same_default_written_vs_s2'] = [sum(1 for k in ks if NS[k]['greedy@default']['cells'][b]['placement'] == NS2[k]['greedy@default']['cells'][b]['placement']) for b in range(4)]

# greedy stops early (B3 default) and greedy decoys
OUT['b3_stops_early_default'] = [sum(1 for k in ks if NS[k]['greedy@default']['cells'][b]['stops_early']) for b in range(4)]
OUT['b3_placed_means'] = {m: [sum(NS[k][m]['cells'][b]['placed'] for k in ks) / 40 for b in range(4)] for m in ('greedy@default', 'greedy@chosen')}

# testbed
tb = json.load(open(R / 'runs/testbed/results.json'))
OUT['testbed_keys'] = list(tb.keys())[:12]

json.dump(OUT, open(sys.argv[1], 'w'), indent=1, default=str)
print('written', sys.argv[1])
