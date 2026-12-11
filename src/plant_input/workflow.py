"""
workflow — check, draft and build, on a workbook (the screen's JSON) or on a
plant folder (the CSV sheets). The script and the API both call these, so the
CSV route and the screen route run the same code (specification §6, §12).
"""
from __future__ import annotations

import hashlib
import re
from pathlib import Path

from . import PLANTS_DIR
from .build import build_db, report, write_report, carry_review, BuildRefused, _guard
from .checks import analyse, issues_json
from .generate import draft_profiles, generate_paths, DEFAULT_MAX_PATHS, PATH_SEED
from .sheets import read_folder, write_sheet, to_csv, columns, rows, SHEETS

NAME = re.compile(r"^[A-Za-z0-9][A-Za-z0-9-]{0,63}$")


def plant_folder(name: str) -> Path:
    """data/plants/<name>, for a name of letters, digits and hyphens only, so
    that no request can reach outside data/plants/ (§12)."""
    if not NAME.match(name or ""):
        raise ValueError("a plant name is letters, digits and hyphens only (up to 64), starting with a letter or digit")
    return PLANTS_DIR / name


def check_workbook(wb: dict, stage: str = "build") -> dict:
    issues, plant = analyse(wb, stage)
    return {"ok": plant is not None, "stage": stage, "issues": issues_json(issues),
            "errors": sum(1 for i in issues if i.level == "error"),
            "warnings": sum(1 for i in issues if i.level == "warning")}


def draft_workbook(wb: dict, max_paths: int = DEFAULT_MAX_PATHS) -> dict:
    """§4.7 and §4.8 on a workbook whose map sheets pass the checks."""
    issues, plant = analyse(wb, "draft")
    if plant is None:
        return {"ok": False, "issues": issues_json(issues)}
    paths = generate_paths(plant, max_paths=max_paths)
    profs = draft_profiles(plant)
    return {"ok": True, "issues": issues_json(issues), "paths": paths["rows"], "asset_profiles": profs["rows"],
            "report": {"paths": {k: v for k, v in paths.items() if k != "rows"}, "profiles": profs["notes"]}}


def _hashes(wb: dict) -> dict:
    if wb.get("_sha256"):
        return wb["_sha256"]
    return {f"{s}.csv": hashlib.sha256(to_csv(s, rows(wb, s)).encode("utf-8")).hexdigest() for s in SHEETS if s in wb}


def profiles_as_drafted(plant) -> list[str]:
    """§4.8: the assets whose profile is still word for word the draft. Listed
    in the build report, not warned: the drafts come from the testbed's own
    texts, so on the testbed every profile equals its draft by construction."""
    drafts = {r["name"]: r for r in draft_profiles(plant)["rows"]}
    out = []
    for name, p in plant.profiles.items():
        d = drafts.get(name)
        if d and all(d.get(k) and (p.get(k) or "").strip() == d[k].strip() for k in ("role", "runs", "routine_activity")):
            out.append(name)
    return out


def build_workbook(wb: dict, db_path: Path, overwrite: bool = False) -> dict:
    """Build; when it replaces an earlier build, the earlier one is kept as
    <name>.previous.db and its Screen 3 answers are carried over for every card
    whose facts did not change (§12)."""
    import shutil
    issues, plant = analyse(wb, "build")
    if plant is None:
        return {"ok": False, "issues": issues_json(issues)}
    db_path = Path(db_path)
    previous = None
    try:
        if db_path.exists() and overwrite:
            previous = db_path.with_name(db_path.stem + ".previous.db")
            _guard(previous)
            shutil.copyfile(db_path, previous)
        db = build_db(plant, db_path, overwrite=overwrite)
    except BuildRefused as e:
        return {"ok": False, "issues": issues_json(issues), "refused": str(e)}
    extra = {"profiles_as_drafted": profiles_as_drafted(plant)}
    if previous is not None:
        extra["review_carried"] = carry_review(previous, db)
        # D56: the AI run history moves with the plant; each card keeps its
        # suggestion's source when carry_review kept its answers.
        from src.ai_suggest.store import carry_history
        extra["ai_history_carried"] = carry_history(previous, db, extra["review_carried"]["kept"])
    rep = report(plant, issues, _hashes(wb), extra)
    return {"ok": True, "db": str(db), "issues": issues_json(issues), "report": rep}


# ---- the folder forms, for scripts/plant_import.py

def draft_folder(folder: Path, max_paths: int = DEFAULT_MAX_PATHS) -> dict:
    folder = Path(folder)
    out = draft_workbook(read_folder(folder), max_paths=max_paths)
    if out["ok"]:
        write_sheet(folder, "paths", out["paths"], name="paths.draft.csv", header=columns("paths") + ["route"])
        write_sheet(folder, "asset_profiles", out["asset_profiles"], name="asset_profiles.draft.csv")
        write_report({"spec": "docs/04-plant-data-input.md (D55)", **out["report"]}, folder / "draft-report.json")
    return out


def build_folder(folder: Path, db_path: Path | None = None, overwrite: bool = False) -> dict:
    folder = Path(folder)
    db_path = Path(db_path) if db_path else folder / "plant.db"
    out = build_workbook(read_folder(folder), db_path, overwrite=overwrite)
    if out["ok"]:
        write_report(out["report"], folder / "build-report.json")
    return out


def save_workbook(name: str, obj: dict) -> Path:
    """The screen's workbook, saved as the plant folder's CSV sheets (§12)."""
    from .sheets import from_json
    folder = plant_folder(name)
    wb = from_json(obj)
    for sheet in SHEETS:
        if sheet in wb:
            write_sheet(folder, sheet, rows(wb, sheet))
    return folder


__all__ = ["plant_folder", "check_workbook", "draft_workbook", "build_workbook", "draft_folder", "build_folder",
           "save_workbook", "PATH_SEED", "DEFAULT_MAX_PATHS"]
