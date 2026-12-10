"""Challenge thread X, part 2: the remaining reported numbers of D53/D54 and the
results document, recomputed from the saved per-network files and networks.jsonl.
Imports nothing from src/ or scripts/."""
import json, sys, statistics, math
from pathlib import Path

R = Path('data/tuning'); TOL = 1e-9
ks = list(range(41, 81))
nets = {json.loads(l)['k']: json.loads(l) for l in open(R / 'networks/networks.jsonl')}
s2p = {json.loads(l)['k']: json.loads(l) for l in open(R / 'paths/stage2.jsonl')}
T = {k: json.load(open(R / f'runs/test-L/networks/{k}.json')) for k in ks}
S = {k: json.load(open(R / f'runs/stage2/networks/{k}.json')) for k in ks}
seq = lambda p: [s['asset_id'] for s in p['steps']]
O = {}


def cells(net, key):
    return sorted([c for c in net['cells'] if c['key'] == key], key=lambda c: c['budget'])


def score(cs, form='per_fold'):
    return sum(((c['hits_per_fold'] if form == 'per_fold' else c['hits_fixed']) / c['n_paths'] + c['detection'] + c['earliness']) / 3 for c in cs) / 4


D3 = [score(cells(T[k], 'greedy@chosen')) - score(cells(T[k], 'greedy@default')) for k in ks]
D2 = [score(cells(S[k], 'greedy@chosen')) - score(cells(S[k], 'greedy@default')) for k in ks]
O['min_abs_nonzero_D'] = {'b3': min(abs(x) for x in D3 if abs(x) > TOL), 's2': min(abs(x) for x in D2 if abs(x) > TOL),
                          'b3_max_abs_tied': max(abs(x) for x in D3 if abs(x) <= TOL), 's2_max_abs_tied': max(abs(x) for x in D2 if abs(x) <= TOL)}

# network stats (test networks)
st = []
for k in ks:
    n = nets[k]
    m = [x for x in n['machines'] if x['type'] != 'Attacker']
    st.append({'machines': len(m), 'edges': len(n['edges']), 'paths': len(n['paths']), 'exposed': len(n['exposed'])})
O['test_stats'] = {f: [min(s[f] for s in st), max(s[f] for s in st), round(sum(s[f] for s in st) / 40, 3)] for f in st[0]}
O['test_stats_saved_vs_mine_edges'] = [T[k]['stats']['edges'] for k in ks][:5], [s['edges'] for s in st][:5]
O['test_candidates'] = [min(len(T[k]['inputs']['candidates']) for k in ks), max(len(T[k]['inputs']['candidates']) for k in ks), sum(len(T[k]['inputs']['candidates']) for k in ks) / 40]
O['routes_sim'] = [min(T[k]['stats']['routes'] for k in ks), max(T[k]['stats']['routes'] for k in ks), sum(T[k]['stats']['routes'] for k in ks) / 40]
allm = [len([x for x in nets[k]['machines'] if x['type'] != 'Attacker']) for k in range(1, 81)]
O['all_machines'] = [min(allm), max(allm), sum(allm) / 80]
O['written_paths'] = [sum(len(nets[k]['paths']) for k in range(1, 41)), sum(len(nets[k]['paths']) for k in ks)]
from collections import Counter
O['route_counts'] = dict(sorted(Counter(p['route'] for k in range(1, 81) for p in nets[k]['paths']).items()))

# A1
typ = {k: {m['asset_id']: m['type'] for m in nets[k]['machines']} for k in ks}
O['A1'] = {
    'n_written': sum(len(nets[k]['paths']) for k in ks), 'n_s2': sum(len(s2p[k]['paths']) for k in ks),
    'mean_len_written_pernet': sum(sum(len(seq(p)) for p in nets[k]['paths']) / len(nets[k]['paths']) for k in ks) / 40,
    'mean_len_s2_pernet': sum(sum(len(p['asset_sequence']) for p in s2p[k]['paths']) / len(s2p[k]['paths']) for k in ks) / 40,
    'equal_to_written': sum(1 for k in ks for p in s2p[k]['paths'] if p['asset_sequence'] in [seq(q) for q in nets[k]['paths']]),
    'first_written': dict(Counter(typ[k][seq(p)[0]] for k in ks for p in nets[k]['paths'])),
    'first_s2': dict(Counter(typ[k][p['asset_sequence'][0]] for k in ks for p in s2p[k]['paths'])),
    'target_written': dict(Counter(typ[k][p['target']] for k in ks for p in nets[k]['paths'])),
    'target_s2': dict(Counter(typ[k][p['target']] for k in ks for p in s2p[k]['paths'])),
    'written_target_not_last': sum(1 for k in ks for p in nets[k]['paths'] if p['target'] != seq(p)[-1]),
}
# reverse hops in Stage 2 paths
rev_paths = rev_hops = sw = 0
for k in ks:
    E = {(a, b) for a, b, *_ in nets[k]['edges']}
    for p in s2p[k]['paths']:
        sq = p['asset_sequence']
        r = sum(1 for a, b in zip(sq, sq[1:]) if (a, b) not in E)
        rev_hops += r; rev_paths += r > 0
        sw += any(typ[k][a] == 'Backup switch' for a in sq)
