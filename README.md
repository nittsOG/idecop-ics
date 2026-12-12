# iDECOP-ICS

*intelligent Deception Planning and Placement Optimization for Industrial Control Systems.*

Prototype for an M.Tech Cyber Security major project at the National Forensic Sciences University. Prototype name per D18 in `docs/00-decisions-log.md`; the thesis title itself is unchanged — "AI-Assisted Deception Placement Optimization for Industrial Control Systems".

**The problem.** Industrial networks can be defended with decoys — fake PLCs, honey credentials, decoy services — so that any interaction with them is high-confidence evidence of intrusion. Building convincing decoys is a solved, crowded field. Deciding *where* to put them is still done manually, by template, or by architectural convention. This project makes that decision a formal optimisation problem over IEC 62443 zone structure, asset criticality, and MITRE ATT&CK for ICS attack paths.

**What this is not:** another honeypot, a honeytoken platform, an AI chatbot, a generic attack graph, a vulnerability scanner, an asset inventory, a GRC dashboard, or a network visualiser. That boundary governs every design decision in `docs/00-decisions-log.md`.

Everything below is real, executed code. The database is initialised and queried, the API is started and hit with real requests, the frontend builds, and the optimiser runs against the real graph. Nothing here is illustrative.

---

## Repository layout

| Path | Contents |
|---|---|
| `docs/` | Specification, research, decisions log, project tracking. Naming convention in `docs/00-workflow-and-rules.md` |
| `src/graph_model/` | Builds `G = (V,E)` from SQLite; unweighted betweenness centrality (D33); `Crit(v)` |
| `src/optimizer/` | `metrics.py` (F(x) and its five components), `baselines.py` (greedy, distorted greedy, random, centrality), `milp.py` (exact validator) |
| `src/api/` | FastAPI backend — twelve endpoints (D42 added the explanation route, D46 the comparison route for Screen 2) |
| `src/frontend/` | React + Vite interface |
| `src/plausibility/` | Filter 1's rules (sequence, combination, reason) and the AI first-pass prompt, shared by the API, the scripts and the notebook (D26) |
| `src/evaluation/` | Phase D's criteria outside F (D37): leave-one-path-out, the attack simulation and the coverage-only comparator; the design is `docs/03-evaluation-methodology.md` |
| `src/plant_input/` | The plant data input (D55): reads a plant's seven CSV sheets, checks them, fills in the declared defaults and rules, generates paths and profile drafts, and builds the plant's own database. Outside the frozen packages, which it only reads; the specification is `docs/04-plant-data-input.md` |
| `src/ai_suggest/` | AI suggestions for any plant (D56): model profiles, key lookup by name (keys stay outside the repository), one OpenAI-compatible client, the strict answer schema, background runs that call the frozen prompt's `run()` once per card, and the run history kept in the plant's database. The design is `docs/04-ai-suggestions-proposal.md` |
| `src/explain/` | The explanation layer (A6, D42): the facts, the prompt, the two checks and the template, and a small Ollama client. Outside the frozen packages, which it only reads |
| `notebooks/` | `plausibility_scoring.ipynb` — the Colab AI first pass for Filter 1 (A20) |
| `data/` | Schema and seed data; `legacy/` holds the pre-D26 candidate set as history: the numbers recorded before D26 reproduce with it only at commit `ebcaaa4` (D33); `review/` holds the committed Filter 1 review and the AI first pass's output (D31); `freeze/manifest.json` fingerprints the files that feed Phase D, and `scripts/evaluate.py` refuses to run if any of them has changed (D40); `results/phase-d.json` holds Phase D's results (D41), and `results/explanations.json` the four counted explanations and their ratings (D44); `plants/` holds plant workbooks (D55): the template, the testbed as a workbook and one example. A real plant's folder is never committed |
| `scripts/` | `setup.py` — the one-time setup of the pinned environment, the database and the frontend's packages, with checks (D29); `run_comparison.py` — runs all five methods at one budget; `sweep.py` — the declared 20-cell grid behind every comparative number (D24); `structure_check.py` — exhaustive monotonicity/submodularity/modularity tests, including whether the gain part is modular (D25's claim rule); `import_plausibility_scores.py` and `review_io.py` — the notebook import and the review's committed record (D26); `evaluate.py` — Phase D's leave-one-path-out and attack simulation for every method, which refuses to run before the freeze (D37); `freeze.py` — writes the freeze manifest; `evaluation_selftest.py` — checks the evaluation code on a toy network; `explain_counted.py` — the four counted explanations (D39 item 8); `explain_selftest.py` — checks the explanation layer against a stand-in model; `screen2_selftest.py` — checks Screen 2's comparison route on a copy of the database (D46); `plant_import.py` — checks, drafts and builds a plant's workbook (D55); `plant_input_selftest.py` and `plant_input_browser_check.cjs` — its self-test and the Plant input screen's browser check; `ai_suggest_selftest.py` and `ai_suggest_browser_check.cjs` — the checks of AI suggestions for plants (D56), against `ai_standin_server.py`, a stand-in model server |

