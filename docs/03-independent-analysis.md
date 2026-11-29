# Independent Analysis — before testing and tuning (D48)

An adversarial review of the whole project, made to find what an examiner would find before testing and tuning begin. It was run on 29 November 2026 against commit `fb40849` (D47), on a fresh clone, and assumes no earlier session was right. Recorded in D48.

**Corrected and extended in place by D49** (29 November 2026), after the user asked for the batch-2 recommendations to be challenged. The changes are to O2, T1, T6, §1, §3, §5 and §6, and each is marked D49. The largest is T6, which understated its effect and is now ranked the most consequential threat.

**Line numbers** refer to commit `fb40849`, before D48's notes were added.

**What is in it.** Findings ranked by severity (§2), the claims checked against the evidence (§3), reproducibility (§4), inputs for the testing-and-tuning session (§5) and the fixes (§6).

**Post hoc.** Sections 2 and 3 quote numbers computed in this analysis, in memory, after Phase D's results were known. They come from the frozen code, imported unchanged, with one input or definition varied at a time. They are exploratory. They do not change Phase D's results (D41, D44), which stay the pre-registered answer, and none of them may be reported as a corrected result. `idecop-analysis-check.py` (handed over with D48, outside the repository) recomputes them read-only, with one exception: the verdicts in T5 for changed criticality weights or components. It recomputes the placement counts for those, and a change in criticality can move a verdict only by moving greedy's placements. The user re-ran the script on his Kali VM on 29 November 2026, and every figure matched.

Category: Evaluation. Storage: 💾 Offline. Builds on `03-phase-d-results.md`, `03-evaluation-methodology.md`, `formal-problem-definition.md` and `data/results/`. Feeds the testing-and-tuning session, the thesis's Results and threats-to-validity sections, and A28.

## 1. In plain terms

- **No defect.** The frozen code does what the specification and the pre-registration say, and Phase D reproduces byte for byte on a fresh clone. *Verified.*
- **The verdicts are sound, but some of the counts behind them are fragile.** All three hypotheses stay mixed under every variation tried. Which budgets hold, though, and several wins and losses, depend on choices the pre-registration fixed without testing their effect:
  - the random comparator's mean of 30 draws is compared as if exact (T1);
  - the hidden-path test lets the comparators place decoys that exist only because of the hidden path (T2);
  - the centrality baseline is computed on a different network from the one the simulation walks (T6). *D49: this is the most consequential of the three. On the network the simulation walks, centrality beats greedy on both simulation measures at B = 2–4, so H2's one strict success, at B = 2, depends on Phase D's definition.*
- **The input the results depend on most is the candidate set**, and most of it came from a review in which the reviewer saw the AI's answers first (T4). Damage, the criticality weights and the detectability scores barely matter (T5).
- **The thesis-facing drafts describe a different project from the one that ran** (O1, I5), and one statement in the results misreads the data (I1).

## 2. Findings, ranked by severity

Severity order: defect, overclaim, inconsistency, threat to validity, nit. Effort is in weekend-units (WU). 🎓 marks a finding for the thesis chat.

