# Plant workbooks (D55)

Each folder here is one plant's workbook: seven CSV sheets that describe the plant to iDECOP-ICS.
The full rules are in `docs/04-plant-data-input.md`.

- `template/` — empty sheets with their headers, to copy for a new plant.
- `testbed/` — the testbed written as a workbook. Building it gives the same database as `data/seed.sql`
  (apart from the three blind-card flags, which a plant never has).
- `example-*/` — demonstration plants.

**A real plant's folder must never be committed.** Its sheets are a map of the plant for an attacker.
`.gitignore` keeps every other folder here, and every `plant.db`, out of the repository.

## Steps

1. Copy `template/` to a new folder named after the plant (letters, digits and hyphens).
2. Fill in `zones.csv`, `conduits.csv`, `assets.csv`, `connections.csv` and `plant_facts.csv`.
   In Excel, save each one as **CSV UTF-8 (Comma delimited)**.
3. `python scripts/plant_import.py check data/plants/<plant>`, and fix what it reports.
4. `python scripts/plant_import.py draft data/plants/<plant>`. Edit `asset_profiles.draft.csv` (the drafts describe
   the testbed's products, so replace them with your own) and review `paths.draft.csv`. Save them as
   `asset_profiles.csv` and `paths.csv`.
5. `python scripts/plant_import.py build data/plants/<plant>`. It writes `plant.db` and `build-report.json`, which lists
   every default used.

Or do all of this on the **Plant input** screen, which edits the same sheets.

## The plant facts: five questions

Answer each in one or two sentences, one fact per row of `plant_facts.csv`, stating how the plant is (no judgement about decoys):

1. Who works when? Shifts for operators and engineers, and when vendors connect.
2. Does the plant scan its own network, or is monitoring passive?
3. How does remote access work, and who uses it?
4. Which scheduled jobs reach the control network (backups, updates, time sync, historian collection)?
5. Anything else an attacker's traffic would have to blend in with.
