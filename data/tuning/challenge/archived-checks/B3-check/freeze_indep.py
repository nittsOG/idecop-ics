import json, hashlib, subprocess, sys
def sha(b): return hashlib.sha256(b).hexdigest()
m = json.load(open("data/freeze/tuning-manifest.json"))
files = m["files"]
print("manifest keys:", [k for k in m.keys()])
print("files:", len(files))
bad = [p for p,h in files.items() if sha(open(p,"rb").read()) != h]
print("mismatch in working tree:", bad)
# compare with each B3 commit
for c in ["f1084b0","63bc55d","068fbca","fe78f4b","c1d2fa2","f9eb57c"]:
    badc=[]
    for p,h in files.items():
        b = subprocess.run(["git","show",f"{c}:{p}"],capture_output=True).stdout
        if sha(b)!=h: badc.append(p)
    print(c, "mismatches:", badc)
# manifest before B3 (6d0b802 / f37894e) vs at f1084b0
old = json.loads(subprocess.run(["git","show","f37894e:data/freeze/tuning-manifest.json"],capture_output=True).stdout)
added = set(files)-set(old["files"]); removed=set(old["files"])-set(files)
changed=[p for p in old["files"] if p in files and old["files"][p]!=files[p]]
print("before B3:", len(old["files"]), "added:", added, "removed:", removed, "changed:", changed)
print("other keys diff:", {k:(old.get(k)==m.get(k)) for k in set(old)|set(m) if k!="files"})
# Phase D manifest unchanged vs main
pd_main = subprocess.run(["git","show","c8a402a:data/freeze/manifest.json"],capture_output=True).stdout
print("Phase D manifest identical to main:", pd_main == open("data/freeze/manifest.json","rb").read())
pd = json.loads(pd_main)
pf = pd.get("files", pd)
if isinstance(pf, dict):
    badpd=[p for p,h in pf.items() if isinstance(h,str) and sha(open(p,"rb").read())!=h]
    print("Phase D files:", len(pf), "mismatch:", badpd)
