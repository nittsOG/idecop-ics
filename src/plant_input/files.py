"""
A plant's files, for the Files tab of the Plant input screen (the user's request of
12 December 2026: "show or extract all or selected files in their respective location").

Everything a plant has lives in its own folder, data/plants/<plant>/: the sheets, the
built database, the reports, a review export and the AI runs exported to files. This
module lists them, by kind, packs a chosen few into one zip for the browser, and opens
the folder in the computer's file window. It reads only inside that one folder: a file
is served only if it is in the folder's own listing, so no request can name a path
outside it. It never deletes or changes a file.
"""
from __future__ import annotations

import io
import os
import platform
import shutil
import subprocess
import zipfile
from datetime import datetime, timezone
from pathlib import Path

from .sheets import SHEETS

MAX_FILES = 1000

GROUPS = [
    ("sheets", "Plant sheets (what you entered)"),
    ("drafts", "Drafts to read and edit"),
    ("database", "Built database"),
    ("reports", "Build and draft reports"),
    ("review", "Plausibility Review export"),
    ("ai-runs", "AI runs exported to files"),
    ("other", "Other files"),
]


def _group(rel: Path) -> str:
    name = rel.name
    if rel.parts[0] == "ai-runs":
        return "ai-runs"
    if len(rel.parts) == 1:
        if name.endswith(".draft.csv"):
            return "drafts"
        if name.endswith(".csv") and name[:-4] in SHEETS:
            return "sheets"
        if name in ("plant.db", "plant.previous.db"):
            return "database"
        if name in ("build-report.json", "draft-report.json"):
            return "reports"
        if name == "review.csv":
            return "review"
    return "other"


def list_files(folder: Path) -> list[dict]:
    """Every file in the plant's folder, sorted by kind and then by path. A link, and
    anything that resolves outside the folder, is left out."""
    root = folder.resolve()
    out = []
    for p in sorted(folder.rglob("*")):
        if len(out) >= MAX_FILES:
            break
        if p.is_symlink() or not p.is_file():
            continue
        try:
            real = p.resolve()
            rel = real.relative_to(root)
        except (OSError, ValueError):
            continue
        st = real.stat()
        out.append({"path": rel.as_posix(), "name": rel.name, "group": _group(rel), "size": st.st_size,
                    "modified": datetime.fromtimestamp(st.st_mtime, timezone.utc).isoformat(timespec="seconds"),
                    "location": str(real)})
    order = {k: i for i, (k, _) in enumerate(GROUPS)}
    out.sort(key=lambda f: (order[f["group"]], f["path"]))
    return out


def grouped(files: list[dict]) -> list[dict]:
    return [{"key": k, "label": label, "files": [f for f in files if f["group"] == k]}
            for k, label in GROUPS if any(f["group"] == k for f in files)]


def resolve(folder: Path, rel: str) -> Path:
    """A file named by its path inside the folder, only if the listing has it."""
    known = {f["path"]: f for f in list_files(folder)}
    if rel not in known:
        raise LookupError(f"{rel} is not one of this plant's files.")
    return Path(known[rel]["location"])


def zip_files(folder: Path, rels: list[str]) -> bytes:
    """The chosen files in one zip, each at its path inside the plant's folder."""
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        for rel in rels:
            z.write(resolve(folder, rel), arcname=f"{folder.name}/{rel}")
    return buf.getvalue()


def _opener(target: Path, select: bool) -> list[str] | str | None:
    system = platform.system()
    if system == "Windows":
        # explorer /select,"C:\...\file" opens the folder with the file highlighted.
        return f'explorer /select,"{target}"' if select else f'explorer "{target}"'
    if system == "Darwin":
        return ["open", "-R", str(target)] if select else ["open", str(target)]
    tool = shutil.which("xdg-open")
    if tool and (os.environ.get("DISPLAY") or os.environ.get("WAYLAND_DISPLAY")):
        return [tool, str(target.parent if select else target)]
    return None


def reveal(target: Path, select: bool, run=subprocess.Popen) -> bool:
    """Open the computer's file window at the folder (with the file chosen where the
    system allows). False when this computer has no file window to open."""
    cmd = _opener(target, select)
    if cmd is None:
        return False
    try:
        run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except OSError:
        return False
    return True
