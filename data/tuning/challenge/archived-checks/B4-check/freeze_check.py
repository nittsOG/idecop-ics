import json,hashlib,subprocess
def show(c,p):
    r=subprocess.run(['git','show',f'{c}:{p}'],capture_output=True); return r.stdout if r.returncode==0 else None
H=lambda b: hashlib.sha256(b).hexdigest()
new=json.loads(show('HEAD','data/freeze/tuning-manifest.json'))
old=json.loads(show('f120bb9','data/freeze/tuning-manifest.json'))
added=set(new['files'])-set(old['files']); removed=set(old['files'])-set(new['files'])
changed=[p for p in old['files'] if p in new['files'] and old['files'][p]!=new['files'][p]]
print('added',sorted(added),'removed',sorted(removed),'changed',changed)
print('history prefix unchanged:', new['history'][:len(old['history'])]==old['history'], 'new entries:', [h['stage'] for h in new['history'][len(old['history']):]])
print('study/note unchanged:', new['study']==old['study'], new['note']==old['note'])
for c in ['ecd90db','1b617df','1c3656b','ffee0df','8a0a145','16d146b']:
    bad=[p for p,s in new['files'].items() if show(c,p) is None or H(show(c,p))!=s]
    mh=H(show(c,'data/freeze/tuning-manifest.json'))
    print(c,'mismatch',bad,'manifest',mh[:8])
# Phase D manifest identical to main
print('Phase D manifest identical to main:', show('origin/main','data/freeze/manifest.json')==show('HEAD','data/freeze/manifest.json'))
pd=json.loads(show('HEAD','data/freeze/manifest.json'))
print('phase D keys', list(pd.keys())[:5])
