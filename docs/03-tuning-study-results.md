# The tuning study: results

*Written 2 December 2026 (3 December, IST) on branch `tuning-study` by the thread "Write tuning study results document", as RP milestone 11 (`data/tuning/tasks/RP.md` §6; plan §4 names this file). It reports what batches B3 and B4 found, in plain words, with the networks, paths, candidates and checks behind them. It is written from D51–D54 in `00-decisions-log.md`, the batch handoffs (`data/tuning/handoffs/`), the two independent checks (`handoffs/B3-check.md`, `handoffs/B4-check.md`) and the run files under `data/tuning/runs/`. No stage was run for it. The after-the-fact counts in §8 were made from the saved files, at the user's approval (2 December, 19:57 UTC), by `scripts/tuning_posthoc.py` (commit `285dc4d`).*

*Challenged and re-verified on 2 December 2026 (3 December, IST) by the thread "Challenge and re-verify all tuning results", which produced none of it (`data/tuning/handoffs/X-challenge.md`): every number recomputed with separate code, every saved per-network result reproduced by the frozen code, and each claim tested for weak points. No verdict changed. The corrections and additions it made are listed in §14.*

*Phase D's results (D41, D44, `03-phase-d-results.md`) are the project's pre-registered answer and stay unchanged. This study is reported separately (D37 item 7, D45 item 2).*

**How to read the confidence marks.**
- **Verified**: recomputed with separate code by a thread that did not produce it (the B3 or B4 independent check), or by the coordinator's check of that batch. Every verified number was recomputed once more by the challenge thread with its own code (`data/tuning/challenge/`).
- **Post hoc**: counted from the saved files after the results were known. Descriptive only: no test was declared for it, and it changes no verdict. All post-hoc numbers are in `data/tuning/analysis/posthoc-counts.json`, written by `scripts/tuning_posthoc.py` (`285dc4d`). The headline ones were also counted by separate code by the B4 check thread (project files, `tuning/B3-B4-thesis-analysis.md` and `tuning/B4-check/`), and the two counts agree; §8 says which. The counts in D54 item 6 were also recounted by the B4 check.
- **Likely / unconfirmed**: an interpretation, not a number.

Each number gives its file and the commit that holds it. The evidence table in §13 lists the files with their SHA-256.

---

## 0. The short version

1. **The default weights stand.** The objective's five weights were re-tuned over 750 combinations on 40 generated networks, under a rule that the tuned decoys may be no more exposed than the defaults'. The choice, (1, 2, 1, 1, 0.5), was then tested once on 40 networks the tuning never saw. Result: **no difference detected** (better on 20, equal on 9, worse on 11; p = 0.150). *Verified.*
2. **The answer does not depend on how the attack paths were made.** B4 repeated the test with paths drawn by a rule in code instead of written from documented incidents. Again **no difference detected** (15 / 15 / 10; p = 0.424). *Verified.*
3. **Any gain the study missed is small and not consistent.** The typical (median) gain from tuning is at most 0.024 on a 0–1 score in B3 and 0.012 in B4 (95% bounds), against a default score of about 0.55. The networks where the tuned weights won in B3 are not the ones where they won in B4: the signs agree on 12 of 40 networks, about what chance gives (13.6). Where the tuned weights actually change which decoys are deployed, they lose more often than they win (17 losses to 11 wins over both stages, a split that chance alone could easily give). Tests that weigh the size of each difference agree (§8.6). *Bounds verified; the rest post hoc.*
4. **The largest finding is about the baselines, not the weights.** On these generated networks, plain betweenness-centrality placement scores higher than the optimiser on 38 of 40 test networks, by a median 0.080, and it does so even at one and two decoys, where both place the same number of decoys at about the same exposure. The optimiser scores higher than random placement on 32 of 40. *Post hoc, descriptive, no test.* This agrees with Phase D's testbed (D41, mixed) and D49. The thesis must report it, and §9 explains it and what the optimiser offers that centrality does not.
5. **The attack paths decide where the decoys go.** With the same network and weights, switching from written to rule-drawn paths changes greedy's placement on most networks: it stays the same on only 9, 4, 2 and 1 of the 40 networks at one to four decoys. *Verified.*
6. **The evidence is clean.** Every input was frozen and hashed before any measure; the choice was committed before any test network was scored; B4's analysis was frozen before B4 ran; every stage ran once; two separate check threads recomputed every verdict and reported number and reproduced networks exactly, and the challenge thread recomputed them all again and reproduced every saved per-network result with the frozen code (§14). *Verified.*

**What to do with this document:** read §0, §8, §9 and §11. Use §11's wording for the thesis's tuning chapter, and §11.4's questions to rehearse for 4 January. Reading and approving it is about 0.1 weekend-unit. The merge into main is not a step for now: by your decision (2 December, 20:21 UTC), everything stays on `tuning-study` until it is finalized, and the merge is the very last step, done by you (plan §6, MG). `data/tuning/handoffs/FC.md` holds the final check at the commit to merge and the commands for that day (`data/tuning/handoffs/W.md` the earlier ready-to-merge check).

---

## 1. What the study asked, in plain words

**The method.** iDECOP-ICS chooses where to put decoys (fake machines that raise an alarm when an attacker touches them) in a model of an industrial control network. It scores a set of decoy positions with an objective F:

F = α·Coverage + β·Early + γ·CritProt − δ·Risk − ε·Cost

Coverage rewards catching the known attack paths; Early rewards catching them at an early step; CritProt rewards protecting critical machines (criticality includes the zone's security level and the conduits a machine's connections cross); Risk charges for how detectable the decoys are; Cost charges for each decoy. The defaults are (α, β, γ, δ, ε) = (1, 1, 1, 1, 0.1). A greedy algorithm adds decoys one at a time, as long as the next one raises F, up to a budget B of 1–4 decoys (`formal-problem-definition.md`; D33).

**The question** (D51 item 1): on networks the tuning never saw, do re-tuned weights place decoys that catch more hidden attack paths and simulated attacks, and earlier, than the defaults?

**How a placement is judged.** Not by F, since greedy is built to maximise F. Each placement gets a **score** from 0 to 1, the mean of three numbers (`03-tuning-study.md` §6), averaged over budgets 1–4:
- *held-out catches:* one attack path at a time is hidden from the optimiser, the decoys are placed from the others, and the score counts how often the hidden path is caught anyway (leave-one-path-out);
- *simulated detection:* attackers start from every machine they could break into first and take every short route (shortest, or one hop longer) to every controller and path target; the share of routes that meet a decoy;
- *simulated earliness:* how early on those routes the decoy is met (1 at the first machine, 0 at the objective).

The score does not reward low exposure or few decoys.

**Exposure** here means how detectable the placed decoys are: the sum of their detectability divided by 4, averaged over budgets (`03-tuning-study.md` §6). It is not the same as a device facing the internet ("exposed devices", §2), though internet-exposed devices have higher detectability.

**The verdict** (D51 item 12). For each test network, D = score(tuned) − score(default). A two-sided exact sign test at 0.05 over the networks where D is not zero (|D| > 10⁻⁹) gives one of four outcomes: improves; improves, with more exposure; worsens; or no difference detected. "No difference detected" means the split of better and worse networks is within chance. It does not prove the two weightings are equal.

**What was compared** (D51 item 10; D52 item 4): greedy at the default, tuned and "risk-blind" weights; a budget-filling variant (greedy, with unused budget filled by centrality); betweenness centrality, undirected with no Attacker node (primary; the strongest of the definitions D49 tried, so the choice cannot flatter F) and Phase D's directed form beside it; random placement's exact expected value; and a coverage-only optimiser.

---