O['A1']['reverse_paths_hops_switch'] = [rev_paths, rev_hops, sw]
cand_s2 = {k: {a for p in s2p[k]['paths'] for a in p['asset_sequence']} for k in ks}
candL = {k: set(T[k]['inputs']['candidates']) for k in ks}
O['A1']['cands_s2_mean'] = sum(len(cand_s2[k]) for k in ks) / 40
O['A1']['jaccard_mean'] = sum(len(cand_s2[k] & candL[k]) / len(cand_s2[k] | candL[k]) for k in ks) / 40
O['A1']['L_inside_s2'] = sum(1 for k in ks if candL[k] <= cand_s2[k])
O['A1']['only_s2_only_L'] = [sum(len(cand_s2[k] - candL[k]) for k in ks), sum(len(candL[k] - cand_s2[k]) for k in ks)]
O['A1']['s2_candidates_equal_saved'] = all(set(S[k]['inputs']['candidates']) == cand_s2[k] for k in ks) if 'candidates' in S[ks[0]]['inputs'] else 'n/a'

# A3/A4/A5/A7 Stage 2 and B3


def per_measure(NET, b):
    out = {}
    for meas, f in (('caught', lambda c: c['caught_per_fold']), ('det', lambda c: c['detection']), ('ear', lambda c: c['earliness']), ('exp', lambda c: c['exposure'])):
        h = e = l = 0
        for k in ks:
            a = f(cells(NET[k], 'greedy@chosen')[b]); d = f(cells(NET[k], 'greedy@default')[b])
            if a > d + TOL: h += 1
            elif a < d - TOL: l += 1
            else: e += 1
        out[meas] = [h, e, l]
    return out


O['b3_per_measure'] = {b + 1: per_measure(T, b) for b in range(4)}
O['s2_per_measure'] = {b + 1: per_measure(S, b) for b in range(4)}
O['s2_stops_early'] = {w: [sum(1 for k in ks if cells(S[k], f'greedy@{w}')[b]['stops_early']) for b in range(4)] for w in ('default', 'chosen')}
O['s2_same_placement'] = [sum(1 for k in ks if cells(S[k], 'greedy@chosen')[b]['placement'] == cells(S[k], 'greedy@default')[b]['placement']) for b in range(4)]
O['s2_same_all'] = sum(1 for k in ks if all(cells(S[k], 'greedy@chosen')[b]['placement'] == cells(S[k], 'greedy@default')[b]['placement'] for b in range(4)))


def avg(NET, key, f):
    return sum(sum(f(c) for c in cells(NET[k], key)) / 4 for k in ks) / 40


O['A5_s2'] = {m: [round(avg(S, 'greedy@chosen', f), 4), round(avg(S, 'greedy@default', f), 4)] for m, f in
              (('caught', lambda c: c['caught_per_fold']), ('ear', lambda c: c['earliness']), ('det', lambda c: c['detection']))}


def where(NET, key, k_types):
    tot = entry = tgt = exp = 0
    for k in ks:
        ex = set(nets[k]['exposed'])
        for c in cells(NET[k], key):
            for a in c['placement']:
                tot += 1
                t = typ[k][a]
                if t in ('Firewall', 'Jump host', 'Engineering workstation'): entry += 1
                elif t in ('PLC', 'RTU', 'Historian'): tgt += 1
                exp += a in ex
    return [entry, tot, tgt, exp]


O['A7'] = {f'{n}_{w}': where(NET, f'greedy@{w}', None) for n, NET in (('b3', T), ('s2', S)) for w in ('default', 'chosen')}
O['A7']['b3_risk_blind'] = where(T, 'greedy@risk_blind', None)


def pearson(x, y):
    mx, my = sum(x) / len(x), sum(y) / len(y)
    sx = math.sqrt(sum((a - mx) ** 2 for a in x)); sy = math.sqrt(sum((b - my) ** 2 for b in y))
    return sum((a - mx) * (b - my) for a, b in zip(x, y)) / (sx * sy)


