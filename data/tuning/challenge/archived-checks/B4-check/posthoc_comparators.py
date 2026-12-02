"""Post-hoc, descriptive counts used in tuning/B3-B4-thesis-analysis.md sections 3.2 and 3.6 (no test, no new run).
Run from the repository root: python posthoc_comparators.py"""
import json, math, statistics
NETS = range(41, 81)
B3 = {k: json.load(open(f"data/tuning/runs/test-L/networks/{k}.json")) for k in NETS}
cell = lambda f, key, b: [c for c in f["cells"] if c["key"] == key and c["budget"] == b][0]
for m in ("greedy@default", "centrality_undirected", "centrality_directed", "random"):
    for b in (1, 2, 3, 4):
        cs = [cell(B3[k], m, b) for k in NETS]
        print(m, b, "score %.3f placed %.2f exposure %.3f" % (sum((c["caught_per_fold"] + c["detection"] + c["earliness"]) / 3 for c in cs) / 40,
              sum(c["placed"] for c in cs) / 40, sum(c["exposure"] for c in cs) / 40))
d = [B3[k]["scores"]["centrality_undirected"]["score"] - B3[k]["scores"]["default"]["score"] for k in NETS]
print("centrality_undirected - greedy: median %.4f, higher %d, lower %d" % (statistics.median(d), sum(x > 1e-9 for x in d), sum(x < -1e-9 for x in d)))
for n, m in ((31, 22), (25, 18)):
    for p in (0.6, 0.65, 0.7, 0.75, 0.8):
        print("power n=%d need %d at win share %.2f: %.2f" % (n, m, p, sum(math.comb(n, i) * p**i * (1 - p)**(n - i) for i in range(n + 1) if i >= m or i <= n - m)))
