"""B4 independent check: regenerate every test network's Stage 2 paths with code written for this
check (own BFS and DFS, no networkx, no src/tuning), from networks.jsonl and the rule of
03-tuning-study.md section 10 with D52's declared choices (pool over every entry-target pair,
per-pair cutoff shortest + 1, sorted pool, rng.sample without replacement). Compare to stage2.jsonl."""
import json, random
from collections import deque
ENTRY = {"Firewall", "Jump host", "Engineering workstation"}; TARGET = {"PLC", "RTU", "Historian"}
nets = {json.loads(l)["k"]: json.loads(l) for l in open("data/tuning/networks/networks.jsonl")}
s2 = {json.loads(l)["k"]: json.loads(l) for l in open("data/tuning/paths/stage2.jsonl")}
def dist(adj, s, t):
    seen = {s: 0}; q = deque([s])
    while q:
        x = q.popleft()
        for y in adj[x]:
            if y not in seen: seen[y] = seen[x] + 1; q.append(y)
    return seen.get(t)
def simple_paths(adj, s, t, maxhops):
    out = []; stack = [(s, [s])]
    while stack:
        x, p = stack.pop()
        if x == t: out.append(tuple(p)); continue
        if len(p) - 1 >= maxhops: continue
        for y in adj[x]:
            if y not in p: stack.append((y, p + [y]))
    return out
ok = rule_ok = 0; bad = []
for k in range(41, 81):
    n = nets[k]; types = {m["asset_id"]: m["type"] for m in n["machines"]}
    keep = {a for a, t in types.items() if t != "Attacker"}
    adj = {a: set() for a in keep}
    for a, b, _ in n["edges"]:
        if a in keep and b in keep: adj[a].add(b); adj[b].add(a)
    pool = set()
    for e in sorted(a for a in keep if types[a] in ENTRY):
        for t in sorted(a for a in keep if types[a] in TARGET):
            d = dist(adj, e, t)
            if e == t or d is None: continue
            pool.update(simple_paths(adj, e, t, d + 1))
    pool = sorted(pool)
    want = len(n["paths"])
    drawn = random.Random(52000 + k).sample(pool, min(want, len(pool)))
    mine = {"k": k, "paths_wanted": want, "routes_available": len(pool), "shortfall": want - len(drawn),
            "paths": [{"name": f"S{i}", "asset_sequence": list(r), "length": len(r), "target": r[-1]} for i, r in enumerate(drawn, 1)]}
    rule_ok += all(tuple(p["asset_sequence"]) in set(pool) for p in s2[k]["paths"]) and s2[k]["routes_available"] == len(pool)
    if mine == s2[k]: ok += 1
    else: bad.append(k)
print(f"Stage 2 paths regenerated independently: {ok} of 40 networks equal stage2.jsonl; every frozen path obeys the rule and the pool size matches on {rule_ok} of 40; differing: {bad}")
