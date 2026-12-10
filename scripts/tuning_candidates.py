"""
tuning_candidates.py — G2: the final candidate set of every study network,
data/tuning/review/candidates.csv (tasks/V.md §4 step 5; D51 item 7; D52).
Reads the validation's decisions, the laptop's answers, the packets and the
frozen networks. Computes no measure (plan §9).

  python scripts/tuning_candidates.py build    write candidates.csv; print a short summary
  python scripts/tuning_candidates.py check    rebuild it in memory and compare byte for byte

One row per machine of each network, the Attacker excluded, in network then
machine order, with the columns of CANDIDATE_FIELDS (src/tuning/runio.py):
- L = 1 when Filter 1 (`passes`, D26) holds on the final answers: the final_
  columns of review/validation/decisions.csv for every card V decided (read by
  Claude, or by the path rule), the laptop's answers (review/laptop/<k>.csv)
  for the passed cards the sample did not draw;
- path_rule = 1 when the machine is a step of at least one of the network's
  written paths (path_rule_set, from networks/networks.jsonl), cross-checked
  against the packet's n_paths > 0.
"""
import csv
import io
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from plausibility import KEYS, passes  # noqa: E402
from tuning.runio import CANDIDATE_FIELDS, CANDIDATES, NETWORKS, path_rule_set, read_candidates  # noqa: E402

REVIEW = ROOT / "data" / "tuning" / "review"
SCOPE = REVIEW / "validation" / "scope.csv"
DECISIONS = REVIEW / "validation" / "decisions.csv"
LARGEST_BUDGET = 4  # plan §2 (b): K = 4, budgets 1-4


def build_rows():
    scope = {(int(r["network"]), int(r["asset_id"])): r for r in csv.DictReader(open(SCOPE, encoding="utf-8"))}
    dec = {(int(r["network"]), int(r["asset_id"])): r for r in csv.DictReader(open(DECISIONS, encoding="utf-8"))}
    nets = [json.loads(ln) for ln in NETWORKS.read_text(encoding="utf-8").splitlines() if ln.strip()]
    rows, problems, used = [], [], set()
    for rec in sorted(nets, key=lambda r: r["k"]):
        k = rec["k"]
        on_path = set(path_rule_set(rec))
        packet = json.loads((REVIEW / "packets" / f"{k}.json").read_text(encoding="utf-8"))
        cards = {c["asset_id"]: c for c in packet["cards"]}
        laptop = {int(r["asset_id"]): r for r in csv.DictReader(open(REVIEW / "laptop" / f"{k}.csv", encoding="utf-8"))}
        machines = sorted((m for m in rec["machines"] if m["asset_type"] != "Attacker"), key=lambda m: m["asset_id"])
        if set(cards) != {m["asset_id"] for m in machines}:
            problems.append(f"network {k}: packet cards and machines differ")
        for m in machines:
            a, key = m["asset_id"], (k, m["asset_id"])
            c = cards.get(a)
            if c is None:
                continue
            if c["name"] != m["name"]:
                problems.append(f"{key}: name {m['name']!r} in the network, {c['name']!r} in the packet")
            if (c["n_paths"] > 0) != (a in on_path):
                problems.append(f"{key}: n_paths {c['n_paths']} disagrees with the written paths")
            if key in dec:
                vals = {x: dec[key]["final_" + x] for x in KEYS}
                used.add(key)
            else:
                s = scope.get(key)
                if s is None or s["in_scope"] != "n" or s["category"] != "passed":
                    problems.append(f"{key}: neither decided by V nor a passed card left undrawn")
                    continue
                vals = {x: laptop[a]["ai_suggested_" + x] for x in KEYS}
                if [vals[x] for x in KEYS] != [s["laptop_" + x] for x in KEYS]:
                    problems.append(f"{key}: the laptop's answers differ from scope.csv")
            L = 1 if passes(vals, c["n_paths"]) else 0
            pr = 1 if a in on_path else 0
            if L and not pr:
                problems.append(f"{key}: in L but on no written path")
            rows.append({"network": k, "asset_id": a, "name": m["name"], "L": L, "path_rule": pr})
    if set(dec) - used:
        problems.append(f"decisions for machines not in any network: {sorted(set(dec) - used)}")
    return rows, problems


def render(rows) -> bytes:
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=CANDIDATE_FIELDS, lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
    return buf.getvalue().encode("utf-8")


def describe(rows):
    """Sizes of the inputs, per network; not a measure."""
    by = {}
    for r in rows:
        d = by.setdefault(r["network"], {"machines": 0, "L": 0, "path_rule": 0})
        d["machines"] += 1
        d["L"] += r["L"]
        d["path_rule"] += r["path_rule"]
    sizes = [d["L"] for d in by.values()]
    small = sorted(k for k, d in by.items() if d["L"] < LARGEST_BUDGET)
    print(f"{len(rows)} rows in {len(by)} networks; L {sum(sizes)} machines, path-rule set "
          f"{sum(d['path_rule'] for d in by.values())}; L per network {min(sizes)}-{max(sizes)}; "
          f"networks with L smaller than {LARGEST_BUDGET} (the largest budget): {len(small)}"
          + (f" {small}" if small else ""))


def main():
    if len(sys.argv) != 2 or sys.argv[1] not in ("build", "check"):
        print(__doc__)
        sys.exit(2)
    rows, problems = build_rows()
    if problems:
        print("FAILED:")
        for p in problems:
            print("  -", p)
        sys.exit(1)
    data = render(rows)
    if sys.argv[1] == "build":
        CANDIDATES.write_bytes(data)
    elif CANDIDATES.read_bytes() != data:
        print(f"FAILED: {CANDIDATES.relative_to(ROOT)} differs from its rebuild")
        sys.exit(1)
    loaded = read_candidates(CANDIDATES)
    assert sum(len(v["L"]) for v in loaded.values()) == sum(r["L"] for r in rows)
    describe(rows)
    print(("written " if sys.argv[1] == "build" else "rebuilt byte for byte: ") + str(CANDIDATES.relative_to(ROOT))
          + "; read_candidates() loads it")


if __name__ == "__main__":
    main()
