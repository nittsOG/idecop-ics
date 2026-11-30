"""
tuning_validate.py — the validation scope of D51 item 7 (j2 A), and checks on
Claude's decisions. Scores nothing and computes no measure (plan §9).

  python scripts/tuning_validate.py scope <packets_dir> <laptop_dir> <out_csv>
      Classify every card by the laptop's answers under Filter 1 (D26) and draw
      the 20% sample with random.Random(51020) (03-tuning-study.md §5).
      Writes <out_csv>; prints a short summary.

  python scripts/tuning_validate.py check <scope_csv> <decisions_csv>
      Every card in scope decided; every final answer passes the sequential
      and path rules; a reason wherever Claude's levels differ from the laptop's.

Categories: failed (no usable laptop answer), rejected (Filter 1 fails, on a
path), offpath (Filter 1 fails, on no path: decided by the path rule, D26
item 4, not re-scored), passed (sample drawn from these).
"""
import csv
import json
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from plausibility import KEYS, RubricError, check_answers, passes  # noqa: E402

SEED = 51020
FRACTION = 0.2
SCOPE_FIELDS = ["network", "asset_id", "asset_name", "n_paths", "parse_status",
                "laptop_" + KEYS[0], "laptop_" + KEYS[1], "laptop_" + KEYS[2], "laptop_" + KEYS[3],
                "laptop_outcome", "category", "in_scope", "drawn"]


def classify(packets_dir, laptop_dir):
    cards = []
    for pk_path in sorted(Path(packets_dir).glob("*.json")):
        pk = json.loads(pk_path.read_text(encoding="utf-8"))
        k = pk["network"]
        rows = {int(r["asset_id"]): r for r in
                csv.DictReader(open(Path(laptop_dir) / f"{k}.csv", encoding="utf-8"))}
        for c in sorted(pk["cards"], key=lambda c: c["asset_id"]):
            r = rows[c["asset_id"]]
            vals = {key: r["ai_suggested_" + key] for key in KEYS}
            outcome, cat = "", ""
            if r["parse_status"] != "ok":
                cat = "failed"
            else:
                try:
                    ok = passes(vals, c["n_paths"])
                    outcome = "pass" if ok else "fail"
                    cat = "passed" if ok else ("rejected" if c["n_paths"] > 0 else "offpath")
                except RubricError:
                    cat = "failed"
            cards.append({"network": k, "asset_id": c["asset_id"], "asset_name": c["name"],
                          "n_paths": c["n_paths"], "parse_status": r["parse_status"],
                          **{"laptop_" + key: vals[key] for key in KEYS},
                          "laptop_outcome": outcome, "category": cat})
    cards.sort(key=lambda d: (d["network"], d["asset_id"]))
    return cards


def draw(cards):
    passed = [(d["network"], d["asset_id"]) for d in cards if d["category"] == "passed"]
    k = round(FRACTION * len(passed))
    chosen = set(random.Random(SEED).sample(passed, k))
    for d in cards:
        d["drawn"] = "y" if (d["network"], d["asset_id"]) in chosen else "n"
        d["in_scope"] = "y" if d["category"] in ("failed", "rejected") or d["drawn"] == "y" else (
            "path-rule" if d["category"] == "offpath" else "n")
    return cards, len(passed), k


def cmd_scope(packets_dir, laptop_dir, out_csv):
    cards, n_passed, k = draw(classify(packets_dir, laptop_dir))
    with open(out_csv, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=SCOPE_FIELDS, lineterminator="\n")
        w.writeheader()
        w.writerows(cards)
    count = {c: sum(d["category"] == c for d in cards) for c in ("failed", "rejected", "offpath", "passed")}
    print(f"cards {len(cards)}: failed {count['failed']}, rejected on a path {count['rejected']}, "
          f"rejected on no path {count['offpath']}, passed {count['passed']}; "
          f"sample {k} of {n_passed} (random.Random({SEED})); Claude reads "
          f"{sum(d['in_scope'] == 'y' for d in cards)}; written {out_csv}")


def cmd_check(scope_csv, decisions_csv):
    scope = {(r["network"], r["asset_id"]): r for r in csv.DictReader(open(scope_csv, encoding="utf-8"))}
    dec = {(r["network"], r["asset_id"]): r for r in csv.DictReader(open(decisions_csv, encoding="utf-8"))}
    problems = []
    want = {key for key, r in scope.items() if r["in_scope"] in ("y", "path-rule")}
    if want != set(dec):
        problems.append(f"decided {len(dec)}, in scope {len(want)}; missing {sorted(want - set(dec))}, "
                        f"extra {sorted(set(dec) - want)}")
    for key, r in dec.items():
        n_paths = int(scope[key]["n_paths"]) if key in scope else 0
        final = {k: r["final_" + k] for k in KEYS}
        try:
            check_answers(final, n_paths)
        except RubricError as e:
            problems.append(f"{key}: final answers break a rule: {e}")
        laptop = [r["laptop_" + k] for k in KEYS]
        claude = [r["claude_" + k] for k in KEYS]
        if r["category"] != "offpath" and laptop != claude and not r["reason"].strip():
            problems.append(f"{key}: Claude differs from the laptop with no reason")
    print("check:", "pass" if not problems else "FAIL", f"({len(dec)} decisions)")
    for p in problems:
        print("  -", p)
    return 0 if not problems else 1


if __name__ == "__main__":
    if len(sys.argv) == 5 and sys.argv[1] == "scope":
        cmd_scope(*sys.argv[2:])
    elif len(sys.argv) == 4 and sys.argv[1] == "check":
        sys.exit(cmd_check(*sys.argv[2:]))
    else:
        print(__doc__)
        sys.exit(2)