---

## Current state

**Built and working**

- `data/schema.sql`, `data/seed.sql` — twelve tables (D30 added `plant_facts` and `asset_profiles`), transcribed from `docs/02-data-model.md`. A real fix was fed back into that document while building: the original seed never populated `edges`/`conduits`, leaving the graph with zero connectivity.
- `src/graph_model/` — loads the real graph, computes betweenness centrality (genuinely computed, not placeholder) and `Crit(v)`. Centrality is unweighted, and SL and Damage are declared design inputs read from the database (D33); the module docstring explains both.
- `src/optimizer/` — all five methods, scored by a single shared `score()` so results stay comparable.
- `src/explain/` — the explanation layer (A6, D42, D43). It asks a local model to explain a stored run of the proposed method, checks every number and machine it names, and falls back to a template. Its four counted explanations were made once, on 25 November 2026 (D44).
- `src/api/main.py` — `GET /health`, `/graph`, `/assets`, `/candidates`, `/plant-facts`, `/attack-paths`, `/runs`, `/runs/{id}`, `/runs/compare` (D46); `POST /optimize`, `/candidates/{asset_id}/confirm`, `/runs/{id}/explain` (D42). Since D55, the plant endpoints (`/plants…`) and `GET`/`POST /database`, which chooses the database the API serves (`docs/02-prototype-architecture.md` §2). Since D56, the AI suggestion endpoints (`/ai/…`): profiles, a write-only key box, and runs.
- `src/frontend/` — Screen 3 (plausibility review, rebuilt in D26: blind cards, path steps, four levels, reasons; since D30 each card shows the testbed's operating profile and the asset's full paths, the same context the AI's prompt gets), Screen 1 (single-run dashboard) and, since D46, Screen 2 (the sensitivity sweep). Since D55, a fourth screen, Plant input, where a plant is entered or edited on a graph and built; the Dashboard draws any plant, not only the testbed. Since D56, a fifth, AI profiles, which chooses the model behind Screen 3's suggestions, and on a plant Screen 3 gains **Generate suggestions** with its run history.
- `src/plausibility/`, `scripts/import_plausibility_scores.py`, `scripts/review_io.py` — Filter 1's rules in one place, the notebook import, and the review's committed record (D26).

**Not built yet**

Explanation layer (`/runs/{id}/explain` — needs a live Ollama instance), Screen 2 (sensitivity-sweep comparison), and the physical VM testbed. *[D44: the explanation layer was built in D42, and this line was not updated then. Still not built: Screen 2 and the physical VM testbed.]* *[D46: Screen 2 is built. Still not built: the physical VM testbed.]* The Colab plausibility-scoring notebook (D26) ran once, on 24 October 2026; its output is in `data/review/` (A20, D31).

**The candidate set is empty until the A32 review (D26).** The seed no longer pre-judges which assets are decoy sites, so every script and `POST /optimize` refuse to run until Screen 3's review confirms at least one asset that passes Filter 1 and has a Filter 2 score. *D31 (26 October 2026): the review is committed in `data/review/`. Restore it on a fresh database (see* Running it*), and L has nine candidates. The first run on them is recorded in D31. It is pre-freeze, because five inputs are still open (A35–A38, A40).* *[D33 settled them, and D40 froze the inputs on 19 November 2026.]*

---

## Phase D results (D41)

Phase D ran once, on 19 November 2026, with the inputs frozen (D40) and the rules for judging it fixed in advance by the pre-registration (D39). It judges the placements by tests the optimiser never sees: attack paths hidden from it (leave-one-path-out), and simulated attackers starting from any of seven machines. The full results, written for a reader new to the project, are in `docs/03-phase-d-results.md`, and the raw output is `data/results/phase-d.json`.

| Hypothesis | Holds at budget | Verdict |
|---|---|---|
| H1: hidden attack paths caught, against centrality and random | 2, 3 | mixed |
| H2: simulated attackers detected, and how early, against centrality and random | 1, 2 | mixed |
| H3: both, against an optimiser that only counts the paths it covers | 1, 2 | mixed |

- **At a budget of two decoys** the composite objective's placement holds every comparison.
- **At four** greedy places three decoys, because a fourth adds risk and cost and catches no further modelled path. The comparators place four and catch more.
- **At one** its single decoy catches none of the hidden paths.
- Greedy found the unique best F in every cell and fold, and the exact MILP agreed.

*D48: an independent analysis (`docs/03-independent-analysis.md`) reproduced these results byte for byte and found no defect in the frozen code. It also records limitations measured after the run, labelled post hoc. The verdicts do not change, but some of the comparisons behind them depend on the random comparator's seed and on the fixed candidate set.* *D49: the largest of these concerns the centrality baseline. Phase D computed it on the network with one-way connections and the Attacker node included, while the attacks and the simulation move both ways and never through that node. On that network, centrality beats greedy on both simulation measures at two to four decoys, so H2's success at two decoys holds against Phase D's centrality only.*

**The explanation layer, Phase D's secondary question (D44).** A local model (`qwen3:4b-q4_K_M`, through Ollama) explained greedy's placement at budgets 1 to 4, once each, after the prompt, the model and the two checks were committed. All four texts passed both checks on the first try, in 8.8 to 10.5 seconds each. The user rated three clear and one partly clear, with Claude's review of each text in front of him. One text calls two equal scores "higher": the checks catch invented numbers and machine names, not wrong comparisons. The record is `data/results/explanations.json`.

The section below records earlier comparisons on F, which greedy cannot lose here because it is optimal.

## Current comparison — read the caveats, not just the numbers

*D33 (2 November 2026): the open inputs are settled, and the run on the reviewed candidate set, nine candidates and five paths, is recorded there. At B = 3 with default weights, greedy, distorted greedy and the MILP place the DMZ Jump Host, Engineering WS and the OT Firewall (F = 2.4175); centrality places the DMZ Jump Host, Engineering WS-2 and the OT Firewall (1.2060); random placements average 1.3229. The run is pre-freeze, so these are not evaluation results. Everything else in this section is the legacy set's and is historical.* *[D40, 19 November 2026: the inputs are frozen, and every check re-run on them reproduces these numbers exactly. They are the F-based counts that Phase D reports beside its results (D39 item 6), not its answer to the research question: on F greedy cannot lose here, because it is optimal.]*

**Historical: these numbers come from the legacy D25 candidate set. They are not evaluation results.** They reproduce at commit `ebcaaa4` with `data/legacy/d25_candidate_set.sql` and `--legacy-d25` (see *Running it*); D33 retired that route from the current tree. Budget = 3, five seeded candidates (three of them never scored through §4's plausibility filter, the other two only through demo data — D25), **four** attack paths (P4 added in D21), default weights (α=β=γ=δ=1, ε=0.1). Risk and Cost are divided by the fixed constant K = 4, not by the budget (D25). Produced by `scripts/run_comparison.py`.

| Method | Placement | F(x) | Coverage | Early | CritProt | Risk | Cost |
|---|---|---|---|---|---|---|---|
| Greedy (proposed, primary) | DMZ Jump Host, Eng WS-2, Historian | **1.2170** | 0.75 | 0.27 | 0.76 | 0.48 | 0.75 |
| Distorted greedy (guaranteed) | DMZ Jump Host, Eng WS-2, Historian | **1.2170** | 0.75 | 0.27 | 0.76 | 0.48 | 0.75 |
| MILP (exact validation) | DMZ Jump Host, Eng WS-2, Historian | **1.2170** | 0.75 | 0.27 | 0.76 | 0.48 | 0.75 |
| Centrality | DMZ Jump Host, Eng WS-2, Historian | 1.2170 | 0.75 | 0.27 | 0.76 | 0.48 | 0.75 |
| Random (mean of 30) | — | 0.8942 | — | — | — | — | — |

Greedy matched the exact optimum — a **0.00% optimality gap**, now verified against both the corrected MILP and independent exhaustive enumeration. **On this candidate set that is guaranteed by construction (D25).** Every attack path meets exactly one candidate, so the objective is a plain sum of per-site scores and greedy is exactly optimal. The gap shows the implementation is correct, not that the heuristic searches well, and it is **not** evidence that an approximation guarantee holds for plain greedy in general; see below.

**All four methods coincide at this budget**, which is reported first rather than buried. On a five-candidate instance with four paths, B=3 saturates the useful search space and a topology heuristic reaches the same placement. The interesting behaviour is at other budgets and risk weightings, which is why the sweep below — not this table — is the result.

### Across budgets and weightings — `python scripts/sweep.py`

Twenty cells: budgets B = 1..4, each under five weightings — default (α=β=γ=δ=1, ε=0.1), then α=3, β=3, γ=3 and δ=3 one at a time. Every comparative number since D20 has come from this grid. It is held as a constant in `scripts/sweep.py` (D24); before that it existed only as a line in this README.

**Greedy beats the centrality baseline in 5 cells, ties in 15, and never loses** (D25; 9 / 11 / 0 under D24's normalisation). That count needs three qualifications, and `sweep.py` prints all three:

- **"Never loses" is implied by optimality here, not earned — and on this candidate set, optimality is implied by construction.** Greedy equals the exhaustive optimum in all 20 cells, so it cannot score lower on F than any other placement. Because every attack path meets exactly one candidate, the gain part is modular and that optimality is structural (D25). It shows the implementation is correct, not that the search is good, and not that F is a good objective.
- **The 5 wins are two decisions.** All five are *swaps*: the same number of decoys, different ones, equal coverage. Four are one decision repeated across weightings — at B=2, the Historian instead of Engineering WS-2, accepting **+0.0325 risk for +0.0833 earlier detection**. The fifth, at B=3 under γ=3, takes the HMI instead of Engineering WS-2 for **+0.0108 CritProt at +0.0150 risk**.
- **The research question's second clause holds in all 20 cells — which is not an improvement in the method.** §8 asks for equal or greater Coverage and CritProt at equal or lower Cost. Under D24's normalisation it failed in 4 cells, all of them *declines* where greedy deployed fewer decoys than the budget. D25 found those declines existed only because Risk and Cost were divided by the budget. With a fixed divisor no declared cell declines. The 20 of 20 is also fragile. The grid's δ=3 sits just below the point where the first decoy's value turns negative (δ ≈ 3.03 for the HMI). At δ=3.05 greedy already declines at B=4 and the clause fails. Whether the objective's choices are *better* still needs an evaluation criterion that is not F itself — A12, which gates Phase D.

`--sens` reruns the comparison on a hand-picked sample of alternative grids. The split moves — from 5 to 9 wins across the sample. Which decoys are worth deploying now depends on δ, never on the budget; a cell declines when its budget exceeds that number. On this instance the first decoy drops out just above δ ≈ 3.03, a range the sample's δ values skip. At the first sampled value above it, δ=4, greedy places only the DMZ Jump Host whatever the budget, and at δ=5 it places nothing. The D24 draft grid's declines at B=5 are a different thing: greedy leaves out PLC-02, which covers nothing. So the count is never quoted without its grid.

### On the approximation guarantee — read before citing

*[D48: this subsection's numbers belong to the legacy set, like the rest of this section, though its wording calls some of them current. On the frozen inputs, nine candidates and five paths:*
- *`structure_check.py` enumerates all 512 subsets of L;*
- *the pre-D20 mean form of Early gives 516 monotonicity and 17,638 submodularity violations, and F as it is now gives 1,104 monotonicity violations and is submodular;*
- *distorted greedy is below plain greedy in 0 of the 20 cells (D31, D33, D40).*

*The reasoning below is unchanged.]*

The objective was corrected in D20 after exhaustive structural testing (`scripts/structure_check.py` enumerates all 32 subsets of **L**; no sampling).

- **Before D20:** `Early(x)` was a mean over *intercepted* paths, making it non-monotone — **30 monotonicity and 57 submodularity violations** on the current four-path instance. F(x) was **not submodular at all**, so no guarantee of any kind was available, contradicting what the specification claimed. (D20 recorded 16 and 18; correct then, for the three-path instance, stale since D21 — see D24.)
- **After D20:** F(x) is **submodular but not monotone**, and necessarily so, because Risk and Cost are subtracted. The classical (1−1/e) bound requires *monotone* submodular maximisation, so **it does not apply to F(x)**.

**Plain greedy carries no approximation guarantee, and this is stronger than "unproven".** Harshaw et al. (2019) — `sources.md` #353, obtained in full — include an appendix titled *"Greedy Performs Arbitrarily Poorly"* constructing an instance where standard greedy's ratio on f = g − c is **unbounded**. Plain greedy is the primary *reported* method because it is the standard practitioner heuristic and the MILP validates it exactly here, not because it is guaranteed.

**A guarantee is available, and it attaches to a different method.** D23 adopts Harshaw et al.'s **Distorted Greedy**, whose f = g − c form matches this objective exactly: `g = α·Coverage + β·Early + γ·CritProt` is monotone submodular and non-negative, `c = δ·Risk + ε·Cost` is modular and non-negative. Then g(S) − c(S) ≥ (1 − e^−γ)·g(OPT) − c(OPT), with **γ = 1** because g is genuinely submodular, giving **(1 − 1/e) ≈ 0.632**. All five preconditions are *verified on this instance* by `structure_check.py`, which tests the aggregate g and c and tests c for **modularity** rather than merely submodularity. The paper also proves a **matching hardness result** — no polynomial-time algorithm with value-oracle access to g can do better — so this is the best bound obtainable, not merely one we hold.

**And it costs something, which is reported rather than hidden.** Distorted greedy is **beaten by plain greedy in 3 of the 20 cells**, all under δ=3 — 17.1%, 25.4% and 11.4% below the optimum at B=2, 3 and 4 (2 cells under D24's normalisation). That is correct behaviour: each of the k iterations has its own acceptance test and a declined iteration is never retried, so the early distortion factor can forfeit a budget slot permanently. The guarantee is a worst-case **floor**, not competitive average-case performance, and it earns its place through the *scalability* argument, where MILP validation is unavailable.

## Findings that only appeared when the specification was built

**The MILP's first implementation was wrong, and building it proved that.** `docs/02-optimization-formulation.md` §3 originally recommended an unnormalised early-detection proxy as the simpler linearisation. Running it produced a placement scoring *worse* on the true F(x) than greedy — impossible for an exact validator. The unnormalised proxy rewards covering more paths over covering them earlier. Corrected in place, with the failed option kept in the text. Full account in D16. **It then happened a second time, in a different place: D24 found an off-by-one in the MILP's stage index (0-based in the solver, 1-based in `metrics.py`) producing the same impossible symptom — the exact validator beaten by a heuristic — suboptimal in 5 of the 20 comparison-grid cells — every one of them a cell where greedy and centrality disagree, and in four of them returning exactly centrality's placement. `run_comparison.py` had printed the resulting negative optimality gap and said nothing, because it only ever tested for equality. The real lesson of D16 was not "fix the proxy" but "assert the invariant in code"; that guard now exists in both `run_comparison.py` and `sweep.py` and refuses to report when it trips.**

**Greedy stops before spending its budget when no remaining decoy is worth its risk (D15) — and for a while it stopped for the wrong reason (D25).** In D15's run, greedy declined a second placement at the DMZ Jump Host because that decoy's detectability risk cost more in the objective than its coverage gain — the operational-risk term visibly doing something. (D28: this sentence used to put the DMZ Jump Host first and a declined second decoy after it, the reverse of D15's record, and credited "D5's decision to weight operational risk heavily". D28 withdrew that position, because its cited evidence does not support it; the default δ has always been 1.) Under D20–D24 that behaviour produced four decline wins in the comparison grid, and they turned out to come from dividing Risk and Cost by the budget: a smaller budget inflated every decoy's penalty, so under δ=3 greedy placed 0, 0, 1 and 4 decoys at B=1..4. With a fixed divisor the value of a decoy no longer depends on how many were licensed. Which decoys are worth deploying now depends on δ alone — on this instance the first drops out just above δ ≈ 3.03 — and that set is the same at every budget, which is what "the method found K decoys sufficient" needs to mean.

**`Early(x)` was structurally broken, and only exhaustive testing showed it.** Engineering WS-2 originally contributed to no attack path (D15), fixed by rerouting P3 through it (D19). After that fix greedy selected DMZ Jump Host alone under default weights, and the reason turned out to be structural rather than incidental: a mean over intercepted paths is non-monotone, so adding a late-intercepting decoy lowers the score. D19 observed the symptom; D20 identified the cause by enumerating every subset and verifying the violation count. Changing the denominator to a fixed |P| makes the term monotone and submodular, and — not coincidentally — removes the need for D16's k-enumeration workaround entirely, since the early coefficient stops depending on a quantity the solver is choosing.

**Conduits were named in the novelty claim and computed nowhere.** The claim states that IEC 62443 zone *and conduit* structure are first-class inputs. Zones genuinely were: `SL(zone(v))` enters `Crit(v)`. Conduits were stored, diagrammed, and inert — the clause was false as built. D20 adds `ConduitSL(v)`: a conduit takes the higher SL of the two zones it joins, and an asset inherits the highest SL among conduits incident to its zone. Modular in **x**, so submodularity survives; re-verified after the change. *[D33: an asset now takes the highest SL among the recorded conduits that its own connections cross. The zone step made the term a constant once the OT DMZ–Control conduit was recorded.]*

**The seeded candidate set made greedy optimal by construction (D25).** Each attack path meets exactly one of the five seeded candidates, and PLC-02 meets none, so the gain part of F is modular and greedy is exactly optimal under any weights. The "20 of 20 optimal" result therefore validates the code, not the search. It also traced to a process gap. Three of the five candidates were seeded without ever being scored through §4's plausibility filter. The other two carry demo-data confirmations, and one of those (the DMZ Jump Host) fails the only implemented filter rule. Three assets on attack paths were never assessed. The candidate set is re-derived through the filters next (A32), before Phase D, with the effect stated whichever way it goes. D25 records beforehand what the thesis may claim in either outcome, and `sweep.py` now tests the condition in code rather than relying on prose.

## Running it

**Step by step, with checks and fixes:** `docs/04-setup-guide.md`. Below is the short form.

**The environment is pinned (D29).** You need only Git and uv. A setup script builds `.venv` once, holding:
- Python 3.14 (`.python-version`; D50);
- every package at the version recorded in `requirements.lock`, with checksums;
- Node.js.

It then builds the database if there is none, installs the frontend's packages, and checks the result. Run everything from the repository root. The commands are the same on every operating system.

```bash
uv run scripts/setup.py                                  # once; again after a pull that changes requirements.lock

uv run python -m uvicorn src.api.main:app --reload       # backend, in one terminal

cd src/frontend                                          # frontend, in a second terminal
uv run npm run dev                                       # then open http://localhost:5173, not 127.0.0.1
```

The frontend's two commands stay on separate lines because Windows PowerShell 5.1, the version built into Windows, does not accept `&&` (PowerShell 7 does).

- **The database is safe.** The setup script never changes an existing database, because it holds your confirmations.
- **A database built before D30 is the exception.** D30 restarted the Filter 1 review, so delete it and run the setup script again. Do not export or restore it. The setup script and the backend both say so.
- **`uv run`** runs a command inside `.venv` without activating it. The commands below write `python` for short: put `uv run` in front, or activate `.venv` first.
- **UTF-8.** The database is built with UTF-8 named explicitly. The command this README gave until 13 October 2026 did not name it, and on Windows that stores three kinds of value garbled. The guide's *Notes* give the effect: no live result moved. The setup script reports a database built that way.

**The Filter 1 review (A32, D26), in order.**
1. In Screen 3 (the *Plausibility Review* button), score the three blind cards: DMZ Jump Host, Historian and PLC-03 (RTU). Judge from what the screen shows: the plant facts at the top, and each card's profile, connections and paths (D30).
2. Run `python scripts/review_io.py export`, then commit and push `data/review/plausibility_review.csv`. This is recommended, not required: it dates the blind answers before any AI answer exists.
3. Run `notebooks/plausibility_scoring.ipynb` in Colab with a GPU (A20). Then run `python scripts/import_plausibility_scores.py ai_suggestions.csv`. The import refuses suggestions made from facts other than your database's (D30), so push first, because Colab clones the repository.
4. Review the other seven cards in Screen 3.
5. Run `python scripts/review_io.py export --require-complete`, then commit `data/review/` with the notebook's two output files.

`python scripts/review_io.py restore data/review/plausibility_review.csv` rebuilds the review on a fresh database. Run `python scripts/review_io.py check data/review/plausibility_review.csv` first, before deleting anything: it runs the same checks and changes nothing.

**A plant's own data (D55).** On the **Plant input** screen, copy the template or the testbed, enter the plant on the graph, draft the profiles, generate the paths and click **Build**, then **Load this plant**. Or, from the command line, with the steps in `data/plants/README.md`:

```bash
python scripts/plant_import.py check data/plants/<plant>       # the sheets' checks
python scripts/plant_import.py draft data/plants/<plant>       # generated paths and profile drafts, to edit
python scripts/plant_import.py build data/plants/<plant>       # writes data/plants/<plant>/plant.db
python scripts/review_io.py export --db data/plants/<plant>/plant.db --out data/plants/<plant>/review.csv
python scripts/plant_input_selftest.py                         # 96 checks; needs the testbed's database
```

Setting `IDECOP_DB=data/plants/<plant>/plant.db` before starting the backend serves the plant from the start. The plant input never writes the testbed's database, `data/seed.sql` or `data/review/`.

**AI suggestions for a plant (D56).** On the **AI profiles** screen, save a key for a profile (or add your own: any OpenAI-compatible server, cloud or local), **Test** it and **Make active**. Then, with a plant loaded, the Plausibility Review's **Generate suggestions** pre-fills every open card; you still confirm each one, or press **Accept AI answer** on a card you can't judge, which marks it as accepted from the AI, not checked by an expert (D57). The free recommended model is Groq's `openai/gpt-oss-120b`; `docs/04-setup-guide.md` §10 sets it up. Before using any cloud model on a real plant's data, read the caution in `data/plants/README.md`. `python scripts/ai_suggest_selftest.py` (154 checks) needs no key or network.

**The evaluation scripts** run once the review has produced candidates with Filter 2 scores:

```bash
python scripts/run_comparison.py                # all five methods at one budget (B=3; pass a budget to change it)
python scripts/sweep.py --sens                  # the 20-cell comparison grid, plus grid sensitivity
python scripts/structure_check.py               # monotonicity, submodularity, modularity — exhaustive
python scripts/screen2_selftest.py              # Screen 2's comparison route, on a copy of the database
```

**The explanation layer (A6, D42–D44)** needs Ollama with `qwen3:4b-q4_K_M`, set up as in `docs/04-setup-guide.md` §7, and `IDECOP_OLLAMA_URL` pointing at it. The four counted explanations come first, once:

```bash
python scripts/explain_counted.py check        # is Ollama ready? generates no explanation
python scripts/explain_counted.py run          # the counted run (D39 item 8), once
python scripts/explain_counted.py rate         # your ratings of the four texts
python scripts/explain_selftest.py             # the layer's own tests, against a stand-in model
```

Until `run` has made its record, the Dashboard's *Explain this placement* button shows the template and does not call the model. *[D44: the record was made on 25 November 2026, so the button now calls the model.]*

**To reproduce a number recorded before D26,** check out commit `ebcaaa4`, load the legacy set into a database freshly built there, then pass the flag. D33 retired the route from the current tree, because its changes to the objective would no longer reproduce those numbers.

```bash
git checkout ebcaaa4
python -c "import sqlite3; c=sqlite3.connect('data/deception_placement.db'); c.executescript(open('data/legacy/d25_candidate_set.sql', encoding='utf-8').read()); c.commit()"
python scripts/sweep.py --sens --legacy-d25     # likewise run_comparison.py, structure_check.py
```

At that commit the output is identical to commit `1a93af9`'s, apart from a banner marking it as historical. Return with `git checkout main`. The API never accepted the legacy set.

`.venv/`, `node_modules/`, `dist/` and `*.db` are not tracked — `uv run scripts/setup.py` regenerates them. Run it again after pulling a change to `requirements.lock` or `src/frontend/package-lock.json`.

**After pulling any change to `data/schema.sql` or `data/seed.sql`, delete `data/deception_placement.db` and rebuild it.** The database keeps whatever it was built from.
- SQLite does not retrofit table constraints, so an old database keeps the old ones. D23 added a method name to a `CHECK` constraint, and an unrebuilt database rejects that method's runs with HTTP 500.
- **D26 changed the candidate table's constraints and columns, so rebuild after pulling it.**
- Export your review first if you have started one. The guide's *Your review data* gives the order: export, rebuild, restore.

---

## Where to start reading

New to the project: `docs/02-system-flow.md` for how it fits together, then `docs/formal-problem-definition.md` for the mathematics. `docs/00-glossary.md` defines every term. `docs/00-decisions-log.md` explains why each choice was made, including the ones that turned out wrong.
