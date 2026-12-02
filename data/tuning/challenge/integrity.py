"""Challenge thread X: integrity checks with own code. (1) every ledger.csv row's
SHA-256 at its commit, and the latest row of each path against the working tree;
(2) every tuning-manifest entry against the working tree, and the manifest's history;
(3) Phase D's manifest and code identical to main; (4) GitHub's push log for
tuning-study (saved by `gh api repos/<owner>/<repo>/activity?ref=refs/heads/tuning-study`
into github-activity.tsv) forms one fast-forward chain from the branch's creation.
Run from the repository root:  python integrity.py OUT.json"""
import csv, hashlib, json, subprocess, sys
from pathlib import Path
out = {}
sha = lambda b: hashlib.sha256(b).hexdigest()
show = lambda c, p: subprocess.run(['git', 'show', f'{c}:{p}'], capture_output=True, check=True).stdout
rows = list(csv.DictReader(open('data/tuning/ledger.csv')))
bad = [r['path'] + '@' + r['commit'] for r in rows if sha(show(r['commit'], r['path'])) != r['sha256'].strip()]
last = {r['path']: r for r in rows}
drift = [p for p, r in last.items() if not Path(p).exists() or sha(Path(p).read_bytes()) != r['sha256'].strip()]
out['ledger'] = {'rows': len(rows), 'mismatch_at_commit': bad, 'latest_row_differs_from_tree': drift}
m = json.load(open('data/freeze/tuning-manifest.json'))
out['manifest'] = {'files': len(m['files']), 'mismatch': [p for p, h in m['files'].items() if sha(Path(p).read_bytes()) != h],
                   'history': [[h['stage'], h['at'], h['commit'][:7], len(h['added'])] for h in m['history']]}
main = subprocess.run(['git', 'rev-parse', 'origin/main'], capture_output=True, text=True).stdout.strip()
out['phase_d'] = {'main': main[:7], 'manifest_equal_main': show(main, 'data/freeze/manifest.json') == Path('data/freeze/manifest.json').read_bytes(),
                  'code_diff_vs_main': subprocess.run(['git', 'diff', '--name-only', main, 'HEAD', '--', 'data/freeze/manifest.json', 'data/results',
                                                       'scripts/evaluate.py', 'src/optimizer', 'src/evaluation', 'src/graph_model', 'src/explain', 'src/plausibility'],
                                                      capture_output=True, text=True).stdout.split()}
act = Path(__file__).with_name('github-activity.tsv')
if act.exists():
    ev = sorted(set(tuple(l.split('\t')) for l in act.read_text().splitlines() if l.strip()))
    gaps = [e[0] for a, e in zip(ev, ev[1:]) if e[2] != a[3]]
    nonff = [e[0] for e in ev if e[2].strip('0') and subprocess.run(['git', 'merge-base', '--is-ancestor', e[2], e[3]]).returncode != 0]
    out['push_log'] = {'events': len(ev), 'types': sorted({e[1] for e in ev}), 'first': ev[0][:2], 'last': [ev[-1][0], ev[-1][3][:7]],
                       'chain_gaps': gaps, 'non_fast_forward': nonff}
json.dump(out, open(sys.argv[1], 'w'), indent=1)
print(json.dumps(out, indent=1))
