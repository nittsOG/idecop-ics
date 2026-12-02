import csv, hashlib, subprocess, sys
rows=list(csv.DictReader(open("data/tuning/ledger.csv")))
bad=[]
for r in rows:
    b=subprocess.run(["git","show",f"{r['commit']}:{r['path']}"],capture_output=True)
    if b.returncode or hashlib.sha256(b.stdout).hexdigest()!=r["sha256"]: bad.append((r['batch'],r['path'],r['commit']))
print("ledger rows:",len(rows),"mismatches:",bad)
# B4 rows: does HEAD still hold the same bytes?
for r in rows:
    if r['batch']!='B4': continue
    cur=hashlib.sha256(open(r['path'],'rb').read()).hexdigest()
    print(' ', r['path'], r['commit'], 'HEAD same' if cur==r['sha256'] else 'HEAD differs')
