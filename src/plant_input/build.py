"""
build — a checked plant as a new database in the testbed's schema (§6), its
build report, and the criticality that reads the plant's own conduits (§7 (a)).
"""
from __future__ import annotations

import hashlib
import json
import sqlite3
from pathlib import Path

from . import REPO, SCHEMA_PATH, TESTBED_DB
from .checks import Plant
from .rules import sl_t_text

PROTECTED = (TESTBED_DB.resolve(), (REPO / "data" / "review").resolve(), (REPO / "data" / "freeze").resolve())


class BuildRefused(RuntimeError):
    pass


def _guard(db_path: Path) -> Path:
    p = Path(db_path).resolve()
    for prot in PROTECTED:
        if p == prot or prot in p.parents:
            raise BuildRefused(f"refusing to write {p}: the testbed's database, data/review/ and data/freeze/ are "
                               "never written by the plant importer (D55)")
    if p.suffix != ".db":
        raise BuildRefused(f"refusing to write {p}: a plant database ends in .db")
    return p


def build_db(plant: Plant, db_path: Path, overwrite: bool = False) -> Path:
    """Write the plant into a new database built from data/schema.sql. Row order
    follows the workbook, so asset_ids follow assets.csv (greedy's tie-break)."""
    p = _guard(db_path)
    if p.exists():
        if not overwrite:
            raise BuildRefused(f"{p} exists; build again with overwrite to replace it")
        p.unlink()
    p.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(p)
    try:
        conn.executescript(SCHEMA_PATH.read_text(encoding="utf-8"))
        for z in plant.zones:
            conn.execute("INSERT INTO zones (name, purdue_level, sl_t_vector) VALUES (?, ?, ?)",
                         (z["name"], z["purdue_level"], sl_t_text(z["sl_t"])))
        zid = {r[1]: r[0] for r in conn.execute("SELECT zone_id, name FROM zones")}
        for a in plant.assets:
            conn.execute("INSERT INTO assets (name, zone_id, purdue_level, asset_type, is_physical, process_share) "
                         "VALUES (?, ?, ?, ?, ?, ?)",
                         (a["name"], zid[a["zone"]], a["purdue_level"], a["db_type"], a["is_physical"],
                          a["process_share"]))
        aid = {r[1]: r[0] for r in conn.execute("SELECT asset_id, name FROM assets")}
        for path in plant.paths:
            cur = conn.execute("INSERT INTO attack_paths (name, description, target_asset_id) VALUES (?, ?, ?)",
                               (path["name"], path["description"], aid[path["target"]]))
            for k, s in enumerate(path["steps"], start=1):
                conn.execute("INSERT INTO attack_path_steps (path_id, step_order, asset_id, tactic, technique_id, "
                             "technique_name) VALUES (?, ?, ?, ?, ?, ?)",
                             (cur.lastrowid, k, aid[s["asset"]], s["tactic"], s["technique_id"], s["technique_name"]))
        for a in plant.assets:
            if a["detectability"] is not None:
                conn.execute("INSERT INTO candidate_locations (asset_id, detectability_risk, blind_first) "
                             "VALUES (?, ?, 0)", (aid[a["name"]], a["detectability"]))
        for cd in plant.conduits:
            conn.execute("INSERT INTO conduits (zone_a_id, zone_b_id, description) VALUES (?, ?, ?)",
                         (zid[cd["zone_a"]], zid[cd["zone_b"]], cd["description"]))
        for e in plant.edges:
            conn.execute("INSERT INTO edges (source_asset_id, target_asset_id, protocol, weight) VALUES (?, ?, ?, ?)",
                         (aid[e["from"]], aid[e["to"]], e["protocol"], e["weight"]))
        for f in plant.facts:
            conn.execute("INSERT INTO plant_facts (text) VALUES (?)", (f,))
        for a in plant.assets[1:]:
            pr = plant.profiles[a["name"]]
            conn.execute("INSERT INTO asset_profiles (asset_id, role, runs, routine_activity) VALUES (?, ?, ?, ?)",
                         (aid[a["name"]], pr["role"], pr["runs"], pr["routine_activity"]))
        conn.commit()
    except Exception:
        conn.close()
        p.unlink(missing_ok=True)
        raise
    conn.close()
    return p