| ID | Severity | Finding | Confidence | Effort |
|---|---|---|---|---|
| — | Defect | None found in the frozen code | verified | — |
| O1 | Overclaim 🎓 | The front-matter pack's abstract and contributions describe a virtualised testbed, weighted centrality and an F-based comparison, and state no result | verified | 0.25 |
| O2 | Overclaim 🎓 | "ATT&CK-grounded attack paths": 4 of the 18 seeded steps carry no technique ID, including both steps of P3. *D49: every step carries an ATT&CK tactic; A28 is now qualified* | verified (facts); likely (wording) | 0.05 |
| O3 | Overclaim | `formal-problem-definition.md` §1: "confirmed nobody else does algorithmically", citing an unconfirmed source that is itself the closest occupant | verified | 0.02 |
| O4 | Overclaim 🎓 | The secondary question asks why each position was chosen; the texts say what each decoy catches | likely | 0 |
| I1 | Inconsistency | `03-phase-d-results.md` §4 and D41 item 3 credit centrality's fifth hidden path at B = 4 to Engineering WS-2; it is Engineering WS, catching P1 and P4 | verified | 0.05 |
| I2 | Inconsistency | README: the section titled "Current comparison" holds historical numbers, and its guarantee part calls them current | verified | 0.05 |
| I3 | Inconsistency | `formal-problem-definition.md` §5, §7 and §8 quote the four-path instance's figures as the "frozen" instance's, and D25's "20 of 20" without D40's 18 | verified | 0.05 |
| I4 | Inconsistency | Wall-clock time is promised as a comparison metric and never measured | verified | 0.05 |
| I5 | Inconsistency 🎓 | `05-thesis-structure.md` Chapter 5: "blocked on Phase D", and its plan omits H1–H3 | verified | 0.05 |
| I6 | Inconsistency | `03-evaluation-methodology.md` §5 says `evaluate.py` applies the "supported (ties only)" label; it never emits it | verified | 0.02 |
| I7 | Inconsistency | Stale comments in five frozen files | verified | 0 (leave) |
| I8 | Inconsistency | `sources.md` #231 and #330 are one paper under two numbers and two author lists | verified | 0.02 |
| T1 | Threat 🎓 | The random comparator's 30-draw mean is compared at 10⁻⁹; three of its twelve default-weight comparisons turn on the seed. *D49: greedy's rank among all random placements added* | verified | 0.25 |
| T2 | Threat 🎓 | Leave-one-path-out keeps L fixed, so comparators can place decoys justified only by the hidden path; without that, H1 holds at B = 2–4 | verified (post hoc) | 0.25 |
| T3 | Threat 🎓 | H1's zero at B = 1 and the three-decoy stop at B = 4 follow from the path set's structure, not from F | verified | 0 |
| T4 | Threat 🎓 | The candidate set is the most load-bearing input, and most of it came from an anchored review | verified (sensitivity); unconfirmed (whether any card would differ) | 0 |
| T5 | Threat | Filter 2, the criticality weights and Damage are not load-bearing: no verdict class moves | verified (post hoc) | 0 |
| T6 | Threat 🎓 | Centrality is computed on the directed graph with the Attacker node; the simulation walks the undirected graph without it. No decision governs this. *D49: the most consequential threat. On the undirected graph centrality beats greedy on both simulation measures at B = 2–4, which removes H2's one strict success* | verified (post hoc) | 0.1 |
| T7 | Threat 🎓 | A touch counts as a detection, yet greedy's first decoy, the DMZ Jump Host, is rated Mostly No on malice fidelity | verified | 0 |
| T8 | Threat 🎓 | The explanation layer's asset check allowed all nine candidates at B = 2–4; the number check passes misattributed values | verified | 0.5 (optional third check) |
| T9 | Threat | One instance, and inputs set by the same person who built the test; measured influence of each term | verified | 0 |
| N1 | Nit | The redundant D47 note in the threat model's three-paths bullet (the user's) | verified | 0.01 |
| N2 | Nit | `solve_milp` reports OPTIMAL even when CP-SAT stops at its time limit | verified | frozen |
| N3 | Nit | `distorted_greedy` places a decoy at budget 0 | verified | frozen |
| N4 | Nit | `setup.py`'s closing message does not say to restore the committed review | verified | 0.02 |
| N5 | Nit | `05-thesis-structure.md` §8 item 3 still recommends a re-run that D38 made | verified | 0.01 |
| N6 | Nit | Results §1: at B = 3 greedy is "earlier than every comparator", except the coverage-only greedy form, which ties | verified | 0.01 |

### Defects