## 2. The networks

**Why generated networks.** Phase D's testbed is one network whose results are already published (D41), so it cannot also be the test. The study instead generates networks from the testbed's own machine types and connection rules, half for tuning and half for testing (plan §2 (a); D51 item 3). *Verified* design; the testbed itself is one possible output of the generator, and the generator rebuilds the testbed's 18 connections exactly (B2a's self-test, `handoffs/B2a.md`; verified by the coordinator, plan §8 B2a row, `4bc738f`).

**What a network holds** (`03-tuning-study.md` §2; D51 items 3–4):
- one firewall, 1–2 jump hosts and 1–2 historians (OT DMZ); 1–3 engineering workstations and 1–2 HMIs (Supervisory); 1–3 PLCs, 0–2 RTUs and 0–2 backup switches (Control); plus an Attacker node outside;
- the testbed's fourteen kinds of connection, drawn by fixed rules (the firewall reaches every jump host and historian; jump hosts reach workstations, HMIs, RTUs and switches; each PLC is programmed by one workstation; each controller is polled by one HMI; and so on);
- one new rule, an extension the catalogue needed: with probability ½ the firewall passes outside connections to one HMI, and independently, with probability ½, to one PLC (internet-exposed devices, as in Unitronics 2023 or FrostyGoop 2024). A leftover firewall rule to one workstation (D30's) also fires with probability ½;
- the declared inputs of Phase D, unchanged: security levels by zone, damage shared over the controllers, conduit security by the edge rule, criticality, and detectability from the frozen rubric (an internet-exposed workstation, HMI or PLC is more detectable: 0.72, 0.78, 0.90 against 0.56, 0.62, 0.62).

Network k is drawn with `random.Random(50000 + k)` under the pinned Python 3.14. Networks 1–40 tune; 41–80 test.

**What was generated** (D52's addition of 1 December; `networks/networks.jsonl` `690cb6c1…4846`, generated with the code frozen at `843a1f0` and committed in `5d7914c`; *verified* by the coordinator, plan §8 B2b row):

| | All 80 | Test networks 41–80 |
|---|---|---|
| Machines (Attacker not counted) | 7–15, mean 11.48 | 7–15, mean 11.2 |
| Connections | — | 13–38, mean 22.8 |
| Written attack paths | 565 (283 tuning, 282 test), no shortfall | 7–8 per network, mean 7.05 |
| Candidates per network (L) | 5–12 | 5–11, mean 8.4 |
| Internet-exposed devices | a workstation, an HMI and a PLC each on exactly 40 of 80 (each is a plain ½ coin in the frozen code; the exact 40/40/40 split is a coincidence of the fixed seeds, about 1 in 1,400, and 2,000 self-test networks give 50%, 50% and 49%: §14) | 0–3, mean 1.5 |
| Simulated routes per network | — | 53–488, mean 183 |

Test-network figures: `runs/test-L/results.json` `network_stats` (`068fbca`), also in D53 item 4.

---

## 3. The attack paths

**The catalogue** (batch R; `docs/03-attack-catalogue.md`, `15169e6`; `handoffs/R.md`). 22 documented incidents in scope (21 without the contested Oldsmar case) back 12 distinct routes, each route by at least one incident whose free primary source was opened and read, from Stuxnet-class workstation → PLC → HMI attacks to internet-exposed PLCs (Unitronics 2023, FrostyGoop 2024). Every ATT&CK ID was checked against MITRE's v20.1 data. Two candidate routes were dropped: R06 (jump host → switch → PLC, the testbed's P5 route) because no incident with a readable free primary source backs it, by the user's decision of 30 November (D51 item 5); and R14, for want of any documented incident. Eleven incidents were screened out with reasons (Colonial, NotPetya, Maroochy and others).

**Labels.** Each step carries an ATT&CK tactic and technique taken from the route's backing incidents. 15 of the 20 steps of the eight new routes have a technique matching their declared tactic; on the other 5 the tactic follows the technique the incident records, by the user's decision at B2b's stop (option A; D52 item 2). The labels enter neither F nor any measure; they reach only the laptop model's plausibility scoring.

**Written paths (used in B3).** Each network gets 7 paths (8 if it has 15 or more machines), spread evenly over the routes it can hold, each placed on machines drawn at random (D51 item 6). Over the 80 networks every route was drawn: R01 64, R02 61, R03 33, R04 29, R05 63, R07 62, R08 45, R09 55, R10 33, R11 27, R12 34, R13 59 (D52's addition, `5d7914c`). Paths are the threat model and are never tuned.

**Rule-drawn paths (Stage 2, used in B4).** For each test network, the same number of paths drawn by a rule in code: loop-free routes from an entry machine (firewall, jump host or workstation) to a PLC, RTU or historian, at most one hop longer than the shortest, on the connections taken without direction and without the Attacker node, with `random.Random(52000 + k)` (`03-tuning-study.md` §10). 282 paths, generated and frozen in B2b (`paths/stage2.jsonl` `e9b3c7fa…6c56`, `5d7914c`) and never read before B4. The B4 check regenerated all 40 networks' paths with its own code and got the same file. *Verified.*

How different the two kinds of path are (D54 item 4, A1; `analysis/B4-analysis.json`, `ffee0df`; *verified*):

| | Written (B3) | Rule-drawn (Stage 2) |
|---|---|---|
| Paths on the 40 test networks | 282 | 282; only 21 equal a written path |
| Mean length (machines) | 2.90 | 3.59 |
| Take a hop against a recorded connection's direction | — | 152 (54%), 178 hops; 25 pass a backup switch |
| First step: workstation / firewall / jump host | 96 / 68 / 118 | 100 / 78 / 104 |
| Declared targets | PLC 155, HMI 50, historian 29, RTU 33, workstation 15 | PLC 138, historian 92, RTU 52; never an HMI or workstation |
| Candidates per network | 8.40 | 9.93; mean overlap (Jaccard) 0.745 |

The written paths' HMIs (50) and workstations (15) are declared targets, not last steps: 65 of the 282 written paths declare a target that is not their last machine (the B4 check's wording note on D54 item 4).

---

## 4. The candidates: where a decoy may go

**Why candidates.** A decoy only makes sense where an attacker would plausibly interact with it. Phase D decides that with Filter 1, four criteria scored per machine (D26). The study keeps that rule (plan §2 (j)).

**Laptop scoring, L** (`handoffs/L.md`; `review/laptop/`, committed `c1bafbb` and `511affd`; *verified* by the coordinator, plan §8 L row). A small local model (`qwen3:4b-q4_K_M` through Ollama, temperature 0, seed 0) scored every machine of every network from a packet describing the plant and its paths: 918 cards, all answered, 0 failed (one needed its one allowed retry), 22.8 s a card, 5 h 50 min of model time. Networks 3–80 were scored by you as one command on 1 December (15:25–21:06 UTC).

**Validation, V** (`handoffs/V1.md`, `handoffs/V2.md`; `review/validation/summary.json` `db0dd36e…d2c9`, `16a4ab9`; *verified* by the coordinator, plan §8 V row). Claude validated every card the laptop rejected on a path, plus a fixed-seed 20% sample of the rest, drawn once over all 80 networks and committed (`48852a8`) before any card was read:

| | Count |
|---|---|
| Cards decided by Claude's validation | 147 (14 rejected on a path, 133 sampled) |
| Sample disagreement with the laptop on the Filter 1 outcome (the j2 figure) | **0 of 133** (95% upper bound 2.7%; the stop rule was more than a quarter) |
| Sample cards where some level differed | 127 of 133 (none flips Filter 1) |
| Rejections overturned | 14 of 14 (each time the laptop said No on a path where the machine is itself a step) |
| Decided by the path rule (machines on no path fail by D26 item 4) | 238 |
| Final passes | 680 of 918 |

**What 0 of 133 shows, and what it does not** (the challenge, §14). Filter 1 fails a card only on a hard No; Mostly No passes (D26). So the j2 figure counts only the sampled cards where Claude would have given a hard No to a card the laptop passed. It never did, though it moved 35 of the 133 to Mostly No on Malice fidelity (22 jump hosts and 13 historians, as the testbed's confirmed cards have it; the laptop had Mostly No on 6). The figure is sound: the sample was drawn with the declared seed before any card was read (a separate re-draw gives the same 133 cards, and GitHub's push log shows the draw pushed at 15:09 UTC, before the first decision at 15:12). But it is weak evidence about the laptop's levels, which differed from Claude's on 127 of 133 cards; it shows only that the two rarely disagree about a hard rejection.

**The candidate set equals the path rule.** After validation, every machine on a written path passes Filter 1 and every machine on no path fails it, so the candidate set L is exactly "every machine on a path" on all 80 networks (680 machines; `review/candidates.csv` `48a18978…41d3`, built at `603ea77`, frozen at `6d0b802`; the coordinator recomputed it without G2's script). *Verified.* Two consequences:
- The final candidate set is the simple path rule, so the results would be the same with that rule alone. That does not mean the review did nothing: the laptop model alone would have left out 14 machines that are on a path (on 14 networks, 8 of them test networks: 42, 48, 55, 56, 63, 71, 75 and 79), each rejected on Interaction. Claude's validation put all 14 back, each time because the machine is itself a step on that path (the two firewalls are step 1 of every path they are on, each PLC is the declared target of all its paths, each HMI the target of one). The validation read every rejected card but only a fifth of the passed ones, so it could add candidates for certain but remove them only by sampling; the sample found none to remove, which bounds the wrongly passed machines at about 2.7% of the 666 passes (about 18) at 95% (the challenge, §14). B3's planned second run on the path-rule set would have repeated the first run on identical inputs, so you chose to skip it (decision card, 2 December 16:49 UTC; D52's addition of that date). Every B3 result is also the path-rule result.
- The plausibility filter removed nothing beyond what the path rule removes, so the study gives no evidence on what Filter 1 adds.

**Disclosures.** The candidate sets were scored by a 4B laptop model and validated by an AI agent; the thesis may not present them as human-reviewed (D51 item 7). V is best described as a per-type calibration applied card by card and checked against each card's paths, not as 147 independent readings (plan §8 V row, the coordinator's observation). V ran at a higher reasoning effort than its task asked; that changes no file or check. The decisions for all 147 cards were pushed within about 6 minutes of the scope's push (V1, 76 cards) and 4 minutes of the check of V1 (V2, 71 cards), by GitHub's push log, which fits that description; how each card was read is unconfirmed, and no result depends on it, since L equals the path rule.

---

## 5. How the run was done, and why it can be trusted

**The tuning** (D51 item 8; `03-tuning-study.md` §6–§7). 750 weightings: α ∈ {0, 1}; β, γ, δ ∈ {0, 0.5, 1, 2, 3}; ε ∈ {0, 0.1, 0.5}. Each was scored on the 40 tuning networks at budgets 1–4. The **chosen** weighting is the one with the highest mean score among those whose mean exposure is no higher than the defaults' (the exposure cap). The **risk-blind** weighting is the best without the cap, reported beside it. Ties go to the weighting nearest the defaults.

**The order that protects the result** (plan §9; D51 items 14–15; *verified* by both independent checks):

| Step | Evidence |
|---|---|
| The study's code frozen and hashed before any network existed | 37 files in `data/freeze/tuning-manifest.json` at `f8c98f9` (code at `843a1f0`) |
| Networks, packets and Stage 2's paths generated by that frozen code and added | `5d7914c` (121 files) |
| Candidates frozen | `6d0b802` (stage G2, 122 files) |
| No measure on any study network before B3 | no `runs/` folder on any branch before `63bc55d` (B3 check item 4) |
| The tuning ran, and the choice was committed and pushed before any test network was scored | `choice.json` `4330dd61…cd48` committed in `63bc55d`, pushed 17:00:57 UTC; the test started 17:01:09 UTC at that commit and records the choice's hash |
| B4's analysis written, self-tested on self-test networks only, and frozen before B4 ran | `scripts/tuning_b4_analysis.py` frozen at `ecd90db` (125 files), pushed 19:27:07 UTC; Stage 2 started 19:27:12 UTC |
| Every stage ran once, by one command, from a clean tree, recording the commit, manifest, plan and input hashes | `runs/*/run.json`; `runs/index.csv` |
| Nothing re-run because of a result | one session per stage; no path-rule run; no `--cut60` run |
| Two separate threads recomputed every verdict with their own code and reproduced networks exactly | `handoffs/B3-check.md` (`6b94758`): the choice, both verdicts, networks 1, 40, 41, 80 and the testbed; `handoffs/B4-check.md` (`51744bc`): the verdict, A1–A7, D54 item 6, networks 41 and 80, all 40 networks' Stage 2 paths |
| Phase D untouched; main untouched | Phase D's manifest byte-identical to main, its 19 files match; main at `c8a402a` |

Computing took about 5 minutes in all (tune 4 min 53 s, test 9 s, Stage 2 2 s; D53 item 1, D54 item 2).

**What the checks cannot prove** (both check notes): that nothing was computed outside the runner before the frozen commits. It could not change a number: every result is a fixed function of frozen inputs and the frozen choice, and the reproduced networks match exactly.

---

## 6. B3: tuning and the main test (written paths)

### 6.1 The choice (D53 item 2; `runs/tune-L/choice.json` `4330dd61…cd48`, `63bc55d`; *verified*)

| On the 40 tuning networks | Weights (α, β, γ, δ, ε) | Mean score | Mean exposure |
|---|---|---|---|
| Default | (1, 1, 1, 1, 0.1) | 0.5476 | 0.3878 |
| **Chosen** (best of 416 within the cap; no tie-break needed) | **(1, 2, 1, 1, 0.5)** | 0.5529 | 0.3867 |
| Risk-blind (best overall; tied with (1, 1, 1, 0, 0), nearer the defaults) | (1, 1, 1, 0, 0.1) | 0.5624 | 0.4046 |

In plain words: the chosen weights count earliness double and make each decoy five times as costly. The risk-blind weights simply drop the detectability charge. The cap binds: the best weighting overall makes the decoys more detectable than the defaults allow.

The two forms of the hidden-path test (per-fold, primary, and fixed, beside it) give the same choice and the same scores for all 750 weightings. That follows from greedy's rule: it adds a decoy only for a positive gain in F, and F's positive terms count only paths a decoy intercepts, so greedy never places a decoy off its known paths (D53 item 2).

### 6.2 The primary verdict (D53 item 3; `runs/test-L/results.json` `260fe69d…c743`, `068fbca`; *verified*)

| Chosen against default, 40 test networks | Value |
|---|---|
| **Outcome** | **No difference detected** |
| Better / equal / worse | 20 / 9 / 11 |
| Untied networks; wins one way needed for p < 0.05 | 31; 22 |
| Two-sided exact sign test | p = 0.1496 |
| Mean D; median D | 0.0009; 0.0005 |
| 95% interval for the median D (seed-free, order statistics) | [0, 0.0238] |
| Losses under 0.01 | 0 |
| Mean exposure, chosen against default | 0.3991 against 0.3943 |
| Decoys placed, mean at B = 1–4 | default 1, 2, 2.90, 3.25; chosen 1, 2, 2.95, 3.40 |

The fixed hold-out form gives the same verdict and numbers.

**The exposure cap held only on the tuning networks.** On the test networks the chosen weights were slightly more exposed (0.399 against 0.394). The verdict rule does not use exposure when the outcome is "no difference detected", but the thesis should say plainly that the cap is enforced in sample. A likely reason: the chosen weights place a few more decoys at B = 3–4. *Verified numbers; reason likely.*

### 6.3 What the chosen weights do (D53 item 4; D54 item 4, A7; *verified*)

Per measure and budget, chosen against default (better / equal / worse networks):

| Measure | B = 1 | B = 2 | B = 3 | B = 4 |
|---|---|---|---|---|
| Held-out paths caught | 7 / 28 / 5 | 14 / 20 / 6 | 18 / 18 / 4 | 9 / 28 / 3 |
| Simulated detection | 2 / 31 / 7 | 2 / 29 / 9 | 4 / 27 / 9 | 6 / 24 / 10 |
| Simulated earliness | 7 / 31 / 2 | 11 / 29 / 0 | 9 / 27 / 4 | 13 / 24 / 3 |

Doubling β pulls decoys to the first step of the paths: with every path known, 81% of the default's decoys sit on entry machines (firewall, jump host, workstation) and 93% of the chosen weights' (295 of 366 against 347 of 374), with fewer on targets and on internet-exposed devices (92 → 65). The result is a trade: more hidden paths caught, and earlier, against less simulated detection. The two roughly cancel.

### 6.4 Also reported (D53 item 4; `runs/test-L/results.json`, `068fbca`; *verified*)

- **Risk-blind against default: improves, with more exposure.** Better 32, equal 4, worse 4, p = 1.9 × 10⁻⁶; mean D 0.0203, median 0.0187, interval [0.0119, 0.0250]; mean exposure 0.4225 against 0.3943. Use D51 item 12's label as written. The data show a higher score together with more exposure; they do not show that one causes the other (the B3 check's wording note, D53's addition). *Likely* reading: the Risk term does real work, trading some interception for less detectable decoys.
- **Greedy against the exact F-optimum:** greedy is F-optimal in 391 of 480 cells (40 networks × 4 budgets × 3 weightings); the largest gap is 0.601.
- **Greedy stops early** (places fewer decoys than the budget, because the next one would lower F), at the default weights: at B = 1 on 0 networks, B = 2 on 0, B = 3 on 4, B = 4 on 26 of 40.
- **At B = 1 greedy often catches no hidden path:** none on 16 of 40 test networks at the default weights, 14 at the chosen.
- **H1–H3 per network** (Phase D's rules at the default weights, no verdict): H1 supported 3, mixed 28, not supported 9; H2 1, 21, 18; H3 0, 28, 12.
- **The variant** (greedy plus centrality fill) against greedy: descriptive only, since by construction it cannot score lower (D51 item 9). At the default weights 35 better, 5 equal, 0 worse, mean D 0.0245, with more exposure (0.4311 against 0.3943). It differs from greedy only at B = 3–4. It is never presented as beating greedy (D51 item 17).
- **Mean score and exposure of every method** on the test networks (descriptive, no test; D53 item 4, recounted in `posthoc-counts.json`):

| Method | Mean score | Mean exposure |
|---|---|---|
| Centrality, undirected (primary comparator) | 0.630 | 0.433 |
| Centrality, directed (Phase D's definition) | 0.591 | 0.445 |
| Variant at the default weights | 0.574 | 0.431 |
| Variant at the chosen weights | 0.571 | 0.428 |
| Greedy, risk-blind weights | 0.570 | 0.423 |
| Greedy, chosen weights | 0.550 | 0.399 |
| **Greedy, default weights** | **0.549** | **0.394** |
| Coverage-only optimiser | 0.544 | 0.437* |

*D53 item 4 gave 0.438: the mean, 0.43748, was rounded twice (0.4375, then 0.438). D53's addition of 2 December corrects it; found by the challenge (§14). No other figure in the table changes.*
| Random placement (exact expectation) | 0.485 | 0.426 |

### 6.5 The testbed check, as seen data (D53 item 4; `runs/testbed/results.json` `27318d83…c161`, `fe78f4b`; *verified*)

On Phase D's own network and paths P1–P5, which is not a test because its results were known: the chosen weights give exactly the default's scores and placements at every budget (score 0.5446, exposure 0.375, decoys 1, 2, 3, 3). Risk-blind 0.5279; variant 0.5757; centrality undirected 0.6081, directed 0.5091; random 0.4315; coverage-only 0.4205. Greedy is F-optimal in all 12 cells. Tuning changes nothing on the testbed.

### 6.6 Expectations stated before any run, against what happened (D51 item 16; D53 item 5; *verified*)

| Expectation (written 30 November) | What happened |
|---|---|
| The risk-blind choice sets δ at or near 0 (likely) | as expected: δ = 0 |
| The cap binds (likely) | as expected |
| Greedy stops early at B = 3–4 on many networks (likely) | as expected at B = 4 (26 of 40); not at B = 3 (4 of 40) |
| At B = 1 greedy often catches no hidden path (likely) | as expected (16 of 40) |
| Per-fold hidden-path test never gives centrality or random more catches than the fixed form (certain in direction) | as expected: no cell of 480 has more, 237 have fewer |
| Internet-exposed devices are the riskiest candidates, so the cap makes them costly (likely) | in that direction: exposed-device decoys 92 of 366 (default), 65 of 374 (chosen), 100 of 387 (risk-blind) |
| The primary verdict | open; it is "no difference detected" |

---

## 7. B4: the robustness test (rule-drawn paths)

### 7.1 What it is

B4 asks whether B3's answer depends on how the attack paths were made. On the same 40 test networks it replaces the written paths with Stage 2's rule-drawn paths (§3), takes the candidates as every machine on those paths, and compares greedy at the B3 choice with greedy at the defaults by the same score and verdict rule. It is a robustness stage: B3 stays the study's answer (D54 items 1 and 8).

### 7.2 The verdict (D54 item 3; `runs/stage2/results.json` `d6b3e81f…d9ab`, `1c3656b`; *verified*)

| Chosen against default, rule-drawn paths | Value |
|---|---|
| **Outcome** | **No difference detected** |
| Better / equal / worse | 15 / 15 / 10 |
| Untied; wins one way needed | 25; 18 |
| Two-sided exact sign test | p = 0.4244 |
| Mean D; median D | 0.0021; 0 |
| 95% interval for the median D | [0, 0.0119] |
| Losses under 0.01 | 1 |
| Mean exposure, chosen against default | 0.3525 against 0.3470 (more exposed on 9 networks, less on 3) |

The fixed hold-out form gives the same verdict, and equal catches in every cell.

### 7.3 The pre-declared analysis (D54 item 4; `analysis/B4-analysis.json` `9e303760…4e92`, `ffee0df`; frozen before the run; *verified*, reproduced byte for byte by the B4 check)

- **The same trade as B3** (A3, A5). Averaged over budgets, the chosen weights catch more hidden paths (0.675 against 0.662; higher on 15 networks, lower on 5) and earlier (0.401 against 0.392), and detect less in the simulation (0.529 against 0.545; higher on 3, lower on 9).
- **Greedy stops early much more often on rule-drawn paths** (A4): at B = 3 on 19 networks (default) and 18 (chosen); at B = 4 on 36 and 35 of 40.
- **Mostly the same deployment** (A4). With every path known, the chosen weights place exactly the default's decoys on 36, 32, 31 and 28 networks at B = 1–4, and at every budget on 28 networks.
- **Decoys move to the entry machines** (A7): 87% of the default's decoys and 94% of the chosen weights' sit on entry machines.
- **The paths decide the placement** (A6). At the default weights, greedy places the same decoys under written and rule-drawn paths on only 9, 4, 2 and 1 of 40 networks at B = 1–4. The default's scores under the two path models correlate only weakly (Pearson 0.32), and its mean score is 0.549 under written paths against 0.533 under rule-drawn ones.
- **Per-network effects do not carry over** (A6). The sign of D agrees between B3 and Stage 2 on 12 of 40 networks; Spearman's correlation of D is −0.24 with the analysis's 10⁻⁹ tie rule (−0.25 with exact ties; the B4 check's wording note), Pearson's −0.16.

### 7.4 Expectations stated before the run (`tasks/B4.md` §5, committed in `ecd90db`; D54 item 5; *verified*)

| Expectation | What happened |
|---|---|
| The outcome is "no difference detected" (likely) | as expected |
| Stage 2's candidate sets are larger than L (likely) | as expected: 9.93 against 8.40 |
| Some rule-drawn paths run against a recorded connection's direction (likely) | as expected, and more than "some": 152 of 282 |
| Most decoys on entry machines, the chosen weights at least as many (likely) | as expected: 87% and 94% |
| Greedy stops early at B = 4 on many networks (likely) | as expected: 36 and 35 of 40 |
| Whether a network's D keeps its sign between B3 and Stage 2 (open) | mostly not: 12 of 40 |

*These expectations were written after B3's results were known (B4 opened after B3's check), though before Stage 2 ran. Their "as expected" is therefore weaker support than B3's expectations (§6.6), which were written on 30 November, before any run (the challenge, §14).*

**The reading fixed before the run:** "no difference detected" means B3's conclusion, that the default weights stand, also holds when the paths are drawn by the rule instead of written from the incident catalogue (D54 item 7).

---

## 8. Observations made after the results ⚠ POST HOC

> **Every number in this section was counted after B3 and B4 had run and been checked.** None was declared in advance, none carries a test, and none changes a verdict. All are in `data/tuning/analysis/posthoc-counts.json`, written by `scripts/tuning_posthoc.py` (`285dc4d`), which reads only the saved run files and imports nothing from the runner. **Counted twice**, by that script and by the B4 check thread's separate code (project files, `tuning/B4-check/`, and `tuning/B3-B4-thesis-analysis.md`), with equal results: centrality's 38 of 40 against greedy at the default weights and its median gap; greedy's 32 of 40 against random; the budget-by-budget scores, exposures and decoy counts in 8.1; the B = 2 hidden-path counts; all of 8.3 and 8.4 (also in D54 item 6, recounted by the B4 check); and the power table in 8.5. **Counted a second time by the challenge thread** (`data/tuning/challenge/`), with equal results: everything else in 8.1 and 8.2 (the other rows of the first table, the per-network counts, hidden-path figures at B = 1, 3 and 4 and same-decoy counts in the second, and the comparisons at the chosen weights and of centrality against random), which only the script had counted before; the challenge also recounted all of 8.3–8.5. So every number in 8.1–8.5 has been counted by at least two separate pieces of code. §8.6 and §8.7 were added by the challenge and are counted once, by its code (`data/tuning/challenge/recompute.json`). You approved including them, labelled, on 2 December at 19:57 UTC. In the thesis, keep the label.

### 8.1 Centrality scores higher than the optimiser on 38 of 40 networks

On the B3 test networks, per network (`posthoc-counts.json`: `b3_network_comparisons`):

| Comparison of network scores | Higher | Equal | Lower | Median gap | Mean gap |
|---|---|---|---|---|---|
| Undirected centrality against greedy, default weights | **38** | 0 | 2 | 0.080 | 0.081 |
| Undirected centrality against greedy, chosen weights | 38 | 0 | 2 | 0.068 | 0.080 |
| Undirected centrality against greedy, risk-blind weights | 37 | 0 | 3 | 0.055 | 0.061 |
| Undirected centrality against the variant (default weights) | 34 | 0 | 6 | 0.049 | 0.056 |
| Directed centrality (Phase D's) against greedy, default | 28 | 0 | 12 | 0.047 | 0.042 |
| Greedy, default, against the coverage-only optimiser | 25 | 0 | 15 | 0.013 | 0.006 |

**It is not only that greedy stops early.** Greedy never stops early at B = 1–2, so there both methods place the same number of decoys. Centrality still scores higher, at about the same exposure (`posthoc-counts.json`: `b3_centrality_vs_greedy_by_budget`):

| Budget | Score: centrality / greedy | Networks where centrality is higher / equal / lower | Exposure: centrality / greedy | Hidden paths caught: centrality / greedy | Same decoys |
|---|---|---|---|---|---|
| 1 | 0.368 / 0.295 | 27 / 5 / 8 | 0.174 / 0.176 | 0.401 / 0.254 | 14 of 40 |
| 2 | 0.594 / 0.512 | 32 / 1 / 7 | 0.343 / 0.348 | 0.671 / 0.502 (higher on 26, lower on 9) | 12 of 40 |
| 3 | 0.742 / 0.672 | 33 / 0 / 7 | 0.522 / 0.498 | 0.827 / 0.727 | 8 of 40 |
| 4 | 0.816 / 0.718 | 38 / 0 / 2 | 0.691 / 0.554 | 0.870 / 0.787 | 2 of 40 |

At B = 1–2 the largest difference is in hidden paths caught; the simulated detection and earliness gaps are smaller (B = 2: detection 0.677 against 0.646, earliness 0.434 against 0.387). At B = 4 centrality places 4 decoys against greedy's 3.25 and is clearly more exposed (higher on 34 networks).

The same holds on the testbed (seen data, D53 item 4): centrality 0.608, greedy 0.545; and D49 had already found undirected centrality beating greedy on both simulation measures at B = 2–4 on the testbed.

### 8.2 The optimiser scores higher than random placement on 32 of 40 networks

Greedy at the default weights against random placement's exact expectation: higher on 32, lower on 8, median gap 0.062 (`b3_network_comparisons`). At the chosen weights, 33 of 40. Centrality against random: 39 of 40.

### 8.3 The tuned weights' wins do not line up between B3 and B4 (also D54 item 6)

If the tuned weights were really better on some kinds of network, the same networks should tend to win under both path models. The sign of D agrees on 12 of 40 networks; from the two stages' own counts (20/9/11 and 15/15/10), independent signs would agree on 13.6 on average. The cross-table: both better 4, both equal 5, both worse 3; better in B3 and worse in Stage 2 on 7; worse in B3 and better in Stage 2 on 7 (`sign_agreement`). The per-network effect of the tuned weights behaves like noise, not like a stable property. *Reading: likely.*

### 8.4 Where the deployment actually changes, the tuned weights lose more often (also D54 item 6)

On a network where the chosen weights place exactly the default's decoys at every budget (with every path known), D comes only from the leave-one-path-out folds, since detection and earliness are computed on the full placement. Splitting by that (`placement_split`):

| | Network–stage cases | Better | Equal | Worse |
|---|---|---|---|---|
| Same full placement at every budget, B3 | 24 | 14 | 9 | 1 |
| Same full placement, Stage 2 | 28 | 10 | 15 | 3 |
| Full placement changes, B3 | 16 | 6 | 0 | 10 |
| Full placement changes, Stage 2 | 12 | 5 | 0 | 7 |
| **Full placement changes, both stages** | **28** | **11** | **0** | **17** |

The 28 cases are 16 networks in B3 and 12 in Stage 2 (the same 40 test networks appear in both stages). Most of the tuned weights' wins come from how greedy behaves when one path is hidden, not from a different real deployment. Where the real deployment changes, it gets worse more often than better (17 to 11). That split is within what chance gives: a sign test on it, for description only, gives p = 0.34, and the 28 cases are 22 distinct networks, 6 of which changed in both stages, so they are not independent (the challenge, §14). For a practitioner: re-tuning mostly leaves the deployment as it was, and when it does change it, there is no sign that the change helps.

The largest single loss (network 63 in Stage 2, D = −0.143) is all in the folds: both weightings place the historian at B = 1 with every path known, but with one path hidden the chosen weights catch 1 of 7 hidden paths where the default's catch 6 of 7 (D54 item 6; which machines the folds took is not saved, so the cause is unconfirmed).

### 8.5 How large a gain could the test have missed?

The pre-declared sign test has modest power with 25–31 untied networks. If the tuned weights truly won on a share p of untied networks, the chance the test detects it (exact; `sign_test_power`):

| True win share | 31 untied (B3) | 25 untied (Stage 2) |
|---|---|---|
| 60% | 0.14 | 0.15 |
| 70% | 0.54 | 0.51 |
| 75% | 0.77 | 0.73 |
| 80% | 0.93 | 0.89 |

So the sign test alone could miss a moderate, consistent advantage. Three other facts narrow it down: the median gain is bounded at 0.024 (B3) and 0.012 (Stage 2), about 4% and 2% of the default's score (*verified*); the wins do not recur on the same networks (8.3); and where the deployment changes the tuned weights mostly lose (8.4). Centrality's lead (about 0.08, 8.1) is three to seven times larger than either bound.

### 8.6 Would another test have given a different answer? (added by the challenge)

The sign test was fixed before any run (D51 item 12). It asks whether the tuned weights win more often than they lose, and needs no assumption about the shape of the differences, but it ignores how large each win or loss is. As a check made after the results, three tests that use the sizes, on the same 40 differences D (`data/tuning/challenge/recompute.json`):

| | B3 (written paths) | Stage 2 (rule-drawn paths) |
|---|---|---|
| Sign test (the declared one) | p = 0.150 (20 / 11) | p = 0.424 (15 / 10) |
| Wilcoxon signed-rank, exact, zero differences dropped | p = 0.84 | p = 0.39 |
| Sign-flip permutation test on the mean D (200,000 draws, fixed seed) | p = 0.90 | p = 0.72 |
| Mean D, with a 95% t-interval | 0.0009 [−0.013, 0.015] | 0.0021 [−0.009, 0.013] |
| Mean size of a win / of a loss | 0.034 / −0.058 | 0.031 / −0.038 |

All agree: no difference. In B3 the tuned weights won more often but lost by more, so the declared sign test, which counts only wins and losses, was the test most favourable to them. In B3 the 95% interval for the mean gain (at most about 0.015) is also tighter than the one for the median (0.024); in Stage 2 the two are about the same (0.013 and 0.012). The ties are clean: every D counted as tied is exactly 0, and the smallest D counted as a win or a loss is 0.0010 (B3) and 0.0039 (Stage 2), far above the 10⁻⁹ tolerance, so rounding noise decided nothing. *Post hoc; no verdict changes.*

### 8.7 How much of the chosen weights' edge on the tuning networks was selection? (added by the challenge)

Picking the best of many weightings on the same networks that score them flatters the winner. On the 40 tuning networks the chosen weights beat the defaults by 0.0053 (better on 18 networks, equal on 16, worse on 6); on the test networks the gain was 0.0009. Only 13 of the 416 weightings allowed by the exposure cap scored above the defaults on the tuning networks at all, and the runner-up, (1, 3, 2, 2, 0.5), was 0.002 below the chosen one. The risk-blind weights behave differently: their gain of 0.0148 on the tuning networks held on the test networks (0.0203). That fits the reading in §6.4 that the Risk term does real work, while fine-tuning the other weights does not carry over to new networks. *Post hoc, descriptive (`data/tuning/challenge/recompute.json`).*

---

## 9. What the results mean

### 9.1 The weights (verified, with the post-hoc support labelled)

A systematic, pre-registered search over 750 weightings found nothing better than the defaults on unseen networks, under two very different path models. Whatever per-network differences exist are small (median gain bounded at 0.012–0.024) and behave like noise (8.3, post hoc). The defaults (1, 1, 1, 1, 0.1) were set as declared conventions before the study (D33); the study now gives an examiner a concrete answer to "why these weights?". Tuning is not where the method's performance can be improved.

### 9.2 Centrality: why it scores higher (likely, not verified)

The thesis should state the centrality result plainly and explain it. Four reasons, from most to least important in our reading:

1. **Fitting the known paths.** Greedy maximises F over the 6–7 training paths in each fold. A central chokepoint lies on many routes, including the hidden one. The gap is largest in hidden paths caught (B = 2: 0.671 against 0.502, 8.1), which fits this. It is most likely a generalisation gap rather than a search failure: greedy is F-optimal in 391 of 480 cells (D53 item 4), though how the exact F-optimum would score was not computed for the other 89 (*likely*, not verified).
2. **The simulation favours undirected centrality by construction.** Simulated attacks walk the connections without direction and without the Attacker node (`src/evaluation/simulation.py`, `route_graph`, read by the B4 check), which is exactly the graph undirected betweenness is computed on. Two of the score's three parts are therefore aligned with that comparator. Phase D's directed centrality, without that alignment, leads by less (28 of 40, mean gap 0.042, 8.1).
3. **The score charges nothing for decoys or detectability.** At B = 3–4 greedy stops early because a further decoy would add risk and cost to F without catching a known path (26 of 40 networks at B = 4), while centrality always fills the budget. The score counts only what the extra decoy catches. At B = 4 centrality places 4 decoys against 3.25 and is more exposed (0.691 against 0.554).
4. **The study chose the strongest comparator on purpose.** D49 made undirected centrality the primary comparator because it was the strongest definition tried, so that the choice could not flatter F.

Reasons 2–4 explain part of the gap but not all of it: at B = 1–2, with equal decoys and about equal exposure, centrality still scores higher on 27 and 32 of 40 networks (8.1). The honest summary is: **on these generated networks, the optimiser does not beat a structural heuristic at catching unseen attacks.**

### 9.3 What the optimiser offers that centrality does not

These are properties of the method, verified in its definition and code. The study's score does not measure them, so the study gives no evidence on whether they are worth the interception gap; that is a design trade-off for the thesis to discuss, not a result.

| Property | Optimiser (F with greedy) | Centrality |
|---|---|---|
| Uses a declared threat model | yes: decoys are placed against ATT&CK-built attack paths; the placement follows the paths (A6: same decoys under the two path models on only 9, 4, 2, 1 of 40 networks) | only through the candidates: in this study it ranks the same candidates as greedy (the machines on the known paths, or on the training paths in each fold) by network shape alone, so it is not path-blind, but it ignores what the paths say (their steps, techniques and targets) |
| IEC 62443 zones and conduits, criticality and damage as numeric inputs | yes, through CritProt (security level by zone, conduit security by the edge rule, damage; `formal-problem-definition.md`) | no |
| Prices detectability and cost | yes: the Risk and Cost terms; the cap and the risk-blind result show the Risk term changes placements (6.4) | no: picks the most central candidates whatever their detectability |
| Stops when a further decoy adds risk without catching a known path | yes (B = 4: 3.25 decoys on average, 26 of 40 networks) | no: always fills the budget |
| Explains each decoy | yes: which paths it intercepts, at which step, which terms it raises; the explanation layer checks every number and asset against the facts (`src/explain/`) | only "many shortest routes pass here" |
| Exact on its own objective | F-optimal in 391 of 480 test cells and 12 of 12 testbed cells (D53) | no objective |

The flip side of the first row is the method's main dependency: if the declared paths are wrong, the placement follows them. With rule-drawn paths instead of written ones, greedy's placement differs on almost every network (A6).

**How this fits the novelty claim.** The working claim (A28, D47, D49) is that no published work selects deception positions in a multi-zone OT/ICS architecture by maximising a stated composite objective under a budget, with IEC 62443 zones and conduits and criticality as numeric inputs and the interception stage along ATT&CK-built paths as a scored term, *evaluated* against random and centrality baselines. It is a claim about the method's combination, not its superiority, so these results do not threaten it. D41 already changed "validated" to "evaluated" because Phase D's verdicts were mixed; this study confirms that wording is right. The evaluation against both baselines has now been done twice, on the testbed and on 80 generated networks, and its outcome (beats random, does not beat undirected centrality) is reported as it came out.

### 9.4 The candidate pipeline

Because L equals the path rule on all 80 networks (§4), the study's results do not depend on the AI plausibility review. The same fact means the review did no filtering on these networks, so the study gives no evidence for or against Filter 1's value. *Verified.*

*Outside the study (added 2 December 2026, at your request, after every result existed):* the same 918 cards were scored a second time on a free Colab GPU with the same frozen scorer, model digest, Ollama version and settings. The Filter 1 outcome was the same on 912 of 918 cards (99.3%); all six differences turn on the Interaction answer, and 838 cards (91.3%) got all four answers the same. Suggested wording: "Re-scoring on a second GPU changed the Filter 1 outcome of 6 of 918 cards (0.7%)." It is not study input and changes nothing above (`data/tuning/side-checks/colab/`; D53's addition). *Verified* (the comparison re-made from the saved files).

---

## 10. Limitations

| Limitation | Effect | Status |
|---|---|---|
| The generator is the main assumption (T9): 80 synthetic networks of 7–15 machines built from the testbed's parts and rules | Results speak only to networks from this rule | verified (D51 item 18) |
| Written paths come from reported incidents, which over-represent what gets reported; three internet-exposed-device routes rest on hacktivist incidents; eight routes' step structure is declared | Written paths may not match real attackers | verified (D51 item 18, D52 item 2) |
| The route rule ignores connection direction (152 of 282 paths take a reverse hop) and never targets HMIs or workstations | Stage 2 is a stress test, not a realistic alternative | verified (D54 item 9) |
| The sign test's power is modest (about 0.5 at a true 70% win share) | A moderate consistent effect could be missed; narrowed by the bounds and the cross-stage check | power post hoc (8.5) |
| The score weighs three measures equally and charges nothing for exposure or decoys | Methods that place more, or more detectable, decoys are not penalised; this favours centrality at B = 3–4 | verified (definition) |
| The simulation routes on undirected connections, the graph undirected centrality is computed on | Two of the score's parts are aligned with that comparator | verified (code, B4 check) |
| The exposure cap is enforced on the tuning networks only | The chosen weights are slightly more exposed out of sample, in both stages | verified |
| The j2 sample can show only hard-No disagreements, since Mostly No passes Filter 1 | 0 of 133 bounds the hard rejections the laptop missed (at most 2.7% at 95%), not its levels, which differed on 127 of 133 | verified (the challenge) |
| The validation read every rejected card but a fifth of the passed ones | It could add candidates for certain and remove them only by sampling; the sample found none to remove | verified (the challenge) |
| B4's expectations were written after B3's results were known | Their "as expected" is weaker support than B3's, written before any run | verified (the challenge) |
| The comparators, the variant and §8's counts are descriptive, with no test | Not to be presented as tested findings | verified (D51 item 12) |
| The risk-blind weights, the variant and the comparators were not run on Stage 2 | No robustness evidence for those results | verified (D52; D54 item 9) |
| Candidates scored by a 4B laptop model and validated by an AI agent, not a human; V was a per-type calibration | Disclosed; no effect on these results (L equals the path rule) | verified (D51 item 7; plan §8) |
| One study, one run; leave-one-path-out with 7–8 paths per network | No replication; small samples per network | verified |
| The design was written knowing Phase D's results and D48–D49's post-hoc numbers | Disclosed in D51 item 2 | verified |
| The whole pipeline was run and checked by Claude threads; the independent checks were separate threads, not separate people | Disclose in the thesis | verified |
| Token use was not measured from V1 on, by your rule of 2 December | The study's measured cost covers only the work up to L's check (plan §8) | verified |

---

## 11. What the thesis may claim, and what it must not

### 11.1 Supported (suggested wording, yours to change)

- *"On networks from our generator, re-tuning the objective's five weights under an exposure cap did not improve placements on unseen networks (no difference detected, 20 better, 9 equal, 11 worse, p = 0.15). The result held when the attack paths were drawn by a route rule instead of written from documented incidents (15, 15, 10, p = 0.42). The default weights stand."* (D53, D54; verified.)
- *"Any typical per-network gain from tuning is at most about 0.02 on a 0–1 score (95% bound on the median: 0.024 and 0.012), and the networks where the tuned weights won under one path model were not those where they won under the other."* (Bounds verified; the second clause post hoc, labelled.)
- *"Removing the detectability charge raises the score with more exposure (improves, with more exposure: 32 better, 4 equal, 4 worse); the Risk term trades some interception for less detectable decoys."* (D53 item 4; verified.)
- *"Placements are driven by the declared attack paths: with the same network and weights, the two path models gave the same placement on at most 9 of 40 networks."* (D54 A6; verified.)
- *"The evaluation was pre-registered; every input was frozen and hashed; the tuning choice was committed before any test network was scored; the robustness analysis was frozen before it ran; and every result was recomputed by a separate check."* (Verified.)
- *"In a descriptive comparison made after the results, undirected betweenness centrality scored higher than the optimiser on 38 of 40 test networks, including at one and two decoys, while the optimiser scored higher than random placement on 32 of 40."* (Post hoc; keep the label and "descriptive".)

### 11.2 Not supported (must not be claimed)

- That the tuned or default weights suit a real plant, or improve the testbed (D51 item 17; on the testbed the chosen weights change nothing).
- That the optimiser beats centrality at catching attacks. On these networks it does not.
- That the defaults are optimal, or equivalent to the tuned weights. No difference was detected; equality was not shown.
- That the variant is better than greedy (it cannot score lower by construction; D51 item 17).
- That the candidate sets were reviewed by a human (D51 item 7).
- That the laptop model alone gives the same candidates: it would have left out 14 on-path machines, which the validation put back (§4).
- That the risk-blind weights improve the score "only by" placing more exposed decoys: use the label "improves, with more exposure" (D53's addition).
- Anything about real attack paths beyond these two path sources and this generator.
- Any of §8 as a tested finding.

### 11.3 How the contribution can be framed (likely)

1. A formal, explainable, risk-aware placement model: the novel combination of A28.
2. A reproducible, pre-registered evaluation with integrity controls, on the testbed (Phase D) and on 80 generated networks (this study).
3. Findings that define where the method helps: the defaults are robust to tuning and to the path model; a structural heuristic is a strong baseline at catching unseen attacks; the declared paths drive placement. So the method fits when the threat model's paths are trusted and when each decoy's justification, criticality, detectability and cost matter; it is not the best choice when attacks may take any route and only interception counts.
4. Future work, not tested here: a structural term (such as centrality) inside F, or a hybrid that keeps F's explanations and risk pricing while covering chokepoints.

### 11.4 Questions an examiner is likely to ask

| Question | Answer, with where the evidence is |
|---|---|
| Isn't "no difference" just low power? | Partly possible for a moderate effect (8.5), but the median gain is bounded at 0.012–0.024 (6.2, 7.2), the wins did not recur across path models (8.3), and where the deployment changed the tuned weights mostly lost (8.4). Tests that weigh the size of each difference also find nothing (Wilcoxon p = 0.84 and 0.39; the 95% interval for the mean gain tops out at 0.015), and in B3 the declared sign test was the one most favourable to the tuned weights (8.6). |
| Why a sign test, not a t-test or Wilcoxon? | It was fixed before any run (D51 item 12) and assumes nothing about the shape of the differences. After the results, the other tests were run on the saved differences for comparison, and all agree (8.6). |
| Why not just use centrality? | On interception of unseen attacks in our synthetic networks, centrality does better, and we report it (8.1). The optimiser adds a declared threat model, zones and conduits, risk and cost pricing, a stopping rule and checked explanations (9.3), which the score does not value. Whether that is worth the gap is an operator's choice. Since D41 the claim says "evaluated against" the baselines, not "validated against" or "beats". |
| Why does centrality win? | Greedy fits the known paths, while chokepoints also lie on unseen routes; the simulation's routes are undirected, as undirected betweenness is; the score does not charge for decoys or detectability; and we picked the strongest centrality on purpose (9.2). |
| Were the results cherry-picked? | No: inputs frozen and hashed first, the choice committed before testing, Stage 2's analysis frozen before it ran, nothing re-run, two independent recomputations (§5). |
| Was the AI candidate review a weakness? | It made no difference here: the candidate set equals the path rule on all 80 networks (§4). Its value was not shown here either. |
| The cap failed on the test networks? | The cap is enforced in sample; out of sample the chosen weights were 0.005 more exposed, and the verdict did not depend on it (6.2). |
| Why did tuning change nothing on the testbed? | The chosen weights give exactly the default's placements there (6.5); the testbed was never the test. |

---

## 12. What was not done

- **The path-rule repeat of B3:** not run, because its inputs are identical to the primary run's (§4); your decision of 2 December, 16:49 UTC (D52's addition).
- **The risk-blind weights, the variant and the comparators on Stage 2's paths:** outside the frozen design (D52), not run. They could only be added as a labelled exploratory run at your explicit request; they cannot change any verdict, and running them now invites "forking paths" criticism. Not recommended.
- **Stage 3 (AI-written paths):** dropped at stop S1 (plan §2 (k)).
- **The 60-network cut:** not used; all 80 networks ran (plan §2 (r)).
- **WN** (Windows line endings and the Node launcher): outside the study (plan §6). Its line-ending part is done (`.gitattributes`, D50's addition), so a clone on Windows keeps every frozen hash (checked in `handoffs/FC.md`); its Node launcher fix waits until after 4 January and is not part of the merge.
- **Re-runs:** none.

---

## 13. Where the evidence is

Files and the commit that holds them; SHA-256 from `data/tuning/ledger.csv`, where every row is checked at its commit.

| File | SHA-256 | Commit | Checked by |
|---|---|---|---|
| `data/tuning/networks/networks.jsonl` | `690cb6c1…4846` | `5d7914c` | coordinator (B2b), both checks |
| `data/tuning/paths/stage2.jsonl` | `e9b3c7fa…6c56` | `5d7914c` | B4 check (all 40 regenerated) |
| `data/tuning/review/laptop/SHA256SUMS` (the 160 answer files) | `e557130f…a5a4` | `511affd` | coordinator (L) |
| `data/tuning/review/validation/summary.json` | `db0dd36e…d2c9` | `16a4ab9` | coordinator (V2) |
| `data/tuning/review/candidates.csv` | `48a18978…41d3` | `603ea77`, frozen `6d0b802` | coordinator (G2), both checks |
| `data/tuning/runs/tune-L/choice.json` | `4330dd61…cd48` | `63bc55d` | B3 check |
| `data/tuning/runs/tune-L/results.json` | `823a1a44…adb8` | `63bc55d` | B3 check |
| `data/tuning/runs/test-L/results.json` (and `networks/41–80.json`) | `260fe69d…c743` | `068fbca` | B3 check |
| `data/tuning/runs/testbed/results.json` | `27318d83…c161` | `fe78f4b` | B3 check |
| `data/tuning/runs/stage2/results.json` (and `networks/41–80.json`) | `d6b3e81f…d9ab` | `1c3656b` (run `1b617df`) | B4 check |
| `data/tuning/analysis/B4-analysis.json` | `9e303760…4e92` | `ffee0df` | B4 check (byte for byte) |
| `data/tuning/analysis/posthoc-counts.json` (post hoc) | `42576188…1282` | `285dc4d` | agrees with the B4 check's separate count |
| `data/freeze/tuning-manifest.json` (125 files) | `7454b784…3322` | `ecd90db` | both checks |
| `docs/00-decisions-log.md`: D51, D52, D53, D54 | in `ledger.csv` | D53 `c1d2fa2`, D54 `8a0a145`; checked statuses `ecd90db`, `51744bc` | both checks |
| `data/tuning/handoffs/B3-check.md`, `B4-check.md` | in `ledger.csv` | `6b94758`, `51744bc` | — |
| `data/tuning/side-checks/colab/` and `tools/colab/` (outside the study: the Colab re-scoring, §9.4) | in `ledger.csv` | in `ledger.csv` | comparison re-made, identical |
| `data/tuning/handoffs/X-challenge.md` and `data/tuning/challenge/` (the challenge's log, scripts and outputs, and an archive of the B3 and B4 checks' scripts) | in `ledger.csv` | in `ledger.csv` | — |
| `data/tuning/handoffs/FC.md` (the final check before the merge) | in `ledger.csv` | in `ledger.csv` | — |

## 14. What the challenge changed

The thread "Challenge and re-verify all tuning results" (2 December 2026) tried to break every claim here; its log, with each challenge, its verdict and its evidence, is `data/tuning/handoffs/X-challenge.md`, and its code and outputs are in `data/tuning/challenge/`. It ran no study stage and changed no frozen file or result. What it found:

- **Held:** every verdict and every number of B3, B4 and §8, recomputed from the saved cells with separate code (one exception below); every saved per-network result (tuning 40, test 40, Stage 2 40), all 80 networks and all 40 Stage 2 path sets reproduced exactly by the frozen code, in a scratch folder; all 169 ledger rows and all 125 frozen files; the order of commits and pushes (GitHub's log shows 70 pushes in one unbroken fast-forward chain since the branch was made, with no force-push); the exposure cap, the tie rule and the fairness of the centrality comparison (same candidates, same budget).
- **Corrected:** the coverage-only optimiser's mean exposure, 0.437, not 0.438 (§6.4; D53's addition).
- **Reworded, so that no sentence claims more than the data show:** §0 items 3, 5 and 6; the validation's effect and the meaning of 0 of 133 (§4); the 40/40/40 split of exposed devices (§2); the 17-to-11 split (§8.4); "not a search failure" (§9.2); centrality's use of the paths (§9.3); the merge's timing (§0).
- **Added:** §8.6 (other tests), §8.7 (selection), the note on B4's expectations (§7.4), three rows of §10, one of §11.2 and one of §11.4.

*Status: written on 2 December 2026 from checked files; no stage run, no frozen file changed. The B3 and B4 numbers are verified; §8 is post hoc and labelled; interpretations are marked likely. Challenged and re-verified the same day (§14). Reference: D26, D33, D37, D41, D45, D49, D51–D54, plan §2, §4, §9, `03-tuning-study.md`, `data/tuning/tasks/RP.md` §6.*
