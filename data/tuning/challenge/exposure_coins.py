"""Challenge thread X: are the exposed-device rules plain 1/2 coins? Counts exposed
workstations, HMIs and PLCs on the 80 study networks (from networks.jsonl, no
generation) and on 2,000 self-test networks (seeds 90101-92100, generated with the
frozen generator; no study network is generated or scored). Run from the repository root."""
import json, sys, math, collections
from pathlib import Path
sys.path.insert(0, str(Path.cwd()))
from src.tuning.generator import generate
out = {}
c = collections.Counter()
for l in open('data/tuning/networks/networks.jsonl'):
    n = json.loads(l); t = {m['asset_id']: m['type'] for m in n['machines']}
    for a in n['exposed']: c[t[a]] += 1
out['study_80'] = dict(c)
p40 = math.comb(80, 40) / 2 ** 80
out['p_exactly_40_each_of_three'] = p40 ** 3
for lo, hi in ((90101, 90180), (90101, 92100)):
    c = collections.Counter()
    for k in range(lo, hi + 1):
        n = generate(k); t = {m['asset_id']: m['type'] for m in n['machines']}
        for a in n['exposed']: c[t[a]] += 1
    out[f'selftest_{lo}_{hi}'] = dict(c)
json.dump(out, open(sys.argv[1], 'w'), indent=1)
print(json.dumps(out, indent=1))