def report(plant: Plant, issues, sheet_hashes: dict, extra: dict | None = None) -> dict:
    """The build report (§6): sheet hashes, every default, each candidate's
    detectability with its factors, and every warning. No timestamp, so the
    same workbook always gives the same report."""
    return {
        "spec": "docs/04-plant-data-input.md (D55)",
        "schema_sha256": hashlib.sha256(SCHEMA_PATH.read_bytes()).hexdigest(),
        "sheets_sha256": dict(sorted(sheet_hashes.items())),
        "counts": {"zones": len(plant.zones), "conduits": len(plant.conduits), "assets": len(plant.assets) - 1,
                   "connections": len(plant.edges), "plant_facts": len(plant.facts), "paths": len(plant.paths),
                   "candidates": sum(1 for a in plant.assets if a["detectability"] is not None)},
        "defaults": plant.defaults,
        "exposed": [a["name"] for a in plant.assets if a["exposed"]],
        "detectability": [{"asset": a["name"], "risk": a["detectability"], "source": a["det_source"],
                           "factors": a["det_factors"]} for a in plant.assets if a["detectability"] is not None],
        "not_candidates": [a["name"] for a in plant.assets[1:] if a["detectability"] is None],
        "warnings": [i.text() for i in issues if i.level == "warning"],
        **(extra or {}),
    }


def write_report(rep: dict, path: Path) -> Path:
    path = Path(path)
    path.write_text(json.dumps(rep, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return path


def plant_criticality(g, db_path: Path, w1: float = 0.25, w2: float = 0.25, w3: float = 0.25, w4: float = 0.25):
    """Crit(v) as the frozen compute_criticality defines it (D33, A40), but with
    ConduitSL read from `db_path`'s conduits. The frozen function reads the
    testbed database's conduits whatever graph it is given (§7 (a); the B2a
    thread's note), which on a plant with other zone names gives every asset a
    ConduitSL of 0. The self-test checks this equals compute_criticality exactly
    on the testbed."""
    from src.graph_model import compute_centrality, load_conduit_sl, sl_of, damage_of
    central = compute_centrality(g)
    conduit_sl = load_conduit_sl(g, Path(db_path))
    result = {}
    for n, data in g.nodes(data=True):
        sl = sl_of(data)
        damage = damage_of(data)
        cv = central.get(n, 0.0)
        csl = conduit_sl.get(n, 0.0)
        crit = w1 * sl + w2 * cv + w3 * damage + w4 * csl
        result[n] = {"name": data["name"], "sl": sl, "central": cv, "damage": damage,
                     "conduit_sl": csl, "criticality": crit}
    return result


KEEP_OUT = {"asset_id", "detectability_risk", "blind_first"}


def carry_review(old_db: Path, new_db: Path) -> dict:
    """After a rebuild: copy each card's Screen 3 record (answers, reasons, AI
    suggestion, confirmation) from the previous database, by asset name, when the
    card's facts are unchanged: the same context hash (D30; src/plausibility/
    prompt.py), the rule scripts/review_io.py's restore applies. Cards whose
    facts changed are left open, to be reviewed again."""
    from src.plausibility.prompt import asset_context, context_hash
    old, new = sqlite3.connect(old_db), sqlite3.connect(new_db)
    try:
        cols = [r[1] for r in new.execute("PRAGMA table_info(candidate_locations)") if r[1] not in KEEP_OUT]
        old_ids = {n: i for i, n in old.execute("SELECT asset_id, name FROM assets")}
        new_ids = {n: i for i, n in new.execute("SELECT asset_id, name FROM assets")}
        reviewed = {r[0] for r in old.execute("SELECT asset_id FROM candidate_locations WHERE human_confirmed = 1 "
                                              "OR ai_model IS NOT NULL OR blind_confirmed_at IS NOT NULL")}
        kept, reopened = [], []
        for name, oid in old_ids.items():
            if oid not in reviewed:
                continue
            nid = new_ids.get(name)
            if nid is None or not new.execute("SELECT 1 FROM candidate_locations WHERE asset_id = ?", (nid,)).fetchone():
                reopened.append(name)
                continue
            if context_hash(asset_context(old, oid)) != context_hash(asset_context(new, nid)):
                reopened.append(name)
                continue
            vals = old.execute(f"SELECT {', '.join(cols)} FROM candidate_locations WHERE asset_id = ?", (oid,)).fetchone()
            new.execute(f"UPDATE candidate_locations SET {', '.join(c + ' = ?' for c in cols)} WHERE asset_id = ?",
                        (*vals, nid))
            kept.append(name)
        new.commit()
        return {"kept": sorted(kept), "reopened": sorted(reopened)}
    finally:
        old.close()
        new.close()
