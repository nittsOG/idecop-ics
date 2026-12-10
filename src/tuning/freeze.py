"""
The tuning study's freeze manifest, data/freeze/tuning-manifest.json (D51 item 14 (h);
03-tuning-study.md §11). Batch B2b.

The manifest holds the SHA-256 of every file the study's runs read: its code,
plan.json, the attack catalogue, every frozen Phase D file it imports or reads,
and, as they come to exist, the networks, the packets, Stage 2's paths and
candidates.csv. Entries are only ever added: once a path is recorded its hash
never changes, and an attempt to record a different hash for it is refused.
Phase D's own manifest (data/freeze/manifest.json) is never written here.
"""
from __future__ import annotations

import hashlib
import json
import subprocess
from datetime import datetime, timezone
from pathlib import Path

from . import REPO

MANIFEST = REPO / "data" / "freeze" / "tuning-manifest.json"
PHASE_D_MANIFEST = REPO / "data" / "freeze" / "manifest.json"

# The study's code (B2a and B2b) and the plan.
STUDY_CODE = [
    "src/tuning/__init__.py", "src/tuning/generator.py", "src/tuning/routes.py", "src/tuning/profiles.py",
    "src/tuning/export.py", "src/tuning/measures.py", "src/tuning/stage2.py", "src/tuning/freeze.py",
    "src/tuning/runio.py",
    "scripts/tuning_packets.py", "scripts/tuning_stage2.py", "scripts/tuning_score.py",
    "scripts/tuning_validate.py", "scripts/tuning_run.py", "scripts/tuning_freeze.py",
    "scripts/tuning_selftest.py", "scripts/tuning_study_selftest.py",
    "data/tuning/plan.json", "docs/03-attack-catalogue.md",
]
# Phase D's frozen files the study imports or reads, every one in Phase D's own
# manifest (scripts/evaluate.py and src/optimizer/milp.py are read by the
# self-test, which checks the measures against Phase D's code).
PHASE_D_READ = [
    "requirements.lock", "data/schema.sql", "data/seed.sql", "data/review/plausibility_review.csv",
    "src/optimizer/__init__.py", "src/optimizer/baselines.py", "src/optimizer/metrics.py",
    "src/optimizer/milp.py", "src/evaluation/__init__.py", "src/evaluation/holdout.py",
    "src/evaluation/simulation.py", "src/evaluation/comparators.py", "src/graph_model/__init__.py",
    "src/plausibility/__init__.py", "src/plausibility/prompt.py", "scripts/evaluate.py",
]
# Read by the study but not in Phase D's manifest: Phase D's manifest itself, and
# D42's Ollama client, which the laptop scorer uses for its preflight.
OTHER_READ = ["data/freeze/manifest.json", "src/explain/ollama.py"]


class FreezeError(SystemExit):
    pass


def sha256(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def git_commit() -> str:
    try:
        return subprocess.run(["git", "rev-parse", "HEAD"], cwd=REPO, capture_output=True, text=True,
                              check=True).stdout.strip()
    except Exception:
        return "unknown"


def now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def load(manifest: Path = MANIFEST) -> dict:
    if not manifest.exists():
        raise FreezeError(f"No study manifest at {manifest.relative_to(REPO)}. The study's code is frozen in "
                          "batch B2b (scripts/tuning_freeze.py write); nothing runs before that.")
    return json.loads(manifest.read_text(encoding="utf-8"))


def save(m: dict, manifest: Path = MANIFEST) -> None:
    manifest.parent.mkdir(parents=True, exist_ok=True)
    manifest.write_text(json.dumps(m, indent=1, sort_keys=False) + "\n", encoding="utf-8", newline="\n")


def write(stage: str, files: list[str], root: Path = REPO, manifest: Path = MANIFEST) -> dict:
    """The first freeze. Refuses if a manifest already exists."""
    if manifest.exists():
        raise FreezeError(f"REFUSED: {manifest.name} exists. Entries are only added (`add`), never rewritten.")
    missing = [f for f in files if not (root / f).exists()]
    if missing:
        raise FreezeError("REFUSED: these files do not exist: " + ", ".join(missing))
    m = {"study": "iDECOP-ICS tuning study (D51, D52)",
         "note": ("Entries are only ever added. Every run of scripts/tuning_run.py refuses to start if any file "
                  "below differs. Phase D's manifest (data/freeze/manifest.json) is separate and unchanged."),
         "files": {f: sha256(root / f) for f in files},
         "history": [{"stage": stage, "at": now(), "commit": git_commit(), "added": list(files)}]}
    save(m, manifest)
    return m


def add(stage: str, files: list[str], root: Path = REPO, manifest: Path = MANIFEST) -> dict:
    """Add files. A file already recorded with the same hash is left as it is;
    with a different hash, the whole call is refused and nothing is written."""
    m = load(manifest)
    problems = check(m, root)
    if problems:
        raise FreezeError("REFUSED: the manifest no longer matches: " + "; ".join(problems))
    new, same, changed = {}, [], []
    for f in files:
        p = root / f
        if not p.exists():
            raise FreezeError(f"REFUSED: {f} does not exist")
        h = sha256(p)
        if f in m["files"]:
            (same if m["files"][f] == h else changed).append(f)
        else:
            new[f] = h
    if changed:
        raise FreezeError("REFUSED: already frozen with another hash: " + ", ".join(changed))
    if not new:
        return m
    m["files"].update(new)
    m["history"].append({"stage": stage, "at": now(), "commit": git_commit(), "added": sorted(new)})
    save(m, manifest)
    return m


def check(m: dict | None = None, root: Path = REPO, manifest: Path = MANIFEST) -> list[str]:
    """Problems found: missing or changed files, and Phase D's manifest broken."""
    m = load(manifest) if m is None else m
    out = []
    for f, h in sorted(m["files"].items()):
        p = root / f
        if not p.exists():
            out.append(f"missing {f}")
        elif sha256(p) != h:
            out.append(f"changed {f}")
    pd = root / "data" / "freeze" / "manifest.json"
    if pd.exists():
        for f, h in json.loads(pd.read_text(encoding="utf-8"))["files"].items():
            if not (root / f).exists() or sha256(root / f) != h:
                out.append(f"Phase D frozen file changed: {f}")
    return out


def manifest_sha256(manifest: Path = MANIFEST) -> str:
    return sha256(manifest)
