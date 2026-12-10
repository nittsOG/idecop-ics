"""
Exports: a network as a database in the testbed's own format, as a JSON record,
and as a scoring packet (03-tuning-study.md §5, plan §4).

The database is built from data/schema.sql with the seed's zones, conduits,
SL-T vectors and plant facts, so Phase D's loaders (src/graph_model) and the
plausibility prompt (src/plausibility/prompt.py) read it unchanged. Every row
of candidate_locations starts unscored and outside L, as in the seed: nothing
here writes a Filter 1 answer.
"""
from __future__ import annotations

import hashlib
import json
import sqlite3
from pathlib import Path

from . import SCHEMA_PATH
from .profiles import PLANT_FACTS, profiles

# Zones and conduits exactly as data/seed.sql records them (the self-test checks
# them against the testbed database).
ZONES = (("External", "—", None), ("OT DMZ", "3.5", "[3,3,3,2,3,2,1]"),
         ("Supervisory", "3", "[3,4,3,2,3,2,3]"), ("Control", "1-2", "[4,4,4,2,3,3,4]"), ("Process", "—", None))
CONDUITS = (
    ("External", "OT DMZ", "Firewall rules"),
    ("OT DMZ", "Supervisory", "DMZ→Supervisory rules"),
    ("Supervisory", "Control", "Supervisory→Control rules — the critical boundary"),
    ("OT DMZ", "Control", "OT DMZ→Control: RTU vendor IEC-104 maintenance sessions and the Backup Control Switch "
                          "failover route (D33, A38)"),
)


def canonical(obj) -> bytes:
    return json.dumps(obj, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode("utf-8")


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def sha256_file(path) -> str:
    return sha256_bytes(Path(path).read_bytes())


def record(net) -> dict:
    """The network as one JSON-serialisable record (one line of networks.jsonl)."""
    keys = ("k", "counts", "machines", "edges", "exposed", "paths", "paths_wanted", "shortfall",
            "routes_fitting", "route_order", "placements_available")
    rec = {k: net[k] for k in keys if k in net}
    rec["edges"] = [list(e) for e in net["edges"]]
    rec["profiles"] = {str(a): p for a, p in profiles(net).items()}
    rec["plant_facts"] = list(PLANT_FACTS)
    return rec


def network_hash(net) -> str:
    return sha256_bytes(canonical(record(net)))


def to_sqlite(net, db_path, paths=None) -> Path:
    """Write the network to a new database at db_path (which must not exist).
    `paths` defaults to the network's own paths; the testbed self-test passes
    P1-P5 instead."""
    db_path = Path(db_path)
    if db_path.exists():
        raise FileExistsError(db_path)
    paths = net["paths"] if paths is None else paths
    conn = sqlite3.connect(db_path)
    conn.executescript(SCHEMA_PATH.read_text(encoding="utf-8"))
    zid = {}
    for name, purdue, vec in ZONES:
        cur = conn.execute("INSERT INTO zones (name, purdue_level, sl_t_vector) VALUES (?, ?, ?)", (name, purdue, vec))
        zid[name] = cur.lastrowid
    for a, b, desc in CONDUITS:
        conn.execute("INSERT INTO conduits (zone_a_id, zone_b_id, description) VALUES (?, ?, ?)", (zid[a], zid[b], desc))
    for m in net["machines"]:
        conn.execute("INSERT INTO assets (asset_id, name, zone_id, purdue_level, asset_type, is_physical, "
                     "process_share) VALUES (?, ?, ?, ?, ?, 1, ?)",
                     (m["asset_id"], m["name"], zid[m["zone"]], m["purdue_level"], m["asset_type"], m["process_share"]))
    for a, b, proto in net["edges"]:
        conn.execute("INSERT INTO edges (source_asset_id, target_asset_id, protocol, weight) VALUES (?, ?, ?, 1.0)",
                     (a, b, proto))
    for t in PLANT_FACTS:
        conn.execute("INSERT INTO plant_facts (text) VALUES (?)", (t,))
    for a, p in profiles(net).items():
        conn.execute("INSERT INTO asset_profiles (asset_id, role, runs, routine_activity) VALUES (?, ?, ?, ?)",
                     (a, p["role"], p["runs"], p["routine_activity"]))
    for m in net["machines"]:
        if m["type"] != "Attacker":
            conn.execute("INSERT INTO candidate_locations (asset_id, detectability_risk) VALUES (?, ?)",
                         (m["asset_id"], m["detectability"]))
    for p in paths:
        cur = conn.execute("INSERT INTO attack_paths (name, description, target_asset_id) VALUES (?, ?, ?)",
                           (p["name"], p["description"], p["target"]))
        for i, s in enumerate(p["steps"], 1):
            conn.execute("INSERT INTO attack_path_steps (path_id, step_order, asset_id, tactic, technique_id, "
                         "technique_name) VALUES (?, ?, ?, ?, ?, ?)",
                         (cur.lastrowid, i, s["asset_id"], s["tactic"], s["technique_id"], s["technique_name"]))
    conn.commit()
    conn.close()
    return db_path


def packet(net, db_path) -> dict:
    """The scoring packet for one network: what the scorer sees, card by card.
    Each card's context is built by src/plausibility/prompt.py's asset_context
    from the network's database, exactly as for the testbed, and carries its
    context_sha256 and the user prompt text."""
    from src.plausibility import prompt as pp
    conn = sqlite3.connect(db_path)
    try:
        cards = []
        for asset_id in pp.assets_to_score(conn):
            ctx = pp.asset_context(conn, asset_id)
            cards.append({"asset_id": asset_id, "name": ctx["name"], "context": ctx,
                          "context_sha256": pp.context_hash(ctx), "n_paths": len(ctx["paths"])})
    finally:
        conn.close()
    return {"network": net["k"], "network_sha256": network_hash(net),
            "system_prompt_sha256": sha256_bytes(pp.SYSTEM_PROMPT.encode("utf-8")),
            "n_cards": len(cards), "cards": cards}
