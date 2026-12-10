"""
plant_input — a plant's own data in, as a database in the testbed's schema
(D55; docs/04-plant-data-input.md).

A plant gives its data as a workbook: a folder of CSV sheets (sheets.py), or
the same sheets edited on the Plant input screen through the API. One set of
checks serves both (checks.py). The rules of the specification's §4 fill in
what the model can work out (rules.py, generate.py), and build.py writes a new
database that Phase D's loaders, the plausibility prompt, Screen 3 and the
Dashboard read exactly as they read the testbed's.

Nothing here changes a frozen file or computes an evaluation measure. It
imports from src/graph_model and src/tuning and changes neither. It never
writes data/deception_placement.db, data/seed.sql or anything under
data/review/.
"""
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
SCHEMA_PATH = REPO / "data" / "schema.sql"
PLANTS_DIR = REPO / "data" / "plants"
TESTBED_DB = REPO / "data" / "deception_placement.db"
