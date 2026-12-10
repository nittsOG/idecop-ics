"""Challenge thread X: the candidates (L, V, G2) re-derived from the raw files.
Imports nothing from src/ or scripts/; uses only csv/json and Filter 1's rule as
D26 states it (pass iff all four criteria answered and none is No)."""
import csv, json, random, math, collections, sys
from pathlib import Path

R = Path('data/tuning')
KEYS = ['decoy_exists', 'attacker_reach', 'useful_signal', 'reliable_indicator']
nets = {json.loads(l)['k']: json.loads(l) for l in open(R / 'networks/networks.jsonl')}
seq = lambda p: [s['asset_id'] for s in p['steps']]
onpath = {k: {a for p in n['paths'] for a in seq(p)} for k, n in nets.items()}
lap = {}
for k in range(1, 81):
    for r in csv.DictReader(open(R / f'review/laptop/{k}.csv', encoding='utf-8')):
        lap[(k, int(r['asset_id']))] = r
dec = {(int(r['network']), int(r['asset_id'])): r for r in csv.DictReader(open(R / 'review/validation/decisions.csv', encoding='utf-8'))}
scope = {(int(r['network']), int(r['asset_id'])): r for r in csv.DictReader(open(R / 'review/validation/scope.csv', encoding='utf-8'))}
cand = {(int(r['network']), int(r['asset_id'])): r for r in csv.DictReader(open(R / 'review/candidates.csv', encoding='utf-8'))}
out = {}


def f1(vals):
    v = [(vals[k] or '').strip().lower().replace(' ', '_') for k in KEYS]
    return all(x and x != 'no' for x in v)


# every machine except the Attacker has a card
cards = sorted(lap)
out['cards'] = len(cards)
lap_pass = {c: f1({k: lap[c]['ai_suggested_' + k] for k in KEYS}) for c in cards}
out['laptop_pass_total'] = sum(lap_pass.values())
out['laptop_pass_onpath'] = sum(1 for c in cards if lap_pass[c] and c[1] in onpath[c[0]])
out['laptop_pass_offpath'] = sum(1 for c in cards if lap_pass[c] and c[1] not in onpath[c[0]])
out['onpath_total'] = sum(1 for c in cards if c[1] in onpath[c[0]])
rej_on = [c for c in cards if not lap_pass[c] and c[1] in onpath[c[0]]]
out['laptop_rejected_onpath'] = len(rej_on)
out['rejected_onpath_list'] = rej_on
# which criterion was No on the 14
crit = collections.Counter()
for c in rej_on:
    v = [lap[c]['ai_suggested_' + k].strip().lower() for k in KEYS]
    crit[KEYS[v.index('no')] if 'no' in v else 'blank'] += 1
out['rejected_onpath_first_no'] = dict(crit)

# the sample draw, re-done from the categories (same seed and rule as declared in D51 item 7)
passed = [c for c in cards if lap_pass[c] and c[1] in onpath[c[0]]]
k = round(0.2 * len(passed))
drawn = set(random.Random(51020).sample(passed, k))
out['sample_k'] = k
out['sample_equals_scope'] = drawn == {c for c, r in scope.items() if r['drawn'] == 'y'}
# Claude's decisions on the sample
samp = [c for c in drawn]
f_lap = [lap_pass[c] for c in samp]
f_cl = [f1({kk: dec[c]['final_' + kk] for kk in KEYS}) for c in samp]
out['sample_filter1_disagree'] = sum(1 for a, b in zip(f_lap, f_cl) if a != b)
out['sample_any_level_differs'] = sum(1 for c in samp if any(dec[c]['laptop_' + kk].strip().lower() != dec[c]['final_' + kk].strip().lower() for kk in KEYS))
# how close to the line: Claude 'mostly_no' on any criterion in the sample
out['sample_claude_mostly_no_any'] = sum(1 for c in samp if any(dec[c]['final_' + kk].strip().lower() == 'mostly_no' for kk in KEYS))
out['sample_laptop_mostly_no_any'] = sum(1 for c in samp if any(dec[c]['laptop_' + kk].strip().lower() == 'mostly_no' for kk in KEYS))
# 95% upper bounds for 0 of n
n = len(samp)
out['cp_upper_two_sided_95'] = 1 - 0.025 ** (1 / n)
out['cp_upper_one_sided_95'] = 1 - 0.05 ** (1 / n)
# level-by-level direction of disagreement
order = {'no': 0, 'mostly_no': 1, 'mostly_yes': 2, 'yes': 3}
dirn = collections.Counter()
for c in samp:
    for kk in KEYS:
        a = dec[c]['laptop_' + kk].strip().lower(); b = dec[c]['final_' + kk].strip().lower()
        if a != b:
            dirn[(kk, 'claude stricter' if order[b] < order[a] else 'claude more generous')] += 1
out['sample_level_direction'] = {f'{a}|{b}': v for (a, b), v in sorted(dirn.items())}

# the 14 overturns: on path, final passes, reason given, and which paths
ov = []
for c in rej_on:
    d = dec[c]
    paths = [p for p in nets[c[0]]['paths'] if c[1] in seq(p)]
    steps = [seq(p).index(c[1]) + 1 for p in paths]
    ov.append({'card': c, 'name': lap[c]['asset_name'], 'n_paths': len(paths), 'steps_on_paths': steps,
               'is_target_of': sum(1 for p in paths if p.get('target') == c[1]),
               'final_pass': f1({kk: d['final_' + kk] for kk in KEYS}), 'decided_by': d['decided_by'],
               'reason_len': len(d['reason'])})
out['overturns'] = ov
out['overturns_all_pass'] = all(o['final_pass'] for o in ov)

# final L from the raw files, and comparison with candidates.csv and the path rule
final = {}
for c in cards:
    if c in dec:
        final[c] = f1({kk: dec[c]['final_' + kk] for kk in KEYS}) and c[1] in onpath[c[0]]
    else:
        final[c] = lap_pass[c] and c[1] in onpath[c[0]]
out['L_final'] = sum(final.values())
out['L_equals_candidates_csv'] = all(int(cand[c]['L']) == int(final[c]) for c in cards) and len(cand) == len(cards)
out['L_equals_path_rule'] = all(final[c] == (c[1] in onpath[c[0]]) for c in cards)
# a laptop-only L (no validation) for comparison: which networks would differ
lap_only = {c: lap_pass[c] and c[1] in onpath[c[0]] for c in cards}
diff_nets = sorted({c[0] for c in cards if lap_only[c] != final[c]})
out['laptop_only_L'] = sum(lap_only.values())
out['networks_where_laptop_only_differs'] = diff_nets
out['test_networks_where_laptop_only_differs'] = [k for k in diff_nets if k >= 41]
# off-path cards: all fail
out['offpath_cards'] = sum(1 for c in cards if c[1] not in onpath[c[0]])
out['offpath_any_final_pass'] = sum(1 for c in cards if c[1] not in onpath[c[0]] and final[c])
json.dump(out, open(sys.argv[1], 'w'), indent=1, default=str)
for kk, v in out.items():
    if kk != 'overturns':
        print(kk, v)
for o in ov:
    print(o)
