# Project Phases

The full lifecycle of the M.Tech project, start to defense. This is the authoritative status tracker — the roadmap table in `00-project-index.md` now points here instead of keeping its own copy, so there's one place to check, not two that can drift apart.

## Overview

```
A: Foundation ──▶ B: Detailed Design ──▶ C: Build ──▶ D: Evaluation ──▶ E: Writing ──▶ F: Defense
   (complete)         (complete)            (core done)                   ↑
                                                          can start early ─┘
```

Six phases. A and B are done. C's core computational build is done, with the items listed under Phase C still outstanding. D's inputs were frozen and are being corrected before any campaign: the objective's normalisation by D25, and the candidate set under A32. D is gated on A32 and then A12. E overlaps earlier than it looks — worth reading that section even though it's fifth on the list. *[16 November 2026: A32's review and Filter 2 scores are done (D31), and the inputs left open then were settled in D33. D is now gated on the freeze; see "Where we are right now".]* *[D40, 19 November 2026: the inputs are frozen; Phase D is next.]* *[D41, 19 November 2026: Phase D has run. H1–H3 are all mixed (`03-phase-d-results.md`); the explanation layer's evaluation remains.]* *[D42, 21 November 2026: the explanation layer is built; its four counted explanations are next.]* *[D44, 26 November 2026: the four counted explanations are made and rated; Phase D's secondary question is answered for those four.]* *[D45, 26 November 2026: Phase D is complete (D41, D44). TA-2 is off for now, with no new date.]* *[D46, 26 November 2026: Screen 2 is built; of Phase C, only the physical testbed remains.]* *[D47, 29 November 2026: A19 and A24 are closed and A28's wording is adopted; before testing and tuning, only the analysis remains.]* *[D48, 29 November 2026: the analysis is done (`03-independent-analysis.md`); next is testing and tuning.]* *[D49, 29 November 2026: D48's five open decisions are made; next is testing and tuning.]*

## Phase A — Foundation ✅ Complete (its one open item was closed on 6 October 2026)

Literature review; analysis of existing OT deception solutions and existing placement-optimization research; formal problem definition; threat/attack model; testbed architecture.

**Original roadmap items covered:** 1, 2, 3, 4, 5, 6
**Documents:** `sources.md`, `iteration-2` through `iteration-10-findings.md`, `research-synthesis-implementation.md`, `formal-problem-definition.md`, `threat-attack-model.md`, `testbed-architecture.md`
**Exit criteria (all met):** novelty claim tested against the closest available prior art via primary-source read, not just an abstract; tested again via a targeted water/manufacturing sector check; the optimization problem has a precise mathematical statement; the testbed has a verified path for every step of every attack scenario.
**One open item, tracked not blocking:** the full text of `sources.md` #315 (a manufacturing-sector paper) hasn't been read yet — logged in `00-action-items.md` rather than held as a phase gate, since it can be resolved in parallel with Phase B. *Closed 6 October 2026:* #315 was read in full and is not a placement competitor (A4). The same batch of supplied sources closed A8, A9 and A39 and the claims half of A29; CATCH (A33) remains unobtainable.

*Added 16 November 2026:* after Phase A closed, its literature review was extended by a structured search of open indexes with a patent arm (A17, A29). The protocol was fixed before any query (`01-search-protocol.md`, D34), and every record screened is in `01-search-screening-record.md` (D35, D36). No work found threatens the novelty claim. Two papers narrow it (D35), and one patent is proposed as narrowing it, pending your ruling (D36). Phase A's exit criteria are unchanged.

## Phase B — Detailed Design ✅ Complete

Takes each component named in Phase A's system diagram and specifies it in enough detail that it could be handed to someone else to code without further design decisions on their part.

- **Data model** — SQLite schema for `G`, `L`, `P`, and computed scores; how FastAPI reads/writes it ✅
- **Optimization formulation, detailed** — actual pseudocode for the greedy algorithm and the MILP formulation, not just the objective function already fixed in Phase A ✅
- **AI role, detailed** — the actual prompt structure and interface between the optimizer's output and the local LLM, plus the plausibility-scoring-assist component added via D12 ✅
- **Prototype architecture, detailed** — module breakdown and API contract between components ✅

**Original roadmap items covered:** 7 ✅, and deepens 8 ✅, 9 ✅, 10 ✅ beyond their prior "specified but not detailed" state
**Documents:** `02-data-model.md`, `02-optimization-formulation.md`, `02-ai-role.md`, `02-prototype-architecture.md`
**Exit criteria (met):** every box in the testbed architecture's system diagram has a spec concrete enough to start coding against directly.

## Phase C — Build 🔨 In progress

The actual construction: standing up the 7 physical VMs, implementing the graph model and data store, the optimizer, the AI explanation layer, and the FastAPI/visualization frontend. Also includes the plausibility-scoring Colab notebook (D12) — genuinely separate from the rest, since it's a standalone script, not a service.

**Historical (D14) — the first slice, Screen 3, complete and tested (see `phase-c-screen-3.zip`):** the actual SQLite database, built and verified against `02-data-model.md`'s schema (a real gap was found and fixed in the process — `edges`/`conduits` were never seeded, leaving zero graph connectivity; fixed and fed back into that document); a working FastAPI backend (`GET /assets`, `GET /candidates`, `POST /candidates/{id}/confirm`) tested with real requests including validation and error cases; a working React frontend for the plausibility-review screen, builds cleanly. Not yet built: graph_model, the optimizer, `/optimize`/`/runs`/`/explain`, Screens 1 and 2, the Colab notebook itself, and the physical VMs.

**Suggested internal order:** the Colab notebook can happen first, independent of everything else — it only needs the asset/zone list, not a live testbed or database, and its output (confirmed values in `candidate_locations`) is needed before the optimizer has a real `L` to run against. Testbed VMs and graph model/data store next (these can proceed in parallel — the graph model doesn't need live VMs); optimizer after that (developable and testable against the graph alone, before the testbed is fully live — worth starting this early given weekend-hours constraints); AI explanation layer and UI integration last, once there's real optimizer output to explain and display.

**Status as of D24 (28 September 2026).** *Built and verified:* the SQLite database; `graph_model` (betweenness centrality; `Crit(v)` including `ConduitSL`, D20); the optimizer — five implementations sharing one `score()`: greedy, distorted greedy (D23), random, centrality and the exact MILP (corrected in D24); the FastAPI backend with nine endpoints; the React frontend's Screen 3 (plausibility review) and Screen 1 (single-run dashboard); and three scripts — `run_comparison.py`, `sweep.py` and `structure_check.py`. *Not yet built:* the explanation layer `/runs/{id}/explain` (A6, needs Ollama); Screen 2, the sensitivity-sweep comparison view; the Colab plausibility-scoring notebook (A20); and the physical VM testbed (A21, scope under A16).

*Since D24 (added 16 November 2026):* the scoring notebook was written (D26) and run once (A20, 24 October 2026; D31). Screen 3 was rebuilt for the review (D26) and now shows the operating profile (D30). The backend has ten endpoints. Still not built: the explanation layer (A6), Screen 2 and the physical testbed (A21, scope under A16). *[D42, 21 November 2026: the explanation layer is built, and the backend has eleven endpoints. Screen 2 and the physical testbed remain.]* *[D46, 26 November 2026: Screen 2 is built, and the backend has twelve endpoints. The physical testbed remains.]*

**Exit criteria:** every method (random, centrality, and the proposed method with its MILP validation — five implementations since D23) runs end-to-end against the testbed and produces comparable output. *Met against the modelled graph, not yet against a physical testbed* — whether that matters depends on A16 and on the evaluation design chosen under A12.

**Realistic expectation:** the core build (testbed, optimizer, explanation layer, UI) is still very likely the single largest time cost in the whole project — the Colab notebook doesn't change that, it's a small, early, parallel-track item, not a schedule risk of its own. If the core build slips, everything after it slips with it — worth surfacing schedule problems here early rather than discovering them at Phase D.

## Phase D — Evaluation

Run every method against P1–P5 (P5 added by D27) on the comparison grid held in `scripts/sweep.py` (D24), collect Coverage / Early / CritProt / Risk / Cost / runtime for each, run the weight-sensitivity sweep from `formal-problem-definition.md` §5, and produce the comparison tables and charts.

**Inputs frozen (D20–D22a); evaluation code corrected (D23, D24); two input defects corrected before any campaign — Risk and Cost now divided by a fixed K = 4 (D25), and the candidate set re-derived by §4's filters (A32, pending; its rules fixed by D26). Gated on A32, with A35–A38 and A40 settled before the freeze (A41, the one item due before the scoring notebook, was done in D28), then A12.** On the seeded candidate set greedy equals the exhaustive optimum in every cell *by construction* (D25: every attack path meets exactly one candidate). Comparing methods on F alone is implied by optimality and cannot test whether F is a good objective. An evaluation criterion outside F must be chosen — held-out attack paths, input-perturbation robustness, synthetic larger instances or testbed attack simulation — and frozen before the campaign runs.

*[16 November 2026: A32 is done (D31). Nine assets pass Filter 1, and on that set the gain part of F is not modular, so greedy's optimality is no longer by construction (D31, D33); the paragraph above describes the seeded set. A35–A38, A40 and A43 were settled in D33, and the inputs are not frozen yet. The freeze follows the A12, A15 and A16 entries (A32's row), and A12 still has to choose the criterion outside F.]*

*[D37, 16 November 2026: A12 is settled. Leave-one-path-out and an attack simulation are the criteria outside F, with a coverage-only comparator (`03-evaluation-methodology.md`). The freeze follows the re-run's screening and A15.]* *[D38 and D39: both done; the freeze is next.]* *[D40, 19 November 2026: frozen, and every check re-run reproduces D33; Phase D is next.]* *[D41, 19 November 2026: run once, as pre-registered. H1, H2 and H3 are all mixed. Every comparison holds at B = 2. None holds at B = 4, where greedy places three decoys against the comparators' four, and greedy catches no held-out path at B = 1 (`03-phase-d-results.md`). The secondary question, the explanation layer's four counted explanations, remains.]* *[D42, 21 November 2026: the layer is built, and its prompt, model and checks are fixed before the four counted explanations, which run on your laptop.]* *[D44, 26 November 2026: the four counted explanations were made once on 25 November. All four passed both checks first time, and you rated three clear and one partly clear.]* *[D45, 26 November 2026: Phase D is complete. Both questions are answered as pre-registered, and those results stay as recorded. A later change to its inputs, such as tuning, is a separately reported study (D37 item 7).]*

**Original roadmap item covered:** 11
**Exit criteria:** results speak to the primary research question in `formal-problem-definition.md` §8 — including honestly, if they don't support it as strongly as hoped. A negative or mixed result, reported honestly, is a valid thesis outcome; a result quietly reframed to look better than it is isn't.

## Phase E — Thesis Writing

Introduction, Literature Review, Methodology, Implementation, Evaluation/Results, Conclusion.

**This phase starts earlier than its position in the list suggests.** The Literature Review chapter is draftable right now, from the `01-*` files, without waiting for anything else. The Methodology chapter is draftable as soon as Phase B closes. Only the Implementation and Results chapters strictly need Phase C and D finished. Given weekend-hours constraints, drafting these two chapters early — in parallel with Phase C, not after it — is worth doing deliberately rather than defaulting to writing everything at the end.

**Documents:** `05-*` chapter drafts

## Phase F — Defense Preparation & Submission

Guide review cycles, viva preparation, formatting to NFSU's submission requirements, final submission.

**Exit criteria:** submitted and defended.

## Where we are right now

**Update, the challenge and the plan's completed state (2 December 2026, branch `tuning-study`).**
- *At your request,* a separate thread challenged and re-verified the whole study (`data/tuning/handoffs/X-challenge.md`): every number recomputed with its own code, every saved per-network result reproduced by the frozen code. Every verdict holds; one rounding slip was corrected and some sentences of `03-tuning-study-results.md` were made more exact (its §14).
- *The merge waits:* by your decision (20:21 UTC), everything stays on `tuning-study` until it is finalized, and the merge into main is the very last step, done by you. The steps before it are in `03-tuning-execution-plan.md` §6.1. The "Next" line of the update below is superseded by this.

**Update, the tuning study's results (2 December 2026, branch `tuning-study`).**
- *Testing and tuning (T1) is done,* about ten days ahead of the re-plan: the build (D52), the laptop scoring and its validation, the run (B3, D53) and the robustness run (B4, D54), each independently checked.
- *The answer:* re-tuning the five weights did not beat the defaults on 40 unseen networks (no difference detected, 20/9/11, p = 0.15), and the same held with rule-drawn paths (15/15/10, p = 0.42). The default weights stand.
- *After the fact, labelled post hoc:* undirected centrality scored higher than the optimiser on 38 of 40 test networks, and the optimiser higher than random on 32 of 40. The thesis reports it with the framing in `03-tuning-study-results.md` §9 and §11.
- *Written:* `03-tuning-study-results.md` (RP milestone 11). The ready-to-merge check (milestone 12) follows in `data/tuning/handoffs/W.md`.
- *Next:* you merge `tuning-study` into main (`--no-ff`) and sync the three Project Knowledge files that changed (`00-project-index.md`, `00-project-phases.md`, `00-decisions-log.md`); then the thesis (Phase E).

**Update, D51 (30 November 2026, branch `tuning-study`).**
- *Testing and tuning (T1) is under way* as a Claude Code project, run from `03-tuning-execution-plan.md`. Python 3.14 replaces 3.13 (D50).
- *Batch R* built the attack catalogue (`03-attack-catalogue.md`): 22 documented incidents, 12 routes. P5's route has no documented incident and is dropped from the catalogue by your decision; the testbed keeps P5.
- *D51* writes the study's design, with its specification in `03-tuning-study.md` and `data/tuning/plan.json`. No study code exists yet.
- *Next:* stop S1. You decide D51's items marked "proposed", then batch B2a builds the generator.

**Update, D49 (29 November 2026).**
- *D48's five decisions are made, your choices,* each as recommended after you asked for the recommendations to be challenged:
  - the thesis reports every post-hoc number, labelled;
  - A28 says "attack paths built from ATT&CK tactics and techniques";
  - the stale comments in frozen files stay;
  - the tuning study's yardsticks are random's exact expectation with greedy's rank, and the undirected, no-Attacker centrality, with the hidden-path design left to the study;
  - `setup.py` names the restore command on a fresh database.
- *The challenge found one thing larger than D48 said (T6).* On the network the attacks move on, centrality beats greedy on both simulation measures at B = 2–4. So H2's success at B = 2 holds against Phase D's centrality only. This is not a defect, and Phase D's results stand as recorded; the thesis states it.
- *Next:* the testing-and-tuning session, from `03-independent-analysis.md` §5.
- The D48 update below is overtaken where it lists your decisions as next.

**Update, D48 (29 November 2026).**
- *The analysis is done* (`03-independent-analysis.md`).
  - No defect in the frozen code, and Phase D reproduces byte for byte.
  - The verdicts survive every variation tried. Three pre-registered design choices move individual comparisons: random's 30-draw mean, the fixed candidate set in leave-one-path-out, and the centrality definition.
  - The candidate set is the input the results depend on most.
- *One correction:* centrality's fifth hidden path at B = 4 comes from Engineering WS, not Engineering WS-2 (D41 item 3, results §4).
- *The thesis-facing drafts are marked stale* for the thesis chat: the front-matter pack and Chapter 5's plan.
- *Next:* your decisions in D48 item 7, then the testing-and-tuning session, from the report's §5.
- The D47 update below is overtaken where it puts the analysis chat next.

**Update, D47 (29 November 2026).**
- *Three small items settled, your choices:*
  - A19 is closed;
  - A24's assumption, that an emulated decoy can be recognised, is in the threat model, and its Sweep-and-Seek principle is dropped;
  - A28's wording is adopted as the working novelty claim, final after the update search.
- *Two citation errors fixed:* A24 pointed at the wrong source number, and ICSLure's first author is Pironti, not Furfaro.
- *Next:* the analysis chat, with Claude's starter message. Before testing and tuning, nothing else remains.
- The D46 update below is overtaken where it lists A19, A24 and A28 as open.

**Update, D46 (26 November 2026).**
- *Screen 2 is built (D46):* the sensitivity sweep, a third tab in the interface. For one budget it shows the five declared weightings side by side, in six charts and a table of every value. Its button makes the 20 runs it reads.
- *Your choices:* the damage-score route is dropped, and A18 and A33 are closed.
- *A6 is closed (D46):* through the route the Explain button calls, the real model's text passed both checks, twice.
- *Next:*
  1. apply and push D46, then open Screen 2 and run the sweep at one budget (`04-setup-guide.md` §8);
  2. the analysis chat, then the testing-and-tuning chat;
  3. still open before testing and tuning: A19, A24 and A28.
- The D45 update below is overtaken where it lists Screen 2 as next.

**Update, D45 (26 November 2026).**
- *TA-2 is off for now:* your guide says there is no TA-2 for now, and there is no new date. Nothing it gated is affected.
- *Phase D is complete (D45):* its primary question in D41, its secondary question in D44. Those results stay as recorded. Tuning, which changes inputs, is a separately reported study (D37 item 7).
- *What remains, in weekend-units* (`00-project-timeline.md`, rebuilt): about 2 before testing and tuning, 2.5 to 6.5 for testing and tuning, and up to 15.5 after it, mostly the thesis.
- *Next:*
  1. the analysis chat, then the testing-and-tuning chat; Claude gives a starter message for each;
  2. before or after the analysis: the Explain button with the real model (`04-setup-guide.md` §7.7), Screen 2 and the small items in the timeline. Screen 2 comes before the tuning study runs.
- The D44 update below is overtaken where it lists TA-2 as next.

**Update, D44 (26 November 2026).**
- *The four counted explanations are done (D44).* They were made once, on 25 November, 75 seconds after D43's commit. All four passed both checks on the first try, with no failures and no thinking trace, in 8.8 to 10.5 seconds each.
- *Your ratings:* three clear and one partly clear. You rated with Claude's review of each text in front of you, and D44 says so.
- *One limit, to state with the result:* the text for one decoy calls two equal scores "higher", and both checks pass it. They catch invented numbers and machine names, not wrong comparisons.
- *The split:* on a reload after the run, 36% of the model was on the processor and 64% on the graphics card, as D43 expected (D44 item 6).
- *Next:*
  1. TA-2, on 27 November;
  2. after it, the Dashboard's Explain button with the real model (`04-setup-guide.md` §7.7), then the open action items.
- The D43 update below is overtaken where it lists the counted run as next.

**Update, D43 (24 November 2026).**
- *Ollama is set up on your laptop* (on the Windows host, reached from the Kali VM), and the explanation layer's readiness check runs end to end.
- *That check refused the declared model.* The tag `qwen3:4b` is a thinking-only model, so the declared "thinking off" could not hold. On your choice, the declared model is now `qwen3:4b-q4_K_M`, the original Qwen3-4B with both modes. Nothing had been counted, and the change is committed before the counted run, as your pre-registration requires.
- *Next:*
  1. yours: apply D43, then `ollama pull qwen3:4b-q4_K_M`, `check`, `run` once, `ollama ps`, `rate`, and push the results. D44 records the counts;
  2. the TA-2 presentation's explanation slide, from those counts.
- The D42 update below is overtaken where it says D43 records the counts.

**Update, D42 (21 November 2026).**
- *The explanation layer is built (D42).* The Dashboard's new button asks the local model to explain the proposed placement. Every number and machine name in its text is checked against the run, and a template built from the same facts replaces any text that fails. It was tested against a stand-in model; the real model runs on your laptop.
- *Its rules are fixed before the counted run:* the prompt, the model and the two checks are committed with D42, as your pre-registration requires.
- *Next:*
  1. yours: Ollama on Windows, then `scripts/explain_counted.py` check, run once, and rate (`04-setup-guide.md` §7). D43 records the counts;
  2. the TA-2 presentation.
- The D41 update below is overtaken where it lists the explanation layer as next.

**Update, D41 (19 November 2026).**
- *Phase D has run, once, as your pre-registration fixed it (D41).* All three hypotheses are **mixed**:
  - at a budget of two decoys, the composite objective's placement holds every comparison. It catches more hidden paths than centrality, random and the coverage-only optimiser, and at least as many simulated attackers, at least as early;
  - at four, it places three decoys where the comparators place four, and loses every comparison but one;
  - at one, it catches none of the hidden paths;
  - at three, it catches the most hidden paths and the simulated attackers earliest, but slightly fewer simulated attackers than random and the coverage-only optimiser.
- Greedy found the unique best F in all 120 cells and folds, and the MILP agreed. No defect was found. The results, written for a reader new to the project, are in `03-phase-d-results.md`.
- *Your novelty claim's validation clause now reads "evaluated against random and centrality baselines"* (your choice, D41), because the verdicts are mixed.
- *Next:*
  1. the explanation layer (A6), the secondary question;
  2. the TA-2 presentation.
- The D40 update below is overtaken where it lists Phase D as next.

**Update, D40 (19 November 2026).**
- *The inputs are frozen (D40):* `data/freeze/manifest.json` fingerprints the 19 files that feed Phase D, and `scripts/evaluate.py` refuses to run if any of them changes. Every check, re-run on a fresh clone, reproduces D33's numbers exactly.
- *Against D25:* on F, the method's record against centrality is stronger (16 wins on 6 distinct disagreements, where D25 had 5 on 2), on an instance that is no longer trivial. §8's clause 2 is weaker (18 of 20, where D25 had 20), and the close cell at B = 1, δ = 3 is more fragile than D33 estimated. None of this is a Phase D result.
- *Next:*
  1. Phase D, on a fresh clone of the pushed commit (D39 item 5);
  2. the explanation layer;
  3. the TA-2 presentation.
- The D39 update below is overtaken where it lists the freeze as next.

**Update, D39 (18 November 2026).**
- *Your pre-registration is committed (D39):* the hypotheses, the verdict rule, the definitions, how Phase D runs and what is expected are fixed before any Phase D run. You adopted Claude's draft after an independent review checked it against the code; no code changed.
- *Next:*
  1. the freeze (`scripts/freeze.py`) on a clean clone, every check re-run, and the entry against D25;
  2. Phase D;
  3. the explanation layer;
  4. the TA-2 presentation.
- The D37–D38 update below is overtaken where it lists the pre-registration as next.

**Update, D37–D38 (16 November 2026).**
- *TA-2 is on 27 November 2026*, A14's first known date. Your target: the project ready by then; tuning and the physical testbed after it. *[D45: it did not take place, and the guide says there is no TA-2 for now.]*
- *A12 is decided:* leave-one-path-out, an attack simulation from every non-controller foothold and a coverage-only comparator, beside the existing grid, with the research question reworded in your accepted wording. `03-evaluation-methodology.md` fixes it before any run on the testbed. The code is built and checked on a toy network only.
- *A16 is decided:* the physical testbed comes last. *A6:* the explanation layer is built before TA-2.
- *D36's rulings are made*, all as proposed: CN 122339846 A/B and CN 121012683 A narrow the claim (T2), and CN 117675308 A is related (T1).
- *The widened OT-keyword re-run is made and screened (D38):* one more paper narrows the claim, Zhan et al. 2026, no patent does, and the claim survives as worded.
- *Next:*
  1. your pre-registration (A15);
  2. the freeze (`scripts/freeze.py`), every check re-run, and the entry against D25;
  3. Phase D;
  4. the explanation layer;
  5. the TA-2 presentation.
- The D32–D36 update below is overtaken where it lists your D36 rulings and the A12 and A16 entries as next, and where it calls two patents borderline.

**Update, D32–D36 (16 November 2026).**
- *The inputs left open at D31 are settled (D33, 2 November):* A35–A38, A40 and A43, the cost weight ε and Early's endpoint. Greedy places the same decoys as in D31 in all 20 comparison-grid cells, and still beats centrality in 16 with no loss. §8's second clause holds in 18 of 20. The inputs are not frozen yet.
- *Who decides (D32, 30 October):* A12, A15, A16, A17 and A37 are your own decisions, not the guide's, made with written reviews by independent Claude agents. A15 becomes your dated pre-registration entry, committed before any Phase D run. The guide's two post-midsem requests, a simulation and a K-fold-style validation, stand as requirements, and A12 answers both.
- *The structured literature search and the patent sweep have run (A17, A29).* The protocol was fixed before any query (D34, 3 November). The main search found two papers that narrow the novelty claim and none that threatens it (D35, 11 November). The remaining paper runs and the patent arm found no threat either: one patent is proposed as narrowing the claim, and two are borderline (D36, 15 November). A28's draft survives as worded, and no method found becomes a baseline.
- *Next:*
  1. your rulings on D36 item 11, among them whether to run the widened re-run of the OT keywords, which comes before A12 if you accept it;
  2. the A12, A15 and A16 entries: the research question's wording and an evaluation criterion outside F, decided together with the testbed's scope; whether to add an extra comparison, Park & Dagher's greedy rule (D35 item 5) or a coverage-style comparator (D36 item 6); and your pre-registration;
  3. the freeze, every check re-run, and the entry against D25;
  4. Phase D.
- *Outside that order:* A14's dates (TA-1 is still not rescheduled); A28's validation clause, which becomes true only when Phase D runs; and the update re-run of the searches within a month of submission (A17).
- The updates below are overtaken where they list A35–A38, A40 and A43 as next, and where they settle A12 and A15 with the guide (D32).

**Update, D31 (26 October 2026).**
- *A32 is done up to the freeze.*
  - The three blind cards were scored first.
  - The notebook ran once, on 24 October (A20), and its suggestions were imported.
  - All ten cards were reviewed and committed: nine assets pass Filter 1, and PLC-02 fails it.
  - The five new candidates have D22a scores.
- *The first run on the reviewed set is made, and is pre-freeze.* On nine candidates the instance is no longer modular. Greedy equals the exact optimum in all 20 comparison-grid cells, and beats centrality in 16 with no loss.
- *Next, after the midsem on 28 October:*
  1. A35–A38, A40 and A43;
  2. the freeze, every check re-run, and the entry against D25;
  3. A12 and A15 with the guide.
- The text below is as of D30; its statements that the notebook has not run and that the blind cards come next are overtaken by this update.

**As of D30 (18 October 2026).** Phases A and B are complete. Phase C's core computational build is complete and verified — database, graph model, all five optimizer implementations, the API and two of three screens — with the explanation layer, Screen 2 and the physical testbed outstanding. The Colab notebook was written in D26 and has not yet been run.

Phase D's inputs were frozen (D20–D22a) and its evaluation code corrected (D23, D24). D25 then found two input defects before any campaign ran:
- On the seeded candidate set, greedy is optimal by construction.
- Risk and Cost were divided by the budget. They are now divided by a fixed K = 4.

D25 also fixed in advance what the thesis may claim. Phase D is gated on:
1. **A32** — re-deriving the candidate set through §4's filters for every asset (your confirmation in Screen 3), then re-running with the effect recorded. **D26 (3 October 2026) fixed the rules first:**
   - what a candidate is, and how the four scores combine;
   - #40's four-level scale;
   - route A, an AI first pass with three blind cards and written reasons.

   Screen 3 was rebuilt, the scoring notebook was written (not yet run), and the seed no longer pre-judges L, which is empty until your review. Remaining steps, in order: the blind cards; the notebook and import; reviewing the other seven cards; exporting the review; D22a scores for new candidates; freeze and re-run.

   *Added 5 October 2026:* four input questions found while preparing the guide's progress report are also settled before the freeze — A35 (what an edge weight means), A36 (a path's target), A37 (placeholder criticality inputs) and A38 (the missing OT DMZ–Control conduit).

   *Added 6 October 2026,* from the sources you supplied that day: a fifth, A40 — the criticality formula multiplies centrality by damage where the patent it draws on adds them — and a label fix, A41 — T0832's tactic is Impact — which must land before the notebook runs.

   *Added 12–13 October 2026 (D28):* A41 is done, and P2 step 1 now carries T0822, your choice. P freezes, as seeded, when the first blind card is scored. D28 also corrected the repository text that the 6 October sources overturned, including D5's case for weighting operational risk heavily. No number changed. Because D28 changes the seed, the database is rebuilt before the blind cards, and the batch is pushed before the notebook runs.

   *Added 18 October 2026 (D30):* the review restarted from a fresh database. Two earlier fillings of the cards were discarded without being exported.
   - Route A stands: the seven non-blind cards wait for the notebook.
   - The testbed's operating profile was added, so the reviewer and the AI judge from the same facts.
   - Next: pull D30, rebuild the database, and score the three blind cards (A32).
2. **A12** — the research question's wording together with an evaluation criterion that is not F itself.
3. **A15** — agreement with the guide that a mixed result is acceptable.

TA-1 did not take place on 22 September and has not been rescheduled (A14). Phase E's literature-review and methodology chapters can be drafted now.
