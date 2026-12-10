"""Generate Stage 2's route-rule paths for the test networks (03-tuning-study.md §10; D51 item 11). Batch B2b.

    python scripts/tuning_stage2.py --batch B2b      # writes data/tuning/paths/stage2.jsonl once

Reads the frozen networks (data/tuning/networks/networks.jsonl) and, for each
test network (41-80), draws as many paths as it has written paths with
random.Random(52000 + k) (src/tuning/stage2.py). Writes one line per network
and refuses to overwrite. Computes no measure (plan §9): it enumerates routes on
the topology only. Runs only as batch B2b, which generates and freezes them.
"""
import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.tuning import PLAN  # noqa: E402
from src.tuning.export import canonical, sha256_file  # noqa: E402
from src.tuning.runio import NETWORKS, STAGE2  # noqa: E402
from src.tuning.stage2 import stage2_paths  # noqa: E402


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--batch")
    args = ap.parse_args()
    if args.batch != "B2b":
        raise SystemExit("REFUSED: Stage 2's paths are generated and frozen in batch B2b (D51 item 14).")
    if STAGE2.exists():
        raise SystemExit(f"REFUSED: {STAGE2.relative_to(ROOT)} exists; it is generated once.")
    recs = {json.loads(ln)["k"]: json.loads(ln) for ln in NETWORKS.read_text(encoding="utf-8").splitlines() if ln}
    lo, hi = PLAN["networks"]["test"]
    STAGE2.parent.mkdir(parents=True, exist_ok=True)
    tmp = STAGE2.with_name(STAGE2.name + ".partial")
    total = short = 0
    with open(tmp, "w", encoding="utf-8", newline="\n") as f:
        for k in range(lo, hi + 1):
            s = stage2_paths(recs[k])
            f.write(canonical(s).decode("utf-8") + "\n")
            total += len(s["paths"])
            short += s["shortfall"]
    tmp.rename(STAGE2)
    print(f"Wrote {STAGE2.relative_to(ROOT)}: {hi - lo + 1} test networks, {total} paths, shortfall {short}; "
          f"SHA-256 {sha256_file(STAGE2)}")


if __name__ == "__main__":
    main()
