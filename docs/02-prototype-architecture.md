# Prototype Architecture — Module Breakdown, API Contract, Screens

The last Phase B document. Pulls `02-data-model.md`, `02-optimization-formulation.md`, and `02-ai-role.md` together into something buildable — every module, every endpoint, every screen, and how the disconnected Colab piece rejoins the live system.

## 1. Module breakdown

```
/src
  /graph_model      builds G from SQLite; Central(v) and Crit(v); loads L and P. Run as a
                    script, it also writes the computed scores back (D13's note)
  /optimizer        metrics.py (the one shared score()), baselines.py (greedy, distorted
                    greedy, random, centrality), milp.py (OR-Tools CP-SAT)
  /plausibility     Filter 1's rules, the AI prompt, its parser and scoring loop (D26)
  /api              FastAPI app — the only thing the running system writes through
  /frontend         React (Vite): Screens 1 and 3. Screen 1 draws the network as plain SVG
  /ai_explain       not built (A6): Ollama client (Phi-4-mini) for /runs/{id}/explain   [D42: built as src/explain/, qwen3:4b; D43: qwen3:4b-q4_K_M]
/scripts
  run_comparison.py, sweep.py, structure_check.py    the evaluation scripts
  import_plausibility_scores.py   one-time import of the Colab notebook's CSV output
  review_io.py                    the committed record of the Filter 1 review (D26)
/notebooks
  plausibility_scoring.ipynb      Part B of 02-ai-role.md — lives outside /src entirely, never imported by it
```

*D55 (10 December 2026):* a new `/src/plant_input` reads a plant's workbook (seven CSV sheets under `data/plants/<plant>/`), checks it, fills in defaults and rules, generates paths and profile drafts, and builds the plant's database; `scripts/plant_import.py` runs it from the command line, with `scripts/plant_input_selftest.py` and `scripts/plant_input_browser_check.cjs` as its checks. The frontend gains `PlantInput.jsx` (the fourth screen) and `PlantGraph.jsx`, the graph that Screen 1 and the new screen share (`docs/04-plant-data-input.md`).

*D56 (11 December 2026):* a new `/src/ai_suggest` makes Screen 3's AI suggestions for any plant built by D55, through model profiles: `profiles.py` (the list in `data/ai/profiles.json`, ignored by git, started from the committed `data/ai/profiles.example.json`), `keys.py` (a key is looked up by name, in the environment or in `~/.idecop/secrets.env`, outside the repository, and never returned), `client.py` (one OpenAI-compatible adapter on the standard library, with retries and a Test), `schema.py` (the strict answer schema), `runner.py` (a background run that calls the frozen `src/plausibility/prompt.py` `run()` once per card) and `store.py` (three history tables in the plant's own database, and D26's rules for putting a run's answers on the cards). The frontend gains `AIProfiles.jsx` (the fifth screen) and `AIPanel.jsx` (on Screen 3). Its checks are `scripts/ai_suggest_selftest.py` and `scripts/ai_suggest_browser_check.cjs`, both against `scripts/ai_standin_server.py`, a stand-in model server (`docs/04-ai-suggestions-proposal.md`).

*Corrected by D28 to match the repository.* The Phase B list named `greedy.py`, `random_baseline.py` and `centrality.py`, which became `baselines.py` and `metrics.py`. It also gave the frontend Cytoscape.js, which the original brief listed as a candidate (§8) but which is not used. It omitted `/plausibility` and four scripts, and listed `/ai_explain` as if built.

**One rule worth stating plainly:** `/api` is the only module with write access to the database. *(D26: this holds for the running system. Four offline setup steps also write: the notebook import, `scripts/review_io.py restore`, the legacy SQL for historical reproduction (at commit `ebcaaa4` only, since D33), and `graph_model`'s `write_computed_scores` when run as a script. See D13's note. D55 adds a fifth: a plant's build, from the script or through the API's `POST /plants/{plant}/build`, writes a new database in that plant's own folder; it refuses the testbed's database, `data/review/` and `data/freeze/`.)* `graph_model` and `optimizer` are libraries the API calls, not services with their own persistence logic — this keeps every write auditable at one layer instead of scattered across modules, and it's the same principle already enforced structurally for the AI components in `02-ai-role.md` (neither `ai_explain` nor the Colab notebook can write to a table that matters without going through a confirmed, API-mediated step).

