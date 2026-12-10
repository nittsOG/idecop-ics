"""Compare two scoring runs card by card: python compare.py LAPTOP_DIR COLAB_DIR OUT_JSON"""
import csv, json, sys
from collections import Counter
from pathlib import Path
sys.path.insert(0, "/home/user/idecop-ics")
from src.plausibility import normalise_level, KEYS

lap, col, out = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
F = [f"ai_suggested_{k}" for k in KEYS]

def load(d):
    cards, heads = {}, {}
    for p in sorted(d.glob("*.csv"), key=lambda q: int(q.stem)):
        k = int(p.stem)
        heads[k] = json.loads((d / f"{k}.raw.jsonl").read_text(encoding="utf-8").splitlines()[0])
        for r in csv.DictReader(open(p, encoding="utf-8")):
            cards[(k, int(r["asset_id"]))] = r
    return cards, heads

def lv(r):
    try:
        return tuple(normalise_level(r[f]) if r[f] else None for f in F)
    except Exception:
        return tuple(r[f] or None for f in F)

def passes(v):
    return all(x is not None and x != "no" for x in v)

L, LH = load(lap); C, CH = load(col)
nets = sorted(set(LH) & set(CH))
bad_packets = [k for k in nets if LH[k]["packet_sha256"] != CH[k]["packet_sha256"]]
keys = sorted(k for k in set(L) & set(C) if k[0] in nets)
res = Counter(); per_crit = Counter(); flips = []; ctx_mismatch = 0; exact_text = 0
for key in keys:
    a, b = L[key], C[key]
    if a["context_sha256"] != b["context_sha256"]:
        ctx_mismatch += 1
    va, vb = lv(a), lv(b)
    res["cards"] += 1
    res["both_parsed"] += (a["parse_status"] == "ok" and b["parse_status"] == "ok")
    res["laptop_failed"] += a["parse_status"] != "ok"
    res["colab_failed"] += b["parse_status"] != "ok"
    res["all_four_same"] += va == vb
    exact_text += a["ai_reasoning"] == b["ai_reasoning"] and va == vb
    for i, k in enumerate(KEYS):
        per_crit[k] += va[i] == vb[i]
    pa, pb = passes(va), passes(vb)
    res["filter1_same"] += pa == pb
    if pa != pb:
        flips.append({"network": key[0], "asset_id": key[1], "laptop": va, "colab": vb})
secs = lambda D: [float(r["seconds"]) for k, r in D.items() if k in set(keys) and r["seconds"]]
sl, sc = secs(L), secs(C)
summary = {"networks_compared": len(nets), "networks_only_laptop": sorted(set(LH) - set(CH)),
           "networks_only_colab": sorted(set(CH) - set(LH)), "packet_hash_mismatch": bad_packets,
           "context_hash_mismatch": ctx_mismatch, **res, "same_answer_and_reasoning_text": exact_text,
           "per_criterion_same": dict(per_crit), "filter1_flips": flips,
           "laptop_s_per_card": round(sum(sl) / len(sl), 1) if sl else None,
           "colab_s_per_card": round(sum(sc) / len(sc), 1) if sc else None}
out.write_text(json.dumps(summary, indent=1) + "\n")
print({k: v for k, v in summary.items() if k != "filter1_flips"}, "flips:", len(flips))
