# Plant workbooks (D55)

Each folder here is one plant's workbook: seven CSV sheets that describe the plant to iDECOP-ICS.
The full rules are in `docs/04-plant-data-input.md`.

- `template/` — empty sheets with their headers, to copy for a new plant.
- `testbed/` — the testbed written as a workbook. Building it gives the same database as `data/seed.sql`
  (apart from the three blind-card flags, which a plant never has).
- `example-*/` — demonstration plants.

**A real plant's folder must never be committed.** Its sheets are a map of the plant for an attacker.
`.gitignore` keeps every other folder here, and every `plant.db`, out of the repository.

## Who fills in what

| Person | Sheets |
|---|---|
| OT engineer | `zones.csv` (zone kind and Purdue level), `assets.csv` (name, type, zone), then the profile drafts |
| Network administrator | `conduits.csv`, `connections.csv` (who talks to whom, the protocol, and any firewall rule that lets outside connections reach an asset past the DMZ) |
| Risk lead | the FR1–FR7 target levels in `zones.csv`, if the plant has an IEC 62443-3-2 assessment |
| Process engineer | `process_share` in `assets.csv`: each controller's share of the process |
| Operations manager | `plant_facts.csv` (the five questions below) |
| Security analyst | reviews the generated `paths.csv`, then the Screen 3 review |

**What may be left blank:** the FR values (the testbed's levels for that kind of zone), process shares (equal over the PLCs and RTUs), each asset's Purdue level (its zone's) and detectability (the rubric's rule). `build-report.json` records every value worked out this way. `is_physical` defaults to 1 and is for display only. Profiles and paths are drafted by the tool, but someone must read and edit them. A draft field is left blank where its template names a machine the asset lacks (for example a PLC that no HMI polls); the draft's notes list each one to write.

## Steps on the screen

1. Start the backend and the frontend (`docs/04-setup-guide.md` §4–§5) and click **Plant input**.
2. **New plant** (copies `template/`) or **Copy** (copies the open plant). Name it with letters, digits and hyphens.
3. On the **Map**: **Add zone**, select a zone and **Add asset**, then **Connect** and click two assets. Click anything to edit it in the side panel. Fix whatever the **Checks** list shows.
4. **Plant facts**, then **Asset profiles** → **Draft empty profiles** (edit them: the drafts describe the testbed's products), then **Attack paths** → **Generate paths** (review them).
5. **Build**, then **Use this plant in the other screens**. Check that the top bar says "Data: plant <name>" (a restart of the backend returns it to the testbed), then review every card in the Plausibility Review and run the Dashboard.

## Steps on the command line

1. Copy `template/` to a new folder named after the plant (letters, digits and hyphens).
2. Fill in `zones.csv`, `conduits.csv`, `assets.csv`, `connections.csv` and `plant_facts.csv`.
   In Excel, save each one as **CSV UTF-8 (Comma delimited)**.
3. `python scripts/plant_import.py check data/plants/<plant>`, and fix what it reports.
4. `python scripts/plant_import.py draft data/plants/<plant>`. Edit `asset_profiles.draft.csv` (the drafts describe
   the testbed's products, so replace them with your own) and review `paths.draft.csv`. Save them as
   `asset_profiles.csv` and `paths.csv`.
5. `python scripts/plant_import.py build data/plants/<plant>`. It writes `plant.db` and `build-report.json`, which lists
   every default used and every profile still word for word its draft. After a change, build again with `--overwrite`:
   the old database is kept as `plant.previous.db`, and Screen 3 answers carry over for every card whose facts did not change.
   An asset's id is one of those facts and follows the order of `assets.csv`, so add new assets at the end: one inserted
   above others reopens their cards.
6. Start the backend with `IDECOP_DB=data/plants/<plant>/plant.db` set (PowerShell: `$env:IDECOP_DB = "data/plants/<plant>/plant.db"`), or switch to the plant on the Plant input screen;
   review every card in the Plausibility Review, and keep the review with
   `python scripts/review_io.py export --db data/plants/<plant>/plant.db --out data/plants/<plant>/review.csv`.

Both routes edit the same sheets, so the screen and Excel can be used on one plant in turn.

## The plant facts: five questions

Answer each in one or two sentences, one fact per row of `plant_facts.csv`, stating how the plant is (no judgement about decoys):

1. Who works when? Shifts for operators and engineers, and when vendors connect.
2. Does the plant scan its own network, or is monitoring passive?
3. How does remote access work, and who uses it?
4. Which scheduled jobs reach the control network (backups, updates, time sync, historian collection)?
5. Anything else an attacker's traffic would have to blend in with.