def ranks(v, tol):
    o = sorted(range(len(v)), key=lambda i: v[i]); r = [0.0] * len(v); i = 0
    while i < len(v):
        j = i
        while j + 1 < len(v) and abs(v[o[j + 1]] - v[o[i]]) <= tol: j += 1
        for t in range(i, j + 1): r[o[t]] = (i + j + 2) / 2
        i = j + 1
    return r


O['A6'] = {'pearson_D': pearson(D3, D2), 'spearman_tol': pearson(ranks(D3, TOL), ranks(D2, TOL)), 'spearman_exact': pearson(ranks(D3, 0), ranks(D2, 0))}
sd3 = [score(cells(T[k], 'greedy@default')) for k in ks]; sd2 = [score(cells(S[k], 'greedy@default')) for k in ks]
O['A6']['default_means'] = [sum(sd3) / 40, sum(sd2) / 40]
O['A6']['default_pearson'] = pearson(sd3, sd2)
O['A6']['s2_higher_lower'] = [sum(1 for a, b in zip(sd3, sd2) if b > a + TOL), sum(1 for a, b in zip(sd3, sd2) if b < a - TOL)]

# B3: zero held-out catches at B=1; per-fold <= fixed for centrality/random; exhaustive F; H1-H3
O['b3_zero_catch_B1'] = {w: sum(1 for k in ks if cells(T[k], f'greedy@{w}')[0]['hits_per_fold'] == 0) for w in ('default', 'chosen')}
more = fewer = n = 0
for k in ks:
    for key in ('centrality_undirected', 'centrality_directed', 'random'):
        for c in cells(T[k], key):
            n += 1
            if c['hits_per_fold'] > c['hits_fixed'] + TOL: more += 1
            if c['hits_per_fold'] < c['hits_fixed'] - TOL: fewer += 1
O['b3_perfold_vs_fixed_cells'] = [n, more, fewer]
ex = [e for k in ks for e in T[k]['exhaustive_f']]
O['b3_exhaustive'] = [len(ex), sum(1 for e in ex if e['greedy_optimal']), max(e['gap'] for e in ex)]
hyp = {h: Counter(T[k]['hypotheses'][h]['outcome'] for k in ks) for h in ('H1', 'H2', 'H3')}
O['b3_hypotheses'] = {h: dict(v) for h, v in hyp.items()}
# greedy never places off training paths: per-fold == fixed catches for greedy in every cell, both stages
O['greedy_pf_eq_fixed_all_cells'] = all(c['hits_per_fold'] == c['hits_fixed'] for NET in (T, S) for k in ks for c in NET[k]['cells'] if c['method'] == 'greedy')
# variant vs greedy (descriptive)
vd = [score(cells(T[k], 'variant@default')) - score(cells(T[k], 'greedy@default')) for k in ks]
O['variant_vs_greedy_default'] = [sum(1 for x in vd if x > TOL), sum(1 for x in vd if abs(x) <= TOL), sum(1 for x in vd if x < -TOL), sum(vd) / 40]
# method means
meth = ['centrality_undirected', 'centrality_directed', 'variant@default', 'variant@chosen', 'greedy@risk_blind', 'greedy@chosen', 'greedy@default', 'coverage_max', 'random']
O['method_means'] = {m: [round(sum(score(cells(T[k], m)) for k in ks) / 40, 3), round(sum(sum(c['exposure'] for c in cells(T[k], m)) / 4 for k in ks) / 40, 3)] for m in meth}
# testbed
tb = json.load(open(R / 'runs/testbed/results.json'))
O['testbed_scores'] = {k: (round(v['score'], 4), round(v['exposure'], 4)) for k, v in tb['scores'].items()} if 'scores' in tb else None
tbc = tb['cells']
def tscore(key):
    cs = sorted([c for c in tbc if c['key'] == key], key=lambda c: c['budget'])
    return round(score(cs), 4) if cs else None
O['testbed_rebuilt'] = {k: tscore(k) for k in ('greedy@default', 'greedy@chosen', 'greedy@risk_blind', 'variant@default', 'centrality_undirected', 'centrality_directed', 'random', 'coverage_max')}
O['testbed_same_placement'] = all(a['placement'] == b['placement'] for a, b in zip(sorted([c for c in tbc if c['key'] == 'greedy@default'], key=lambda c: c['budget']), sorted([c for c in tbc if c['key'] == 'greedy@chosen'], key=lambda c: c['budget'])))
O['testbed_exhaustive'] = [len(tb['exhaustive_f']), sum(1 for e in tb['exhaustive_f'] if e['greedy_optimal'])]
json.dump(O, open(sys.argv[1], 'w'), indent=1, default=str)
for k, v in O.items():
    print(k, json.dumps(v, default=str)[:700])
