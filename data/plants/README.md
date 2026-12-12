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
5. **Build**, then **Load this plant**. Check that the top bar says "Loaded: <name>" (a restart of the backend returns it to the demo plant, the testbed), then review every card in the Plausibility Review and run the Dashboard.
6. The **Files** tab lists every file in the plant's folder by kind, with where it is on disk. Tick some or all to
   download them (several come as one zip), **Show in folder** opens File Explorer at a file, and the plant's AI runs
   can be written to files in `ai-runs/`, all or the ones you tick.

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

## AI suggestions (D56)

Once a plant is built and loaded, the Plausibility Review's **Generate suggestions** asks an AI model to pre-fill
every open card with suggested answers. Every card still needs your action: check it and **Confirm**, or, on a card
you can't judge yourself, press **Accept AI answer** (D57). An accepted card holds the AI's four answers and its
reasoning as the reason, and is marked as accepted from the AI, not checked by an expert, on the card, on the
Dashboard and in `review.csv` (columns `accepted_from_ai` and `accepted_at`). One card at a time; writing your own
reason later makes it yours. The model is the one the active
profile on the **AI profiles** screen names; `docs/04-setup-guide.md` §10 sets up the free recommended one. Runs are
kept in the plant's own `plant.db`, and **Export to file** (optional) writes one to `ai-runs/` in the plant's folder, which git ignores.

On an `example-*` plant (dummy data) Generate runs without asking. On any other plant it asks you to tick a box on
every run, because of the following.

> **Before you use an AI model on a real plant's data**
>
> When you press Generate, the backend sends each card's facts to the model the active profile names: asset names
> and types, zones, connections, every attack path through the asset, and the plant facts. Together these are a map
> of the plant for an attacker (`docs/04-deployment-requirements.md` §6). Testing on dummy data needs no care. A real
> plant does.
>
> 1. **Prefer a model on your own hardware.** A local server (Ollama, LM Studio or vLLM) on a machine inside the
>    plant's perimeter sends nothing outside. Set `IDECOP_AI_ONPREM_ONLY=1` before starting the backend and it
>    refuses every other profile. A server counts as on-premises only at a private address, or when listed in
>    `IDECOP_AI_ONPREM_HOSTS` where the backend starts; marking a cloud service on-premises on the screen does not
>    make it one. Open-weight models make this possible: `gpt-oss-120b`, the model recommended for
>    testing, runs on one 80 GB GPU; smaller models fit smaller machines but judge less well.
> 2. **If you must use a cloud service, read its current terms first**, for the plan you will actually use, because
>    free and paid plans differ:
>    - Does it **train** on what you send? Some free tiers do (on 11 December 2026, Gemini's free tier and
>      Mistral's Experiment plan).
>    - Can **people read** it? Gemini's free tier allows human review.
>    - How long is it **kept**, and can that be switched off (for example Groq's Zero Data Retention)?
>    - Where are the **servers**, and is there a **data processing agreement** that your organisation can sign?
> 3. **Never use a free tier that trains on inputs or allows human review for a real plant.**
> 4. **Get approval.** The plant's security owner decides, under the site's own policy (IEC 62443 or its
>    equivalent), whether this data may leave the site, and to whom.
> 5. **Terms change.** Check them again before each new use. Each run records the profile and the address it used,
>    so you can show afterwards where the data went.
> 6. **The AI never decides on its own.** Whatever model you choose, a person acts on every card, and only those
>    cards reach the optimiser (D26). A card accepted from the AI (D57) was confirmed by a person who did not check
>    it, and says so everywhere. On a real plant, have someone who knows the plant check those cards before decoys
>    are deployed.
>
> **Which model to use is the plant owner's decision** (the user's position, 12 December 2026). The prototype was
> built and tested without hardware for a large local model, so it offers several model APIs, free, paid or local,
> through profiles. A plant owner can usually arrange that hardware: Generate is not a daily job but a few runs,
> when decoys are first placed and again after the network changes, so a capable model on the plant's own (or
> rented, on-site) hardware for those runs is practical. Whichever model the owner chooses, the points above apply.

The sources for these statements are in `docs/04-ai-suggestions-proposal.md` §5 (`docs/sources.md` #1118–#1135).

## The plant facts: five questions

Answer each in one or two sentences, one fact per row of `plant_facts.csv`, stating how the plant is (no judgement about decoys):

1. Who works when? Shifts for operators and engineers, and when vendors connect.
2. Does the plant scan its own network, or is monitoring passive?
3. How does remote access work, and who uses it?
4. Which scheduled jobs reach the control network (backups, updates, time sync, historian collection)?
5. Anything else an attacker's traffic would have to blend in with.