**None.** Each part of the frozen code was read against `formal-problem-definition.md` §5, `03-evaluation-methodology.md` §2–§5 and D39:
- `metrics.score` computes Coverage, Early, CritProt, Risk and Cost exactly as §5 defines them;
- the MILP's linearisation matches `metrics.score`: z picks the earliest placed decoy because its coefficient is largest there;
- greedy, distorted greedy (Harshaw et al.'s Algorithm 1, the distortion (1 − 1/k)^(k−i−1)), centrality and random match §7 and the methodology;
- `holdout.py`, `simulation.py`, `comparators.py` and `evaluate.py` implement D39 items 3–5: the folds, the footholds (seven), the objectives (five), the slack, the pair weights, detection at the foothold, the comparators' fixed B, and the verdict rule.

Two departures have no effect on any result: I6 (a label never emitted) and N2 (a status label).

### Overclaims

**O1 🎓 — The front-matter pack describes a different project.** `05-front-matter-pack.md`:
- *Testbed:* "evaluated … on a multi-zone virtualised testbed" (line 20) and "an eleven-node, four-zone virtualised testbed" (line 30). Phase D ran on the modelled network; the VMs are A21, unbuilt.
- *Centrality:* "weighted network centrality" (lines 28, 160). It has been unweighted since D33 (A35).
- *Paths:* "verified MITRE ATT&CK for ICS techniques" (line 28); see O2.
- *Prior art:* "effectively absent for multi-zone OT architectures" (line 30). The structured search found five works that narrow the claim (D35–D38). D47 fixes the claim's wording.
- *Contributions 4 and 5* (lines 162–163): "a representative multi-zone testbed", and an empirical comparison "across a parametric sweep of objective weights". On F greedy cannot lose here (D24). Phase D's answer is H1–H3, all mixed, and no draft states it.
- *Lists:* figure 4.2 says ten tables (there are twelve); figure 4.6 is "pending build" (built, D46); figures 5.1–5.5 and tables 5.2–5.4 are F-based or wall-clock (I4).
- *Its drafting note* still says "Phase D has not run" (line 14).

*Fix:* batch 1 marks the file stale (D48 note). The thesis chat rewrites the abstract and contributions from `03-phase-d-results.md` §10, D44 item 7 and D47's claim. *Effort:* 0.25 WU, thesis chat.

**O2 🎓 — "ATT&CK-grounded attack paths."** In `data/seed.sql` (lines 39–69), 4 of the 18 steps have `technique_id` NULL: P1 step 3, P2 step 2, and P3 steps 1 and 2. So the reconnaissance path P3 carries no ATT&CK technique at all. P1's steps 1–2 carry Enterprise IDs (T1091, T1203), not ICS ones.
- *Where it is said:* A28's working claim ("the interception stage along ATT&CK-grounded attack paths"), `threat-attack-model.md` line 3 ("grounded in MITRE ATT&CK IDs verified directly"), `02-system-flow.md` §9 ("verified MITRE ATT&CK for ICS techniques") and the abstract.
- *Already known:* D28 and A38 record the four missing IDs. But no statement of the claim carries the qualifier.
- *Read strictly,* "ATT&CK-grounded" fails for P3; read as "grounded in ATT&CK-documented scenarios", it holds for four of five paths.
- *Fix:* do not change the seed. It is frozen, and its step labels are in the review's context hashes (D30), so a change would refuse the restore. Batch 1 qualifies line 3 and §9. A qualifier in A28's wording is your call (batch 2), for example "attack paths built from ATT&CK techniques (14 of 18 steps carry an ID; P3's reconnaissance steps none)".
- *D49: corrected.*
  - *The gap is narrower than stated above.* Every one of the 18 seeded steps carries an ATT&CK tactic, P3's included (Initial Access, Discovery). The four lack only a technique ID, so "no ATT&CK technique at all" is true of P3 only at the technique level, and "read strictly" overstated the gap.
  - *The labels affect no number.* Technique labels enter neither F nor the evaluation; they appear only on the review cards and in the AI's prompt.
  - *The decision (D49 item 2(b), the user's).* A28 now reads "…along attack paths built from ATT&CK tactics and techniques…", which holds for all 18 steps, and the thesis states the gap. The example wording above is superseded. A wording naming "ATT&CK for ICS" would not fit either, because P1's first two steps carry Enterprise techniques.

**O3 — An old prior-art sentence in the specification.** `formal-problem-definition.md` §1 (line 18) says zones and conduits as structural inputs are "the specific thing the literature review (sources 231–232, 269) confirmed nobody else does algorithmically".
- #231 is a procedural paper, and #232 is vendor guides.
- #269 is 🟡, and `sources.md` calls it "the closest thing found anywhere to someone formally reasoning over attack paths using 62443 zone/conduit structure".
- The A17 search (D35–D38) narrowed the claim, and D35 limited the numeric-input clause to a deception-placement objective.
- *Fix:* batch 1 adds a note pointing to A28's working claim.

**O4 🎓 — What the explanation layer shows.** The secondary question (§8) asks whether a local model can explain "why each l … was selected".
- The four texts say which paths each decoy catches and at which step. None says why one position beat another under F. The B = 4 text does not say why only three decoys were placed, though its facts say so (D44 item 5).
- D44 item 7 already forbids claiming the explanations accurate in general.
- *Fix:* the thesis answers the question as "partly", and states T8 with it.

### Inconsistencies

**I1 — Centrality's fifth hidden path at B = 4.**
- *The statements:* `03-phase-d-results.md` §4 (line 77) says "Centrality's four decoys include Engineering WS-2, so it catches P3 too: five of five". D41 item 3 (decisions log, line 1569) says the comparators' "fourth decoy catches more: centrality's includes Engineering WS-2, which catches held-out P3".
- *The data* (`phase-d.json`, default weights):

  | B | Centrality's placement | Hidden paths it catches |
  |---|---|---|
  | 2 | OT Firewall, DMZ Jump Host | P2, P3, P5 |
  | 3 | + Engineering WS-2 | P2, P3, P5 |
  | 4 | + Engineering WS | P1–P5 |

- *What is wrong:* the OT Firewall has caught P3 since B = 2 (as §6 of the same file says). Centrality's fourth decoy is Engineering WS, and it adds P1 and P4.
- *Effect:* none on any number or verdict.
- *Fix:* batch 1, with notes in both places.

**I2 — README.** The section "Current comparison — read the caveats" (line 72) holds only legacy-set numbers after its D33/D40 note. Its subsection on the guarantee says:
- "enumerates all 32 subsets of L" (line 104): now 512;
- "30 monotonicity and 57 submodularity violations on the current four-path instance" (line 106): the current, five-path instance gives 516 and 17,638 under the pre-D20 mean (`structure_check.py`, re-run);
- "beaten by plain greedy in 3 of the 20 cells" (line 113): 0 of 20 on the reviewed set (D31, D33, D40).

*Fix:* batch 1 adds notes. A rename of the heading is not made, so that links keep working.

**I3 — `formal-problem-definition.md`.**
- §5 (line 154) and §7 (line 177) quote 30 and 57 violations "on the frozen four-path instance". Since D40, "frozen" means the five-path instance, where the figures are 516 and 17,638.
- §8's D25 note (line 193) says clause 2 "now holds in 20 of 20 cells", with no note that D40 measured 18 of 20.
- *Fix:* batch 1 adds notes. The same figure sits in a comment in frozen `metrics.py` (I7).

**I4 — Wall-clock time.**
- *Promised:* §7 (line 181) says the methods are "compared on: Coverage, Early, CritProt, Cost, and wall-clock computation time". `00-glossary.md` (line 171) calls it "one of the comparison metrics", and figure 5.5 plans a chart of it.
- *Delivered:* D39 does not pre-register it, and Phase D did not measure it. `solve_milp` records CP-SAT's time, but no script reports it.
- *Fix:* batch 1 adds notes. The thesis reports timings as descriptive only, measured outside Phase D, or drops the metric.

**I5 🎓 — The Results chapter's plan.** `05-thesis-structure.md` Chapter 5 (lines 111–122) is "blocked on Phase D", and its sections are the F-based grid, the sweep and the optimality gap. The pre-registered evaluation, H1–H3, is missing: hidden paths, the simulation and the coverage-only comparator. *Fix:* batch 1 adds a note pointing to `03-phase-d-results.md`'s structure. The thesis chat replans the chapter.

**I6 — The "supported (ties only)" label.** `03-evaluation-methodology.md` §5 (line 95) says a supported verdict with no win is labelled "supported (ties only)", "the rule `scripts/evaluate.py` applies". But `classify()` (`evaluate.py` lines 147–148) returns only supported, mixed or not supported. No hypothesis was supported, so nothing changed. *Fix:* batch 1 adds a note that the label is applied when results are written up, from the tallies (D39 item 5).

**I7 — Stale comments in frozen files.**
- `scripts/sweep.py` header (lines 17–21, 50–58): 5 / 15 / 0; clause 2 "in all 20"; "no declared cell declines". The script prints 16 / 4 / 0 and 18 of 20.
- `src/optimizer/baselines.py`, `distorted_greedy` (lines 130–142): "beaten by plain greedy in 3 of the 20 cells". It is 0 of 20.
- `src/optimizer/metrics.py` (lines 89–93): "the frozen four-path instance".
- `src/optimizer/milp.py` header: "|P| … 3 in this project's testbed" (marked as history).
- `data/seed.sql` P4 comment (lines 55–58): Dragonfly 2.0 as T0811's procedure example. D34 found Duqu is the only one.

Behaviour is unaffected. *Fix:* leave them, because editing a frozen file changes its hash, and D45 item 2 requires an entry and a new freeze. Correct them at the tuning study's own freeze if one is made. Your call (batch 2).

**I8 — One paper, two source numbers.** #231 and #330 are both "Security Aspects of Zones and Conduits in IEC 62443", *J. Cybersecurity and Privacy* 6(2):52.
- #231 says "Jaatun et al."; #330's heading says "Sæther, Sørensen et al.", corrected to Jaatun et al. only in its update line of 6 October.
- #54, "Jaatun et al. — IEC 62443 zones/conduits implementation guidance" (🔴), may be the same work. *Unconfirmed.*
- *Fix:* batch 1 adds cross-reference notes. The thesis cites one reference.

### Threats to validity

**T1 🎓 — The random comparator is noisy, and it is judged as if exact.**
- *The design:* D39 fixes random as the mean of 30 placements drawn with seed 42, compared with greedy at 10⁻⁹.
- *The noise:* one placement's held-out hits have a standard deviation of 0.47–0.64, and its detection 0.06–0.08. So the 30-draw mean carries a sampling error far larger than the margins it decided.
- *The alternative:* the exact expectation, every placement of B candidates equally likely, needs at most C(9, 4) = 126 placements. That is the argument §3 gives for enumerating the simulation exactly ("no random draw and no seed").
- *Post hoc,* default weights:

| Comparison | Greedy | Seed-42 mean | Exact expectation | Outcome differs from seed 42's in |
|---|---|---|---|---|
| B = 3, detection | 0.6923 | 0.7159 (loss) | 0.6945 (loss, by 0.002) | 93 of 200 seeds |
| B = 4, held-out hits | 4 | 4.10 (loss) | 3.93 (win) | 152 of 200 seeds |
| B = 4, earliness | 0.5833 | 0.5913 (loss) | 0.5623 (win) | 183 of 200 seeds |

  The other nine comparisons against random keep their outcome in at least 193 of 200 seeds.
- *Effect on the verdicts:* none, against the exact expectation. All three stay mixed at the same budgets, because centrality still wins at B = 4.
- *Effect on the counts:* H1's tally would read 5 / 0 / 3, not 4 / 0 / 4, and H2's 10 / 2 / 4, not 9 / 2 / 5. Under other seeds H2 would also hold at B = 3, in about half of them.
- *For the thesis:* "random catches 4.10" (D41 item 2) and "random detected more at B = 3 and 4" (D41 item 4) describe seed 42's draw, not random placement. Results §1's "69% against 72%" is against an expectation of 69.45%.
- *The pre-registered results stand as recorded.*
- *D49, post hoc: the mean hides the spread.* Greedy's rank among every placement of B candidates, at default weights, counts how many placements score above, equal to and below greedy:

  | B (placements) | Held-out hits | Detection | Earliness |
  |---|---|---|---|
  | 1 (9) | 9 / 0 / 0 | 3 / 1 / 5 | 1 / 1 / 7 |
  | 2 (36) | 0 / 1 / 35 | 13 / 1 / 22 | 3 / 1 / 32 |
  | 3 (84) | 2 / 26 / 56 | 36 / 1 / 47 | 5 / 1 / 78 |
  | 4 (126) | 21 / 75 / 30 | 124 / 0 / 2 | 50 / 1 / 75 |

  On simulated detection, greedy's placement sits in the middle of all random placements at B = 2–3. At B = 4, where it places three decoys, it sits below almost all of them. On earliness it is near the top at B = 2–3. The thesis reports the rank beside the average (D49 item 2(a)).

**T2 🎓 — The hidden path leaks into the comparators' candidates.**
- *The mechanism:* Filter 1's path rule admits an asset only if it lies on a path in P. So OT Firewall and Engineering WS-2 are in L only because of P3; similarly the HMI (P1), PLC-03 (P2), the Historian (P4) and the Backup Control Switch (P5).
- *The design:* leave-one-path-out keeps L fixed (D39 item 4 discloses it). In the P3 fold, centrality catches the hidden P3 with the OT Firewall, a candidate whose only justification is P3. Greedy never places such an asset.
- *Post hoc,* with each fold's L limited to assets on a training path:

  | B | Greedy | Centrality | Random | Coverage-only | H1 |
  |---|---|---|---|---|---|
  | 1 | 0 | 2 | 0.90 | 0 | fails |
  | 2 | 4 | 2 | 1.57 | 0.75 | holds |
  | 3 | 4 | 2 | 2.37 | 1.50 | holds |
  | 4 | 4 | 4 (tie) | 2.77 | 2.23 | holds |

- *What it means:* H1's failure at B = 4 rests on the leak. Neither design is wrong. The fixed L matches deployment, and the per-fold L matches cross-validation.
- *For the thesis:* report this as a design sensitivity, labelled post hoc. It cuts in the method's favour, so it must not be presented as a correction.

**T3 🎓 — Two pre-registered outcomes follow from the path set's structure.**
- *B = 1:* P1 and P4 share their entry (Engineering WS), as do P2 and P5 (DMZ Jump Host), and P3 is alone.
  - Hiding one member of a pair leaves the other pair complete. So any objective that prefers covering two training paths to one picks the complete pair's entry, which never lies on the hidden path.
  - Hiding P3 leaves both pairs, and neither entry lies on P3.
  - So every path-aware method scores 0 at B = 1, whatever its other terms: both coverage-only forms do too (`phase-d.json`). Path-agnostic centrality catches 2.
  - H1's loss at B = 1 therefore measures path-awareness under this path set, not F.
- *B = 4:* the default weights make a fourth decoy worthless once P is covered at its first step, and F credits nothing outside P. Greedy places three in four of the five weightings (two under δ = 3). `03-phase-d-results.md` §11 states the equal-budget point.
- *For the thesis:* say both plainly.

**T4 🎓 — The candidate set carries the results, and most of it was reviewed with the AI's answers in view.**
- *Post hoc:* removing one candidate from L moves the verdicts more than anything else tried.
  - Without the DMZ Jump Host, all three are "not supported".
  - Without the Engineering WS, H1 is "not supported".
  - Without the OT Firewall or Engineering WS-2, H1 holds only at B = 2.
- *The review* (D31 item 2, verified against `data/review/plausibility_review.csv`):
  - on the three blind cards the reviewer disagreed with the AI on 5 of 12 answers, every time one level below it;
  - on the seven pre-filled cards he kept 25 of 26 answers;
  - Claude drafted the reasons for the Engineering WS and PLC-01 (D31 item 3).
- *What is unconfirmed:* that pattern is what anchoring looks like, but a level lower than Mostly No changes the result only if it becomes No, and nothing shows that any pre-filled card would have failed.
- *For the thesis:* D31 records the facts. The thesis should join them to the sensitivity: the input with the least independent check is the one the verdicts depend on most.

**T5 — The other self-set inputs do not carry the results.** *Post hoc:*

| Input changed | Greedy placements changed (of 20 cells, 100 folds) | Verdict classes |
|---|---|---|
| Damage removed, or the RTU's process share set to 0.2, 0.5 or 0.8 | none | unchanged |
| Centrality removed from Crit | none | unchanged |
| SL removed from Crit | 0 cells, 1 fold | unchanged |
| ConduitSL removed from Crit | 1 cell (δ = 3, B = 1, D40's close cell), 5 folds | unchanged |
| SL and ConduitSL both removed | 1 cell, 23 folds | unchanged; H1 holds at B = 2 only |
| Criticality weights 0.4 / 0.2 / 0.2 / 0.2, or all Crit equal | — | unchanged; H2 holds at B = 2 only when all equal |
| Detectability all equal, or ±0.1 at random (20 draws) | — | unchanged, at the same budgets |

This answers the threat the brief names for Filter 2, the criticality weights and Damage: on this instance none of them decides a verdict. It also measures how much IEC 62443 zones and conduits influence the placement: they enter, and they change a few placements (§3).

**T6 🎓 — Centrality and the simulation use different networks.**
- *Centrality:* `compute_centrality` (`src/graph_model/__init__.py` line 85) runs on the directed G, Attacker node included. The OT Firewall's betweenness, 0.100 and second in L, comes entirely from the Attacker node: without it, it is 0.
- *The simulation:* it walks the undirected graph without the Attacker node (`simulation.route_graph`), as P's moves do (D30, D33).
- *The record:* no decision covers either choice (the decisions log searched for the Attacker node with centrality or betweenness, and for direction). §2 says "betweenness centrality on G".
- *Post hoc:* on the undirected route graph, H2 holds only at B = 1; with the Attacker node removed, H1 holds only at B = 2. The verdict classes are unchanged. *[D49: true, but it understated the effect. See below.]*
- *D49, post hoc: the effect, measure by measure.* Detection and earliness in the simulation, default weights:

  | B | Greedy | Centrality, Phase D's (directed, with Attacker) | Centrality, undirected, no Attacker |
  |---|---|---|---|
  | 2 | 0.555 / 0.439 | 0.480 / 0.401 | 0.609 / 0.452 |
  | 3 | 0.692 / 0.583 | 0.669 / 0.515 | 0.786 / 0.623 |
  | 4 | 0.692 / 0.583 | 0.779 / 0.674 | 0.909 / 0.727 |

  - At B = 1 all three place the DMZ Jump Host.
  - The undirected definition matches or beats Phase D's on every measure at every budget, held-out hits included. It beats greedy on both simulation measures at B = 2–4.
  - A third definition, directed without the Attacker node, falls in between. At B = 2 it places greedy's own two decoys.
  - Under the undirected definition H2 holds only at B = 1, where both methods place the same decoy, so only by ties against centrality. H1 still holds at B = 2–3.
- *Severity (D49):* the most consequential threat in this report. H2's one strict success, at B = 2, exists only under Phase D's definition. It is not a defect: §2 says betweenness "on G", and the code does that.
- *Fix:* the thesis discloses it, with the numbers, labelled post hoc (D49 item 2(a)). The tuning study uses the undirected, no-Attacker definition as its primary centrality baseline, with Phase D's beside it (D49 item 2(d)). It matches how attacks move in P and in the simulation, and it is the strongest of the three definitions, so the choice cannot flatter F.

**T7 🎓 — A touch counts as a detection.** Filter 1 is pass/fail, and F, the hidden-path test and the simulation all credit a full detection the moment a path reaches a decoy (methodology §9).
- The DMZ Jump Host, in greedy's and centrality's placement at every budget under the default weights, is rated **Mostly No** on malice fidelity: "many triggers are benign or ambiguous". The reviewer's reason cites engineers' and vendors' routine logins. The Historian is Mostly No too.
- So the absolute detection figures overstate reliable alarms. The comparison with centrality is less affected, since both hold the DMZ Jump Host.
- `03-phase-d-results.md` does not name this. The thesis should.

**T8 🎓 — The explanation checks are weaker than "passed both checks" suggests.**
- *The asset check* allows the placement, centrality's placement and every asset on a path through either (`src/explain/__init__.py` line 182). At B = 2–4 that is all nine candidates (`explanations.json`, `allowed_assets`), so the check could reject only PLC-02. At B = 1 it allowed four.
- *The number check* passes any number that appears in the facts, under any label. So a correct value attached to the wrong metric or method passes. That is the same blind spot as D44 item 5's wrong comparison, but wider.
- *The ratings:* one rater, with Claude's review in front of him (D44 item 4).
- *For the thesis:* report the counts with these three limits. T2 in `00-project-timeline.md`, the third check, would cover comparisons but not misattributed values.

**T9 — One instance, built by the people who test it.**
- P, L, the Filter 2 values, SL-T, Damage and the simulation's populations were all set by the same people who designed the test (D37 item 5 discloses this for the populations).
- The simulation's objectives include P's targets.
- *Measured,* to show which parts of F do work here:
  - Early decides placements: with β = 0, all 20 cells and 90 of 100 folds change, and greedy moves off the entry points (PLC-01 at B = 1);
  - CritProt changes 4 cells, and Risk 3;
  - Cost changes none, so on this instance F acts as four terms.

### Nits

- **N1** (yours): `threat-attack-model.md` line 91 carries D47's note "(five paths since D21 and D27)" before D26's note, which already marks the bullet overtaken. Batch 1 removes D47's note.
- **N2:** `solve_milp` returns `"status": "OPTIMAL"` whatever CP-SAT returns, FEASIBLE at the 10-second limit included (`milp.py` lines 118–142). It is exact everywhere here (D40, D41). It would matter on larger instances. Frozen.
- **N3:** `distorted_greedy` sets k = max(1, …) (`baselines.py` line 157), so a budget of 0 could still place a decoy. Never called with 0. Frozen.
- **N4:** `setup.py` ends "click Plausibility Review", and a fresh clone shows 0 of 10 cards confirmed. A new reader could start scoring instead of running `review_io.py restore`, which the README gives. Not frozen; optional (batch 2).
- **N5:** `05-thesis-structure.md` §8 item 3 still recommends a re-run of the OT keywords before the freeze; D38 made it. Batch 1 adds a note. `03-honest-review.md` carries the same line (archival, known since D40).
- **N6:** results §1 says that at B = 3 greedy caught simulated attackers "earlier than every comparator". The coverage-only greedy form ties it there (0.583). The hypotheses' comparators are the ones meant.

## 3. Claims against the evidence

**A28's working claim, clause by clause.**

| Clause | How the build meets it | Measured here | Verdict |
|---|---|---|---|
| "selects deception positions across a multi-zone OT/ICS architecture" | Nine candidates in three zones; greedy places in the OT DMZ and Supervisory zones | — | holds (one modelled instance) |
| "by maximising a stated composite objective under a decoy budget" | F, §5; greedy, confirmed by the MILP and exhaustive enumeration | Greedy is the unique optimum in all 120 cells and folds (D41) | holds |
| "IEC 62443 zones and conduits … as numeric inputs" | SL(zone) and ConduitSL in Crit, which weights CritProt by path target; zone exposure in Filter 2's E | ConduitSL changes 1 cell and 5 folds; SL with ConduitSL 1 cell and 23 folds (T5) | holds, with small influence; the thesis says how they enter (D47 item 4) |
| "and asset criticality" | Crit(v) | Damage and Central inside Crit change no placement (T5) | holds; two of Crit's four parts are inert here |
| "the interception stage along ATT&CK-grounded attack paths as a scored term" | Early(x) along P1–P5 | With β = 0, every cell changes (T9) | the stage term holds and decides; "ATT&CK-grounded" needs O2's qualifier. *D49: A28 now reads "along attack paths built from ATT&CK tactics and techniques", which holds for all 18 steps* |
| "evaluated against random and centrality baselines" | Phase D, H1 and H2 | All mixed (D41) | holds, and claims no win |
| "to the best of a documented search …" | `01-search-protocol.md`, `01-search-screening-record.md` | — | holds; final after A17's update re-run |

**What the thesis may claim** (`03-phase-d-results.md` §10, D41 item 8). Every "may be stated" sentence matches `phase-d.json` (re-counted). Two need a qualifier:
- B = 3's "detecting slightly fewer than random placement": seed-specific (T1).
- B = 4's "lost every comparison at that budget except …": the losses to random on hidden paths and earliness are seed-specific (T1), and the loss to centrality on hidden paths rests on T2's leak.
- *D49:* B = 2's success holds against Phase D's centrality only. On the undirected network, centrality wins both simulation comparisons there (T6). The hidden-path result at B = 2 holds under all three definitions: a win under two, and a tie under the third, directed without the Attacker node.

The "may not" list stands.

**The secondary question** (D44 item 7). The counts, the ratings and the wrong comparison match `explanations.json`. Add T8's two limits and O4's "partly".

**Every number** in the README's Phase D section, `03-phase-d-results.md` §1–§9, D41 items 2–6 and D44 items 2–4 was checked against `phase-d.json` and `explanations.json`. That covers:
- the verdicts and tallies;
- every cell of the three tables;
- the population sizes (33 pairs; 109, 54, 259 and 50 routes);
- the sensitivity tallies;
- the random percentages (27, 43, 57 and 70%);
- the coverage-only P3 folds;
- the decoy counts;
- distorted greedy's one differing fold;
- the explanation times, token counts, ratings and model digest.

All match. The one error found is the attribution in I1, which is not a number.

## 4. Reproducibility

On a fresh clone of `fb40849`, in Claude's Linux environment, on 29 November 2026. All verified.
- `uv run scripts/setup.py`: 11 seconds; Python 3.13.18, the packages as locked, Node.js v24.19.0; a database built from the schema and seed; the frontend builds.
- `review_io.py check`, then `restore`: 10 cards. An export equals `data/review/plausibility_review.csv` byte for byte (SHA-256 `f61f51ab4cfd…`).
- `check_frozen`: the 19 files match the manifest (`bc93d85`).
- *Self-tests:* `evaluation_selftest.py` passes; `explain_selftest.py` passes 40 checks; `screen2_selftest.py` passes 41.
- `evaluate.py --json` to a temporary path. The JSON equals the committed `data/results/phase-d.json`, and its SHA-256 is the same (`3081026ed338…`). The committed file was not touched.
- `run_comparison.py 3`, `sweep.py --sens` and `structure_check.py` reproduce D40's figures: 2.4175, 1.2060 and 1.3229; 16 / 4 / 0; 18 of 20; 84 sampled configurations exact; 1,104 and 1,584 violations.

On the user's Kali VM, `idecop-analysis-check.py` reproduced the committed verdicts and every post-hoc figure it prints (29 November 2026).

Not checked: Windows, the Ollama route and the interface in a browser.

## 5. Inputs for the testing-and-tuning session

Tuning here is a separately reported study (D37 item 7, D45 item 2), with its own entry and its own freeze before it runs.

1. **Fix the yardsticks before tuning against them** (about 0.25 WU, decided in the study's entry):
   - random: its exact expectation (T1);
   - centrality: one definition, chosen and justified (T6);
   - hidden paths: the per-fold candidate set as a declared variant, beside the fixed one (T2).

   *D49, the user's decisions:*
   - *Random:* the exact expectation where enumeration is practical, reported with greedy's rank among all placements. Where it is not practical, a declared large sample with its standard error, and differences inside that error count as ties.
   - *Centrality:* the undirected, no-Attacker definition is primary, with Phase D's reported beside it.
   - *Hidden paths: deferred to the study's design.* On synthetic networks the candidate set may not come from a path rule, and T3 shows that on five paired paths the test mostly measures the path set. If the study uses it, it reports both forms, each labelled by what it answers. The fixed set means the path was hidden from the optimiser but known to the reviewer; the per-fold set means it was hidden from everyone.
   - *An open question for the study's design:* whether exact measures need a margin before a difference counts as a loss. Phase D lost one comparison by 0.00025. If a margin is used at all, it is declared before the study runs.
2. **Tune only what moves decisions.** On this instance that is β (Early), γ (CritProt) and δ (Risk). Leave alone ε, Damage, Central's share of Crit and the K divisor: they change nothing here (T5, T9). And K only rescales δ and ε (D25).
3. **The real lever is structural, not a weight.** F sees only P. The B = 4 losses come from greedy stopping once P is covered (T3). Two kinds of change could address it:
   - a declared variant that uses the budget, such as a route-coverage term;
   - a stopping rule.

   Both are method changes, and they are judged on data they were not tuned on.
4. **Measure with H1–H3's measures, on data the tuning did not see.** Tuning on the five paths and 109 routes it is then scored on only fits the test (`00-project-timeline.md` T1). Two options:
   - synthetic instances from a rule declared in advance (A12's optional extension, 1–2 WU), split into tuning and test instances;
   - at the least, the simulation split by foothold, tuning on some footholds and testing on the rest.
5. **The candidate set is the sensitive input (T4).** Re-reviewing the seven pre-filled cards blind, by a second person if one can be found, would test it more than any weight study.
6. **The explanation layer (optional, 0.5 WU):** a comparison check (T2 in the timeline), and a label check that ties each number to its metric and method (T8).

## 6. Fixes

**Batch 1** (D48; Claude's corrections; no input, rule, frozen file or result changes): this file; D48, with inline notes in D41 item 3 and D47 item 7; the I1 correction in `03-phase-d-results.md`; N1 and O2's qualifier in `threat-attack-model.md`; notes for I2 (README), I3, O3, I4 and I6 (`formal-problem-definition.md`, `00-glossary.md`, `03-evaluation-methodology.md`), O1 (`05-front-matter-pack.md`), I5 and N5 (`05-thesis-structure.md`), O2 (`02-system-flow.md`) and I8 (`sources.md`); and the registry, phases and timeline.

**Batch 2** (your decisions). *D49: decided, all as recommended after a challenge round. (a) Every post-hoc number goes in the thesis's threats-to-validity section, labelled. (b) A28 is qualified. (c) The comments stay, and any code appendix annotates or omits them. (d) As §5 item 1 now records. (e) `setup.py` now names the restore command when no card is confirmed.* The options as first listed:
- (a) whether the thesis reports T1–T6's post-hoc sensitivities, and where: a labelled section of `03-phase-d-results.md`, or only this file;
- (b) a qualifier for "ATT&CK-grounded" in A28 (O2);
- (c) I7's stale comments in frozen files: leave them, or correct them at the tuning study's freeze;
- (d) the yardstick choices of §5 item 1, in the tuning study's entry;
- (e) N4's setup message.

*Not independently reviewed. Reference: `data/results/phase-d.json`, `data/results/explanations.json`, `data/review/plausibility_review.csv`, `data/seed.sql`, `src/`, `scripts/`, `03-phase-d-results.md`, `03-evaluation-methodology.md`, `formal-problem-definition.md`, D24, D25, D31, D33, D37, D39–D47.*
