# DRAFT — D50, for your decision. Not a repository file yet.

*[B1, 30 November 2026: superseded by D51 in `docs/00-decisions-log.md` and by `docs/03-tuning-study.md`. Kept as the drafts' record.]*

*Committed on branch `tuning-study` as a design draft (30 November 2026). It is superseded by D50 when batch B1 commits it. Where it disagrees with §2 of `docs/03-tuning-execution-plan.md`, the plan governs.*


*Reading copy. Nothing here is committed or runs until you decide. Section 15 lists the choices; after your answer, the final D50 goes into `docs/00-decisions-log.md`, and the generator's rules move into a new specification file, `docs/03-tuning-study.md`.*

---

**D50 — The tuning study is designed before anything runs. It tunes β, γ and δ on 100 generated networks and tests the chosen weights on 100 different ones. The networks come from a declared rule built from the testbed's own asset types, connections and five attack-path shapes, so the testbed is one network the rule can produce. The chosen weights may not make the decoys more exposed than the default weights do. One budget-using variant is declared. Phase D's results and frozen files do not change. 29 November 2026.**

**1. Why, and what it asks.** D37 item 7 and D45 item 2 make tuning a separately reported study, fixed in its own entry before it runs. D49 item 2(d) fixed two of its yardsticks and left the rest to this entry. `03-independent-analysis.md` §5 is its input list.

*The question:* on networks that the tuning never saw, do re-tuned weights for Early (β), CritProt (γ) and Risk (δ), or a declared variant that uses the whole budget, make greedy's placements catch more held-out attack paths and simulated attacks, and earlier, than the default weights? H1–H3's measures judge it, with D49's yardsticks.

**2. What was run before this entry.** None of it computed a measure that the study judges by.
- Phase D reproduced byte for byte on a fresh clone of `c8a402a`: `phase-d.json`'s SHA-256 is `3081026ed338…`, as in D41. The export of the restored review equals the committed file, and all three self-tests pass. *Verified.*
- Both centrality definitions' scores over L on the testbed, to check for ties: under neither is there a tie among the top four. So averaging tied placements (item 7) and Phase D's tie-break place the same decoys at B = 1–4. *Verified.* That is an input property, not an outcome.
- Run time, measured on throwaway random graphs that are not from the generator. No measure was printed. Greedy plus leave-one-path-out, over 125 weightings and four budgets, takes about 0.6 s per network of this size.
- *Disclosure:* Claude designed this knowing Phase D's results, including all 20 cells of the grid (five weightings) in `phase-d.json`, and D48–D49's post-hoc numbers (T1, T2, T6, T9).

**3. The data: generated networks, not the testbed split by foothold.** The study uses 200 networks: 100 for tuning, 100 for testing.
- *The foothold split was considered and rejected as the main data.*
  - The testbed's results under five weightings are already published (`phase-d.json`, D41), and D48–D49 added more. Testing on footholds whose routes are in those numbers would not be testing on unseen data.
  - The split would also be tiny: seven footholds, and leave-one-path-out cannot be split by foothold.
- *Generated networks* give data no one has scored. A12's optional extension and D25 ("broader search-quality claims need a family of instances") already anticipated them.
- *The split:* networks 1–100 tune and networks 101–200 test. The test networks are generated only after the tuning's choice is written to a file. The test step records that file's hash and refuses to run without it.

**4. The generator: the testbed's building blocks with varied counts.** *(Full rules in `docs/03-tuning-study.md` §2; summary here.)*
- *Assets* (counts drawn uniformly):
  - one attacker (External) and one firewall (OT DMZ);
  - 1–2 jump hosts and 1–2 historians (OT DMZ);
  - 1–3 engineering workstations and 1–2 HMIs (Supervisory);
  - 1–3 programmable PLCs, 0–2 RTUs and 0–2 backup switches (Control).
- *Connections:* fourteen rules, one for each kind of connection the testbed records:
  - the firewall connects to every jump host and historian;
  - with probability ½, a leftover firewall rule reaches one workstation, which then takes the OT DMZ's exposure (D33);
  - each jump host connects to the workstations (each pair with probability ½, at least one), and to every HMI, RTU and switch;
  - the workstations share files along a chain;
  - each PLC is programmed by one workstation, and each controller is polled by one HMI;
  - every switch reaches every PLC;
  - each HMI forwards to one historian;
  - each historian is queried by at least one workstation.

  The four conduits are recorded as on the testbed.
- *Declared inputs, all unchanged:*
  - the testbed's SL-T vectors per zone;
  - Damage in equal shares over the controllers (D33);
  - ConduitSL by the edge rule;
  - Crit with weights 0.25 each. Its centrality part stays the frozen directed betweenness that F reads in Phase D; D49's choice of centrality concerns the baseline only;
  - detectability by the frozen rubric's factors for each zone and asset type (`02-detectability-rubric.md`). This gives the testbed's own values by type: firewall 0.78, jump host and historian 0.69, workstation 0.56 (0.72 if exposed), HMI, PLC and RTU 0.62, switch 0.56.
- *Attack paths:* the five shapes of P1–P5, placed on the network's own assets:
  - engineering-workflow sabotage: workstation, workstation, PLC, PLC, HMI;
  - protocol-specific impact: jump host, RTU, RTU, RTU;
  - reconnaissance: firewall, exposed workstation;
  - data collection: workstation, historian, workstation;
  - alternate conduit: jump host, switch, switch, PLC.

  Each network gets one path of every shape it can hold, then 0–2 more. Every move uses a recorded connection, as D30 requires. The first and fourth shapes always fit, so every network has at least two paths.
- *Candidate set:* every asset on at least one path, the attacker excluded. That is Filter 1's path rule (D26). The other three criteria count as passed, as they did for every on-path asset of the testbed (D31).
- *The testbed is one possible output.* With its counts and choices, the rules give exactly its 18 connections, P1–P5, its nine candidates, its risk values and its Crit. A self-test checks this.
- *Seeds:* network k is drawn with Python's `random.Random(50000 + k)` in the pinned CPython 3.13. Self-tests use seeds from 90001 on, so no study network exists before the run.
- *What the rule assumes* is the testbed's design. The results speak to this family of networks only (item 14).

**5. What is tuned, and how the setting is chosen.**
- *Tuned:* β, γ and δ, each in {0, 0.5, 1, 2, 3}: 125 weightings.
- *Held fixed:*
  - α = 1, because scaling every weight together changes no placement, so α can be the unit;
  - ε = 0.1, because Cost changed no placement on the testbed (T9);
  - K = 4: it only rescales δ and ε (D25), and D25's rule gives 4 again for budgets 1–4;
  - the criticality weights (T5).
- *Budgets:* B = 1–4, as in Phase D.
- *The score of one weighting on one network:* for each budget, the average of three measures of greedy's placement:
  - held-out paths caught, as a share of the paths;
  - simulated detection;
  - simulated earliness.

  These are averaged over the four budgets, so the score runs from 0 to 1. The three measures are H1–H3's.
- *Exposure:* F's own Risk term, the sum of the placed decoys' detectability divided by K, averaged over the four budgets.
- **The exposure cap.** H1–H3's measures do not count detectability. A lower δ lets greedy place more decoys, and riskier ones, which can only help on those measures. Tuned freely, the search would therefore be expected to drive δ to 0, and that would show the measures' blind spot, not a better objective. So the chosen weighting is the one with the highest average score over the tuning networks, among those whose average exposure there is no higher than the default weights'. The default weights always qualify. Ties within 10⁻⁹ go to the weighting nearest (1, 1, 1) by the sum of absolute differences, then to the smallest (β, γ, δ) in that order.
- *Reported beside it, as secondary:* the best weighting without the cap, "the risk-blind choice".
- *No refinement:* the grid is not searched more finely around the winner.

**6. One declared variant that uses the budget: greedy, filled by centrality.**
- *Rule:* run greedy. If it places fewer than B decoys and candidates remain, fill the remaining slots with the remaining candidates of highest betweenness, using D49's primary definition (undirected, no Attacker node). Where candidates tie at the cut-off, every completion is equally likely, and the measures are averaged.
- It is run at the default weights and at the chosen weights. It has no parameter, and nothing in it is tuned.
- *Why this one:* T3's mechanism. Once P is caught at its first steps, F values nothing more, so greedy stops. Centrality is the yardstick that reads the network beyond P.
- *Rejected:*
  - (i) Filling by F, that is, adding the best negative-gain decoy. Once P is caught, every gain term is flat, so the extra decoys would be chosen by detectability alone.
  - (ii) A route-coverage term in F. Any route set F could read either repeats P's entries, which is Early again, or overlaps the simulation's own routes, which would score the method on what it optimised. It would also add a weight to tune.
- *Known in advance, by construction:* the filled placement contains greedy's. Adding a decoy never lowers detection, earliness or held-out hits, so on every measure the variant scores at least as well as greedy. The question is therefore how much more it catches, how it stands against the comparators, and at what added exposure. It is not a test against greedy.
- *Disclosure:* the fill rule was chosen knowing that undirected centrality is strong on the testbed's simulation (D49, T6). It is judged only on networks no one has seen.

**7. The measures and yardsticks.**
- *Measures:* H1–H3's, as Phase D's code computes them:
  - held-out interceptions (leave-one-path-out);
  - simulated detection and earliness, on the primary population: footholds are every asset except the attacker and the controllers; objectives are the controllers and path targets; slack 1; routes on the undirected network without the attacker; every foothold–objective pair weighs the same.
- *Comparators:*
  - *Centrality,* undirected without the Attacker node (primary, D49), with Phase D's directed form, Attacker node included, beside it. Each places its top B. Ties at the cut-off are averaged, as the coverage-only comparator's are (D37). On the testbed this gives Phase D's placements at B = 1–4 (item 2).
  - *Random:* its exact expectation, every placement of B candidates equally likely, computed by enumerating them all (at most C(17, 4) = 2,380 per budget, so enumeration is practical for every network). Greedy's rank among all placements is reported, as D49 requires.
  - *Coverage-only,* ties averaged (D37).
- *The hidden-path test, both forms (D49):*
  - *per-fold* (primary here): each fold's candidates are the assets on its training paths, for every method, greedy included. A generated network's candidate set comes from the path rule, so a path hidden from the optimiser is hidden from the candidate rule too: hidden from everyone;
  - *fixed:* Phase D's form, where the path was hidden from the optimiser but known to the reviewer.

  Greedy never places an asset on no training path, so its placements differ between the forms only where equal gains are broken by scan order. The comparators lose the hidden path's own assets. For centrality and random that can only lower their catches (shown in `03-tuning-study.md` §4); for the coverage-only comparator it likely does.
- *Not carried over:* the slack-0, slack-2 and documented populations, distorted greedy, the MILP (the exhaustive check in item 9 replaces it), and the coverage-only greedy form. They are Phase D's secondary reports, not H1–H3's measures.

**8. The verdict, the margin and the stopping rule.**
- *Primary verdict: the chosen weights against the default weights,* on the 100 test networks. For each network, D = score(chosen) − score(default). The test is a two-sided exact sign test, at 0.05, over the networks where |D| > 10⁻⁹:
  - **improves:** p < 0.05, more networks improve than worsen, and the test networks' average exposure is no higher than under the default weights;
  - **improves, with more exposure:** as above, but the average exposure on the test networks is higher;
  - **worsens:** p < 0.05, and more networks worsen;
  - **no difference detected:** otherwise. This includes the case where the tuning chooses the default weights, since then every D is 0.

  It is reported with:
  - the counts of networks better, equal and worse;
  - the mean and median D, and a 95% interval for the median that needs no seed;
  - average exposure and decoy counts under each weighting;
  - the same counts for each of the three measures and each budget, without tests.
- *Secondary verdict:* the risk-blind choice against the default weights, by the same rule, labelled secondary.
- *H1–H3 on every test network, reported, no verdict.* Phase D's rule is applied per network: a hypothesis holds at a budget if every comparison holds; it is supported at all four, not supported at none, and mixed otherwise. It is applied to greedy at the default, chosen and risk-blind weights, and to the filled variant at the default and chosen weights. The primary yardsticks are used, with Phase D's centrality and the fixed candidate set beside them. Reported as the number of networks in each class, and wins, ties and losses for each comparison.
- **No margin.** A difference counts if it exceeds Phase D's numerical tolerance, 10⁻⁹.
  - Every measure is exact, and the verdict counts across 100 networks, so one network's small difference is one vote.
  - A practical-equivalence margin would be a number with no basis in the project.
  - Magnitudes are reported beside every count, and so is the number of losses smaller than 0.01, which gives the margin view without making it a rule.
- **Stopping rule:** a fixed design, run once.
  - The 200 networks come from the declared seeds.
  - Tuning comes first, and its choice is written and hashed before any test network is generated. The test and the testbed check follow.
  - No network is added, dropped or re-drawn, the grid is not refined, and nothing is re-run because of a result.
  - *A defect,* meaning code that does not do what this entry and `03-tuning-study.md` say, is handled as D39 item 1: its own entry, a fix, a new freeze, both runs reported, and the corrected run is the result.

**9. Also reported (no verdict).**
- *Greedy against the exhaustive F-optimum* on every test network, at the default and chosen weights: how often it is optimal and unique, and its largest shortfall. On one testbed greedy was optimal everywhere (D41). This is the family D25 said a search-quality claim needs.
- *How often greedy stops early,* and the decoys and exposure the filled variant adds.
- *The networks themselves:* how many assets, candidates, paths, routes and pairs, how often each path shape occurs, and how many networks are duplicates.
- *The testbed check, labelled as seen data.* It uses Phase D's frozen inputs, with greedy at the default, chosen and risk-blind weights, the filled variant, the comparators with D49's yardsticks, and both hidden-path forms.
  - It is not a test of the tuning, because the testbed's results under several weightings are known.
  - It changes no Phase D result (D41, D45).
  - Its default row is Phase D re-scored with D49's yardsticks, post hoc.
- *A12's optional extension:* the default-weights results on the 100 test networks are also what A12's optional extension asked for. That is the frozen weights, rubrics and K on further networks, declared before any runs, with every network reported. Here it is under D49's yardsticks rather than Phase D's. Whether the thesis presents it that way is yours to decide after the run.

**10. Expectations, stated before any run.**
1. The risk-blind choice sets δ = 0 or close to it (likely; the reason is in item 5).
2. The exposure cap binds: the chosen weighting's tuning exposure sits near the default's (likely).
3. Greedy stops early at B = 3–4 on many networks, as on the testbed (T3; likely), because paths share entry assets by construction. Workstations start the first and fourth shapes, and jump hosts the second and fifth.
4. At B = 1 greedy often catches no held-out path (T3; likely).
5. Under the per-fold form, centrality and random catch no more held-out paths than under the fixed form (certain in direction), and the coverage-only comparator likely fewer.
6. On the primary verdict, no expectation is stated: it is open.

**11. What the thesis may claim, fixed now.**
- *Improves:* on networks from this rule, weights tuned on other networks from it improved greedy's placements on H1–H3's measures, without more average exposure. The chosen weights are reported. It may not claim that they suit a real plant, or that they improve the testbed (seen data).
- *Improves, with more exposure:* the same, with the qualifier that the gain came with more exposure.
- *No difference detected:* tuning β, γ and δ within this grid did not detectably improve on the defaults for this family.
- *Worsens:* the tuning over-fitted its networks.
- *The filled variant:* how much more it caught, against which comparators, and at what added exposure. It may never be presented as better than greedy as a finding, since that holds by construction.
- *Always:* Phase D's results (D41, D44) stay the pre-registered answer, and nothing here corrects them.

**12. Freeze and order of work.**
- *Its own manifest,* `data/freeze/tuning-manifest.json`. On a fresh clone of the build commit, the study's freeze step writes the SHA-256 of:
  - the study's code;
  - every frozen Phase D file it imports or reads: `src/graph_model/`, `src/optimizer/`, `src/evaluation/`, `src/plausibility/`, the schema, the seed, the committed review and `requirements.lock`.

  The study refuses to run if any differs.
- *Untouched:* `scripts/evaluate.py` and `data/freeze/manifest.json`, which stays Phase D's record. No frozen Phase D file changes, so their stale comments stay (D49(c)).
- *Order, in three batches:*
  1. This entry, with `docs/03-tuning-study.md`, committed before any code exists.
  2. The build (D51): the generator, the study's code and its self-tests. These run only on toy networks, the testbed and self-test seeds. D51 records the measured run times. A design problem found while building is recorded there as a pre-run amendment, before anything runs, as D43 did.
  3. The freeze and the run (D52) on a fresh clone of the pushed build commit, then the results file and `docs/03-tuning-study-results.md`, whichever way they go.

**13. Size.**
- *Your time:* deciding this design, about 0.25 WU; applying the three batches, about 0.25 in all; reading the results and deciding what the thesis reports, 0.25–0.5. In total about 0.75–1 WU, inside T1's 1–2 (`00-project-timeline.md`). The build and the runs are Claude's, in its own workspace; nothing needs your machine.
- *Run time:* the tuning takes about 1–3 minutes (100 networks × 125 weightings × 4 budgets) and the test about 1–3 minutes. The testbed check takes seconds. Each runs as its own command, well inside the 10-minute limit per command, and D51 records the measured times. *Estimated, likely.*

**14. Limits of the design, stated now.**
- *The generator is the study's main assumption.* It comes from one testbed, designed by the people who test it, so T9 carries over.
  - The five path shapes are fixed, and paths always start at a workstation, a jump host or the firewall.
  - Its counts and probabilities are declared choices, and their effect on the result is not measured.
- *No review:* L comes from the path rule, so T4's anchored review is not reproduced. T7 carries over: a touch counts as a detection.
- *Greedy's frozen tie-break* follows asset order, which the generator fixes by type: attacker, firewall, jump hosts, historians, workstations, HMIs, PLCs, RTUs, switches. That is the testbed's own asset order.
- *The score weighs the three measures equally.* Another mix could choose other weights.
- *One study, one run:* its numbers are for this rule, grid and split.

**15. Decisions for the user.**
- (a) Data: 200 generated networks from item 4's rule, 100 tuning and 100 test, rather than the testbed split by foothold.
- (b) Tuned: β, γ and δ over {0, 0.5, 1, 2, 3}, with α, ε, K and the criticality weights fixed.
- (c) The exposure cap (item 5), with the risk-blind choice reported beside it. The alternatives are no cap, or δ held at 1 with only β and γ tuned.
- (d) The variant: greedy filled by centrality. The alternatives are none, or filling by F.
- (e) Hidden-path test: per-fold primary on generated networks, fixed beside it. The alternatives are fixed primary, or both required.
- (f) No margin, with sub-0.01 losses counted. The alternative is a declared margin of 0.01.
- (g) The verdict rule of item 8.
- (h) Its own manifest; `evaluate.py` untouched.
- (i) The order of item 12: this entry committed alone, before any code.

**16. Made with this entry** (planned): this entry; `docs/03-tuning-study.md`, new (category Evaluation, 💾 Offline; builds on `03-independent-analysis.md` §5, `03-evaluation-methodology.md` and D49; feeds the build, the run and the Results chapter); `00-project-index.md` (its row; 46 files); `00-project-phases.md` and `00-project-timeline.md` (T1 under way). No new sources: no external work is load-bearing for this design, which rests on the project's own rules and decisions.

*Status: drafted by Claude on 29 November 2026 for the user's decision; nothing has run on any generated network. Reference: D25, D26, D30, D31, D33, D37, D39, D41, D45, D49, `03-independent-analysis.md` §5 and T1–T9, `03-evaluation-methodology.md`, `02-detectability-rubric.md`, `threat-attack-model.md`, `data/seed.sql`, `src/evaluation/`, `src/optimizer/`.*