## 2. API contract

Extends the sketch in `02-data-model.md` to the full set actually needed once all three screens (§3) are accounted for:

| Method & path | Reads | Writes | Used by |
|---|---|---|---|
| `GET /graph` | `assets`, `edges` | — | Screen 1, 2 |
| `GET /candidates` | `candidate_locations` (both real and `ai_suggested_*` columns); since D30 also each asset's context from `asset_context()`: `asset_profiles`, `edges`, `attack_paths`, `attack_path_steps` | — | Screen 3 |
| `GET /plant-facts` | `plant_facts` (D30) | — | Screen 3 |
| `POST /candidates/{asset_id}/confirm` | — | `criterion_*`, `human_reason`, `passes_plausibility`, `is_candidate`, `human_confirmed`, `confirmed_at`; on a blind card's first confirmation, the write-once `blind_*` columns (D26) | Screen 3 |
| `POST /candidates/{asset_id}/accept-ai` (D57) | — | the same columns as Confirm, from the card's AI answers, with the AI's reasoning as `human_reason`; a row in the plant's `ai_acceptances` (not checked by an expert). Plants only, one card per request | Screen 3 |
| `GET /attack-paths` | `attack_paths`, `attack_path_steps` | — | Screen 1 |
| `PUT /assets/{id}/damage-score` | — | `assets.damage_score` | Screen 3 (setup) *(D46: dropped, never built; Damage is a declared input, D33)* |
| `POST /optimize` | `assets`, `candidate_locations` (confirmed only), `attack_paths` | `placement_runs` (including its metric columns), `placements` | Screen 1 |
| `GET /runs` | `placement_runs` | — | Screen 2 *(D46: Screen 2 reads `GET /runs/compare` instead)* |
| `GET /runs/{id}` | `placement_runs`, `placements` | — | Screen 1 |
| `GET /runs/compare?budget={b}` | `placement_runs`, filtered by budget *(D46: the latest run of each deterministic method under each weighting of the declared grid, and random's mean of 30, computed on request, D17)* | — | Screen 2 |
| `POST /runs/{id}/explain` | `placement_runs` (this run + same-budget Random/Centrality runs) | `explanations` | Screen 1 |

*Corrected by D28.* There is no `run_metrics` table. A run's metrics are columns of `placement_runs`: `coverage_score`, `early_score`, `critprot_score`, `risk_score`, `cost_score`, `objective_value` and `runtime_seconds` (`data/schema.sql`). The damage column is `damage_score`, not `damage_fraction`.

**Built so far:** `GET /graph`, `GET /assets`, `GET /candidates`, `GET /plant-facts` (D30), `POST /candidates/{asset_id}/confirm`, `GET /attack-paths`, `POST /optimize`, `GET /runs`, `GET /runs/{id}` and `GET /health` (`src/api/main.py`). **Not built:** `PUT /assets/{id}/damage-score` (Damage is still a placeholder, A37), `GET /runs/compare` (Screen 2) and `POST /runs/{id}/explain` (A6). *(D42: `POST /runs/{id}/explain` is built.)* *(D46: `GET /runs/compare` is built, and `PUT /assets/{id}/damage-score` is dropped.)*

*D55 (10 December 2026), the plant input endpoints* (`docs/04-plant-data-input.md` §12), all used by the Plant input screen:

| Method & path | Reads | Writes |
|---|---|---|
| `GET /plants` | the folders under `data/plants/` | — |
| `GET /plants/{plant}`, `PUT /plants/{plant}` | the plant's CSV sheets, as JSON | `PUT`: the sheets (refused, 409, for the testbed and the template) |
| `POST /plants/{plant}/copy?to=` | the plant's sheets | a new plant folder |
| `POST /plants/{plant}/check`, `/draft` | the sheets sent | — (`draft` returns generated paths and profile drafts) |
| `POST /plants/{plant}/build` | the saved sheets | `data/plants/{plant}/plant.db` (the old one kept as `plant.previous.db`, with its Screen 3 answers carried over where the card's facts did not change) |
| `POST /plants/{plant}/import`, `GET /plants/{plant}/export` | CSV text | `import`: the sheets |
| `GET /database`, `POST /database` | — | which built database the API serves (the testbed by default, or `IDECOP_DB`) |
| `GET /plants/{plant}/files`; `POST /plants/{plant}/files/download`, `/files/reveal`, `/files/export-runs` *(12 December 2026, the Files tab)* | the files in the plant's folder, and its AI runs | `export-runs`: `ai-runs/run-{n}.jsonl` in the plant's folder; `reveal` opens the computer's file window; nothing outside the plant's folder can be named |

*D56 (11 December 2026), the AI suggestion endpoints* (`docs/04-ai-suggestions-proposal.md` §7), used by the AI profiles screen and Screen 3's AI panel. No endpoint returns a key.

| Method & path | Reads | Writes |
|---|---|---|
| `GET /ai/profiles`; `POST /ai/profiles`; `PUT`, `DELETE /ai/profiles/{id}`; `POST /ai/profiles/{id}/activate` | `data/ai/profiles.json` (or `IDECOP_AI_PROFILES`) | the same file |
| `POST /ai/profiles/{id}/test` | the profile and its key | the profile's last test, beside the profile list (a small check with no plant data, then one sample card from the demo plant through the frozen `run()`); `activate` runs the same test first and refuses (409) a profile that fails it, unless `force` is sent (the user's report of 12 December 2026) |
| `POST /ai/secrets` | — | one line of the secrets file (write-only) |
| `GET /ai/status` | the served database, the active profile | — |
| `POST /ai/runs` (202) | the served plant's cards | the plant's `ai_runs`, `ai_run_items` and `ai_card_source` tables, created on first use; at the end of the run, the `ai_suggested_*`, `ai_reasoning` and `ai_model` columns of `candidate_locations` (D26's rules) |
| `GET /ai/runs`, `GET /ai/runs/{id}`, `POST /ai/runs/{id}/cancel` | the same tables | `cancel`: the run's status |
| `POST /ai/runs/{id}/export` | the same tables | `data/plants/{plant}/ai-runs/run-{id}.jsonl` (ignored by git) |

`POST /ai/runs` is refused (409) on the testbed, which keeps its imported answers; without an active profile or its key; for a profile that is not on-premises when `IDECOP_AI_ONPREM_ONLY` is set; and, on a plant whose name does not start with `example-`, for a profile that is not on-premises until the request carries the off-site tick, which the run records. `GET /candidates` now also returns, for each card of a plant, `ai_source`: the profile, model, host, time and run behind its suggestion. `POST /plants/{plant}/build` is refused while a run is going on that plant, and a rebuild carries the run history over. *Since the D56 review (finding A1):* every endpoint answers only a request addressed to `127.0.0.1`, `localhost` or `::1`, and a request that changes something and carries an `Origin` must come from `http://localhost:5173` (403 otherwise). `POST /candidates/{id}/confirm` takes an optional `ai_model_seen`, and refuses (409) when the card's suggestion has changed since (A14); `POST /ai/runs` takes an optional `cloud_host`, which must be the active profile's host (A15), and refuses a run with no card to ask (A12). *D57:* `POST /candidates/{id}/accept-ai` confirms one open card of a plant with the AI's answers, keeping the AI's reasoning as the reason, and records it as accepted from the AI, not checked by an expert. It needs `ai_model_seen` and is refused (409) on the testbed, a blind card, a confirmed card, a card with no suggestion, and where a reason is needed and the AI gave no reasoning. `GET /candidates` returns `ai_accepted` (the run, profile, model and time) and `can_accept_ai`. `GET /runs/{id}` returns, per placement, `accepted_from_ai`, and `shortlist` (its size and the names accepted from the AI). Confirm refuses a reason carrying the acceptance words, and removes the record when the reviewer confirms with a reason of their own.

A plant name is letters, digits and hyphens, so no request reaches outside `data/plants/`. `GET /graph` now also returns the zones in order and the database served; `POST /optimize` and `GET /runs/compare` read criticality with the served database's conduits; `POST /runs/{id}/explain` is refused (409) when those conduits differ from the testbed's.

`POST /optimize` never returns a placement directly in its response body beyond the `run_id` — the frontend always fetches the actual result via `GET /runs/{id}` afterward. Small deliberate choice: it means every placement the UI ever displays came from a row that's already durably stored, not from an in-flight response that could get lost on a page refresh mid-run.

## 3. Three screens, not one

The interface walkthrough earlier flagged this and left it open. Resolving it here: this is genuinely three distinct screens, because they serve three different moments in the workflow, not three views of the same data.

**Screen 1 — Single-run dashboard.** The one already mocked up: network graph with the chosen placement highlighted, metric cards, the AI explanation panel. Method tabs at top trigger `POST /optimize`, then `GET /runs/{id}`. This is the demo screen — what you'd show your guide running live.

**Screen 2 — Sensitivity-sweep comparison.** Doesn't exist as a mockup yet, and it's a genuinely different shape: not a graph, a chart — objective value and each metric plotted across the weight combinations from `formal-problem-definition.md` §5's sensitivity sweep, reading from `GET /runs/compare`. This is the evaluation screen — what actually produces the figures for your Results chapter. No graph rendering needed here at all; it's tables and line charts. *(D46: built, as grouped columns rather than line charts, with three methods drawn and all five in a table; D46 item 1 gives the reasons.)*

**Screen 3 — Plausibility review.** The one mocked up in the AI-role discussion: list of candidate assets, AI-suggested scores as badges, confirm or edit, calling `POST /candidates/{asset_id}/confirm`. This is a setup screen, used once per testbed configuration, not part of the demo flow.

*Rebuilt by D26:*
- the three blind cards come first, with the AI's answer hidden until each is confirmed;
- each card lists the asset's attack-path steps; *since D30 it lists every step of each path through the asset, with the asset's own steps marked, together with the asset's operating profile and connections, the same context the AI's prompt receives. The plant facts head the screen;*
- answers use four levels, in order, and the first No ends the card;
- a reason box is required on blind cards, on cards with no AI suggestion, on changed answers, on Mostly No / No, and on an asset that lies on several paths;
- a blank is never filled with the AI's answer.

A network view of the same review, with cards in a side panel, is an open design idea (A34).

**Screen 4 — Plant input** *(D55, 10 December 2026; the user's change to the input specification).* A setup screen, like Screen 3, used before it: it edits a plant's workbook on a graph (zones as bands, assets as nodes, connections as arrows), with a side panel, a connect mode, live checks marked on the graph, tables for the plant facts, profiles and paths, CSV import and export, and Build. After a build it switches the API to the plant's database, so Screens 1–3 open on it. It holds only the fields the model reads, so it is not an inventory or visualisation tool (`01-original-brief.md` §4). Screen 1's graph is drawn by the same component: the testbed keeps its own fixed picture, and any other plant is laid out automatically, which the fixed positions could not do. Screen 1 also gains a budget choice of 1–6.

**Screen 5 — AI profiles** *(D56, 11 December 2026; the user's request for AI suggestions on every plant).* A setup screen that chooses the model behind Screen 3's suggestions: it lists the profiles with where each sends data and whether its key was found, and can add, edit, duplicate, delete, make active and Test them; a write-only box saves a key to the secrets file; the caution for real plants heads it. Screen 3 gains an AI panel for a plant: the active profile, **Generate suggestions** (and, after a first run, **Generate fresh suggestions** and **Retry cards without a suggestion**), progress with Cancel, and the run history. Each card names the profile, model, time and run of its suggestion. The panel never confirms a card: it fills the AI columns only, so a person still confirms each card before it reaches `L` (D26).

Building order given weekend hours: Screen 3 first, since nothing else works without confirmed candidates in `L`; Screen 1 second, since it's both the most valuable demo asset and the one most already speced; Screen 2 last, since it's the simplest to build (charts over already-stored data, no live interaction) but only becomes meaningful once Phase D's sensitivity sweep is actually generating multiple runs to compare.

## 4. Bridging the Colab notebook back into the live system

The plausibility-scoring notebook (`02-ai-role.md` §7–10; `notebooks/plausibility_scoring.ipynb`, written in D26) never touches the live system directly. It clones the repository, builds the prompt from `src/plausibility/prompt.py`, and produces a CSV: `asset_id, asset_name, ai_suggested_decoy_exists, ai_suggested_attacker_reach, ai_suggested_useful_signal, ai_suggested_reliable_indicator, ai_reasoning, ai_model, generated_at, repo_commit, context_sha256, parse_status, notes`. *(D30 added `context_sha256`, the hash of the facts the prompt showed.)* It also writes a JSONL file of the raw outputs, for audit. *(D26 added `asset_name`, which the import checks against the database, together with the model and commit identity and the parse status. Levels use the four-point scale.)* `scripts/import_plausibility_scores.py` reads that CSV and writes it into the matching columns on `candidate_locations` — nothing more. It doesn't touch `criterion_*` or `human_confirmed`; those only get set by an actual human going through Screen 3. The import script's only job is getting the AI's suggestion from a spreadsheet into a database row where the review screen can find it.

This is a one-time step per testbed configuration, run manually (`python scripts/import_plausibility_scores.py ai_suggestions.csv`) — not scheduled, not triggered by the API, not something the live system ever calls on its own. *Built in D26.* It refuses four things:
- a row whose asset id and name do not match the database;
- *(D30)* a suggestion made from facts other than the database's, judged by `context_sha256`. A CSV without the column predates D30 and is refused whole. Rows whose facts have since changed are named; with `--skip-changed`, used only when a decisions-log entry authorises the change, the rest are imported;
- a suggestion that breaks the sequential rule;
- changing or clearing an AI suggestion already stored on a confirmed card. On a normal card the confirmation was made against it; on a blind card it is half of the agreement measure.

An empty suggestion on a confirmed card is filled. That is the expected order for a blind card. A row the notebook could not score clears any older suggestion on an unconfirmed card. The import prints counts and asset names only, and on a blind card it withholds even a rubric error's detail, so it cannot spoil an open blind card.

**The review's committed record (D26).** The database is not tracked, so `scripts/review_io.py export` writes the completed review to `data/review/plausibility_review.csv` for committing. `restore` rebuilds it on a fresh database, re-checking every rule. *(D30: also the context hash of each card, refusing by name a card whose facts have changed. `check` runs the same checks without touching any database, before one is deleted.)* That CSV, not the database file, is the frozen Filter 1 input.

## 5. Running it

For your own reference when Phase C starts, not a deployment guide:

> *14 October 2026 (D29):* setup is now one script, `uv run scripts/setup.py`, and the current run commands are in `04-setup-guide.md`. The environment is pinned, and Node.js comes inside it. So the bare commands below work only once `.venv` is activated; otherwise prefix them with `uv run`.

```
ollama pull phi4-mini                    # once
ollama serve                             # background, for /runs/{id}/explain

uvicorn src.api.main:app --reload        # the backend
npm run dev  --prefix src/frontend       # the UI, separately; score the three blind cards first

python scripts/import_plausibility_scores.py ai_suggestions.csv   # after the Colab notebook runs, once (D26 order)
```

*(D55: `IDECOP_DB=data/plants/<plant>/plant.db` before `uvicorn` serves a plant's database from the start; the Plant input screen can also switch it while running.)*

*(D42: the model is `qwen3:4b`, and Ollama runs on the Windows host for the Kali VM: `04-setup-guide.md` §7.)* *(D43: the model is now `qwen3:4b-q4_K_M`.)*

Four things running, three of them only during active development or a demo (Ollama, the API, the frontend dev server) and one that runs once and is done (the import script). The Colab notebook isn't in this list at all — it runs in a browser tab, independent of everything here.

## What This Enables Next

Phase B is complete. Every box in the testbed architecture's system diagram now has a spec concrete enough to build against directly — the exit criteria `00-project-phases.md` set for this phase. Phase C starts with Screen 3 and the testbed VMs, per §3's build order and the phase document's own suggested sequencing.
