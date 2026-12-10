"""
Plant data input (D55; docs/04-plant-data-input.md §6). Run from the repository root:

    python scripts/plant_import.py check  data/plants/<plant>          the map sheets, or all seven once a drafted one is saved
    python scripts/plant_import.py draft  data/plants/<plant> [--max-paths N]
                                          writes paths.draft.csv, asset_profiles.draft.csv, draft-report.json
    python scripts/plant_import.py build  data/plants/<plant> [--db PATH] [--overwrite]
                                          writes data/plants/<plant>/plant.db and build-report.json

After `draft`, the engineer edits asset_profiles.draft.csv and the analyst
paths.draft.csv; save both under their final names (asset_profiles.csv,
paths.csv) before `build`. It prints a short summary; the reports hold the rest.
Exit status 1 when the workbook has an error.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.plant_input.sheets import read_folder, SheetError  # noqa: E402
from src.plant_input.workflow import check_workbook, draft_folder, build_folder  # noqa: E402
from src.plant_input.generate import DEFAULT_MAX_PATHS  # noqa: E402


def show(issues, limit=40):
    for i in issues[:limit]:
        where = f"{i['sheet']}.csv" + (f" row {i['row']}" if i["row"] else "") if i["sheet"] else "workbook"
        print(f"  {i['level'].upper():7} {where}: {i['message']}")
    if len(issues) > limit:
        print(f"  ... and {len(issues) - limit} more")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("command", choices=("check", "draft", "build"))
    ap.add_argument("folder", type=Path)
    ap.add_argument("--max-paths", type=int, default=DEFAULT_MAX_PATHS)
    ap.add_argument("--db", type=Path)
    ap.add_argument("--overwrite", action="store_true")
    a = ap.parse_args()
    if a.max_paths < 1:      # review finding F18; the API allows 1-500
        print("--max-paths must be 1 or more")
        return 1
    if not a.folder.is_dir():
        print(f"No such folder: {a.folder}")
        return 1
    try:
        if a.command == "check":
            wb = read_folder(a.folder)
            stage = "build" if ("asset_profiles" in wb or "paths" in wb) else "draft"
            out = check_workbook(wb, stage)
            print(f"check ({'all seven sheets' if stage == 'build' else 'the map sheets'}): "
                  f"{out['errors']} errors, {out['warnings']} warnings")
            show(out["issues"])
            return 0 if out["ok"] else 1
        if a.command == "draft":
            out = draft_folder(a.folder, max_paths=a.max_paths)
            if not out["ok"]:
                print("draft refused: the map sheets have errors")
                show(out["issues"])
                return 1
            n_paths = len({r["path"] for r in out["paths"]})
            print(f"draft: {n_paths} paths ({out['report']['paths']['how']}); "
                  f"{len(out['asset_profiles'])} profile drafts")
            for note in out["report"]["profiles"]:
                print(f"  note: {note}")
            print("  wrote paths.draft.csv, asset_profiles.draft.csv, draft-report.json. Edit them and save as "
                  "paths.csv and asset_profiles.csv.")
            show(out["issues"])
            return 0
        out = build_folder(a.folder, db_path=a.db, overwrite=a.overwrite)
        if not out["ok"]:
            print("build refused" + (f": {out['refused']}" if out.get("refused") else ": the workbook has errors"))
            show(out["issues"])
            return 1
        c = out["report"]["counts"]
        print(f"build: {out['db']}")
        print(f"  {c['assets']} assets in {c['zones']} zones, {c['connections']} connections, {c['paths']} paths, "
              f"{c['candidates']} decoy candidates; {len(out['report']['defaults'])} defaults used; "
              f"{len(out['report']['warnings'])} warnings (build-report.json)")
        drafted = out["report"]["profiles_as_drafted"]
        if drafted:
            print(f"  {len(drafted)} profiles are word for word the drafts, which are the testbed's own texts; "
                  "for a real plant, replace them with its own (listed in build-report.json)")
        if out["report"].get("review_carried"):
            rc = out["report"]["review_carried"]
            print(f"  Screen 3 answers kept for {len(rc['kept'])} cards, reopened for {len(rc['reopened'])}")
        return 0
    except SheetError as e:
        print(f"Cannot read the workbook: {e}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
