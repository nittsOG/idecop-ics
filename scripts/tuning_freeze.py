"""The tuning study's freeze manifest (D51 item 14 (h); 03-tuning-study.md §11). Batch B2b.

    python scripts/tuning_freeze.py write             # B2b: the code, plan.json, the catalogue, Phase D's files
    python scripts/tuning_freeze.py add STAGE FILE... # later files (networks, packets, Stage 2, candidates.csv)
    python scripts/tuning_freeze.py check             # every frozen file matches; Phase D's manifest too

Writes data/freeze/tuning-manifest.json only. Entries are only ever added: a
file already frozen with another hash is refused, and `write` refuses if the
manifest exists. Phase D's manifest (data/freeze/manifest.json, written by
scripts/freeze.py) is never touched.
"""
import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.tuning import freeze as fz  # noqa: E402


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("write")
    a = sub.add_parser("add")
    a.add_argument("stage")
    a.add_argument("files", nargs="+")
    sub.add_parser("check")
    args = ap.parse_args()
    if args.cmd == "write":
        m = fz.write("code (B2b)", fz.STUDY_CODE + fz.PHASE_D_READ + fz.OTHER_READ)
        print(f"Wrote {fz.MANIFEST.relative_to(ROOT)}: {len(m['files'])} files.")
    elif args.cmd == "add":
        before = len(fz.load()["files"])
        m = fz.add(args.stage, args.files)
        print(f"{fz.MANIFEST.relative_to(ROOT)}: {len(m['files']) - before} added, {len(m['files'])} in all.")
    else:
        m = fz.load()
        problems = fz.check(m)
        if problems:
            raise SystemExit("FAILED: " + "; ".join(problems))
        print(f"{len(m['files'])} frozen files match ({', '.join(h['stage'] for h in m['history'])}); "
              "Phase D's manifest matches too.")


if __name__ == "__main__":
    main()
