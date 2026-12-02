import csv, hashlib, subprocess
rows=list(csv.DictReader(open("data/tuning/ledger.csv")))
bad=[]
for r in rows:
    b=subprocess.run(["git","show",f"{r['commit']}:{r['path']}"],capture_output=True)
    if b.returncode or hashlib.sha256(b.stdout).hexdigest()!=r["sha256"]: bad.append((r['batch'],r['path'],r['commit']))
print("ledger rows:",len(rows),"mismatches:",bad)
# B3 rows: also current HEAD file equals ledger where unchanged since
for r in rows:
    if r['batch']!='B3' or r['commit']=='3446b68': continue
    cur=hashlib.sha256(open(r['path'],'rb').read()).hexdigest()
    print(r['path'], 'HEAD same' if cur==r['sha256'] else 'HEAD differs')
