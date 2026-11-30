"""
tuning — the tuning study's generator, routes, profile templates and exports
(D51; docs/03-tuning-study.md §2-§5). Batch B2a.

Nothing in this package computes a measure: not F, not greedy, not any
evaluation measure (plan §9, D51 item 15). It builds networks, places the
catalogue's routes on them, writes the operating-profile texts and exports
them in the testbed's own database format, so that Phase D's frozen loaders and
the plausibility prompt read a generated network exactly as they read the
testbed.

Every value it uses is read from data/tuning/plan.json, the frozen plan, except
the texts copied from data/seed.sql (step templates, profile templates, plant
facts, protocols), which the self-test checks against the testbed database.
"""
import json
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
PLAN_PATH = REPO / "data" / "tuning" / "plan.json"
SCHEMA_PATH = REPO / "data" / "schema.sql"

with open(PLAN_PATH, encoding="utf-8") as _f:
    PLAN = json.load(_f)

# Machine types in the order of 03-tuning-study.md §2.1 and §2.4 (the Attacker first).
TYPES = ("Firewall", "Jump host", "Historian", "Engineering workstation", "HMI", "PLC", "RTU", "Backup switch")
assert tuple(PLAN["generator"]["machine_order"]) == ("Attacker",) + TYPES, "plan.json machine order changed"

# Route letters (03-tuning-study.md §3) to machine types.
LETTERS = {"F": "Firewall", "J": "Jump host", "Hs": "Historian", "W": "Engineering workstation",
           "H": "HMI", "P": "PLC", "R": "RTU"}
