# Testing and tuning: the execution plan

*Version 1.1, 1 December 2026 (v1.0 of 30 November, with the design chat's handover and your addendum, both in `data/tuning/handoffs/M0-close.md`: two readings per thread, the VT budget test, the 10-minute rule for B2b, the Windows task WN). Since v1.1 this project runs the whole study; the design chat is consulted only if you ask. The coordinator conversation of the Claude Code project "iDECOP-ICS testing and tuning" keeps this plan; the chat that drafted it handed over at v0.2. It lives on branch `tuning-study`, is changed in place, and every change is logged in §11. Since v0.3, no item in §2 is OPEN; the items marked "proposed" are decided by you at the D51 review (§6, stop S1). Since v0.4, D51 is written (batch B1). Since v1.0, every §2 item is decided: you accepted all of D51's proposed items as recommended at stop S1 (30 November, 18:00 UTC). Batch R, which writes documents only, may run now. No study code is written or run until D51 is committed (§2 (i)), and B2a does not start until you have decided at stop S1. Since G1 (30 November, 20:21 UTC; 1 December, 01:51 IST), the study's size, validation scope and schedule are fixed by your decision (`data/tuning/tasks/G1.md`; `plan.json`'s `g1` block). Since RP (1 December, 15:29 UTC; 20:59 IST), the schedule to the deadline of 19 December, the rule that takes the cuts and the checkpoints are fixed by your decision (`data/tuning/tasks/RP.md`; D51's RP note).*

## 1. Purpose and limits

- **Purpose:** the tuning study of D37 item 7 and D45 item 2. It asks whether tuned weights, or a declared variant that fills the budget, improve placements on networks the tuning never saw.
- **Design:** D51 in `00-decisions-log.md`, written by batch B1, with its specification in `docs/03-tuning-study.md` and its values in `data/tuning/plan.json`. The two drafts in `data/tuning/design-drafts/` are superseded. Where D51 disagrees with §2 of this plan, **§2 governs**.
- **Unchanged:** Phase D's results, its frozen files and its manifest. The testbed keeps P1–P5.
- **How progress is checked:** against this document. Every batch has acceptance checks (§6). Its status, its evidence and its measured tokens go into §8.

## 2. Decisions

| ID | Decision | Status | Value |
|---|---|---|---|
| a | Data | decided by you at stop S1 (30 November), as recommended | Generated networks from the testbed's building blocks: half for tuning, half for testing |
| b | Weights | decided by you at stop S1 (30 November), as recommended | α ∈ {0, 1}; β, γ, δ ∈ {0, 0.5, 1, 2, 3}; ε ∈ {0, 0.1, 0.5}; K = 4. That gives 750 combinations, of which 716 give distinct placements. α and K get few values because changing them only rescales the other weights, except α = 0, which switches the coverage term off |
| c | Exposure cap | decided by you at stop S1 (30 November), as recommended | The chosen weights may not make the decoys more exposed than the default weights; the uncapped choice is reported beside them |
| d | Budget-filling variant | decided by you at stop S1 (30 November), as recommended | Greedy, with unused budget filled by centrality (undirected, no Attacker node) |
| e | Hidden-path test | decided by you at stop S1 (30 November), as recommended | Per-fold candidate set primary, fixed set beside it |
| f | Margin | decided by you at stop S1 (30 November), as recommended | None beyond 10⁻⁹; losses under 0.01 counted |
| g | Verdict | decided by you at stop S1 (30 November), as recommended | Two-sided exact sign test at 0.05 on the test networks, with four outcomes: improves; improves, with more exposure; no difference detected; worsens |
| h | Freeze | decided by you at stop S1 (30 November), as recommended | The study's own manifest; `evaluate.py` and Phase D's files untouched |
| i | Order | decided by you at stop S1 (30 November), as recommended | D51 committed before any study code |
| j | Per-network candidate inputs | confirmed by you (30 November) | Your laptop's model scores every machine on the plausibility rubric, and Claude validates. The path-rule set is reported beside it |
| j1 | Plant profiles | decided by you (30 November): A | Templates from the testbed's own profile texts by machine type; no tokens. (B, written by Claude, about 4 M more, not taken) |
| j2 | Validation scope | decided by you (30 November): A | Every card the laptop model rejects, plus a fixed-seed 20% sample of the rest (about 2.5 M for 80 networks). The sample's disagreement rate with the laptop model is reported with the results. At G1, VT's overturn rate is weighed as well as its cost when the validation scope is fixed. (B, every card, about 7 M, not taken). *G1 (your decision, 30 November): A kept; a V thread whose sample disagreement on the Filter 1 outcome is above a quarter stops and reports* |
| o | Attack catalogue | decided by you (30 November): A | Built once in batch R from documented incidents (at least 20, about 13 distinct routes), then frozen. The internet-exposed device routes are included; they need one new connection rule, which D51 states as an extension of (a) (D51 item 4; its values are proposed). Batch R found 22 incidents and 12 routes; R06 (jump host → switch → PLC, P5's route) is dropped by your decision of 30 November, and the testbed keeps P5. (B, only routes on existing connections, about 11, not taken). *G1 (your decision, 30 November): B2b gives each step of the eight new routes (R02, R07–R13) a technique ID and name from the catalogue, matching its tactic label (D51's G1 note). B2b (your decision, 1 December, 02:23 UTC): 15 of the 20 steps have such a technique; on the other 5 the tactic label follows the technique the incident records (option A; D52, `tasks/B2b-techniques.md`)* |
| q | Paths per network | decided by you (the 7–8 cap) | 7 per network, or 8 for networks of 15 or more machines, spread evenly across the routes each network can hold. A fixed-seed draw picks which routes when there are more than 8; repeats of routes on other machines fill in when there are fewer than 7 |
| r | Networks | decided by you at stop S1 (30 November), as recommended; fixed by you at G1 (30 November, 20:21 UTC) | 80 (40 tuning, 40 test), at least 60, fixed at gate G1 from measured cost. *G1: 80, with the declared 60-network subset (tuning 1–30, test 41–70) allowed for cost alone, only before the first V thread starts (`tasks/G1.md` §3)* |
| k | Path stages | decided by you at stop S1 (30 November), as recommended | Stage 2 (the route rule, in code) generated and frozen up front, and run after the test; Stage 3 (AI-written paths) dropped |
| p | Stage 2 candidate set | decided by you (30 November): A | The path rule. (B, laptop scoring and Claude review again, about 6 M more, not taken) |
| s | Where the work runs | decided by you (30 November) | A Claude Code project: the coordinator conversation keeps this plan, starts a thread for each batch and verifies. Threads run in the cloud, except the laptop-scoring thread, which runs on your computer through Remote Control |
| u | Branch | decided by you | All work on `tuning-study`; main untouched until the merge |
| w | Commits by threads | confirmed by you (30 November) | Threads commit and push to `tuning-study` only, never to main, with no attribution trailers. Only you merge into main |
| x | Python version | decided by you (30 November), after Claude checked | 3.14, recorded in D50: Phase D reproduces byte for byte on it, and the frozen lock is unchanged |
| v | Plan type and budget | reading confirmed by you (30 November); plan type Pro (from LT's usage card); budget test added by you (1 December) | 30 November–9 December working, 10–14 December buffer, at 65% of each weekly limit, with each thread inside one five-hour window. *Under test in VT (§8, your addendum of 1 December):* if the threads turn out to run on your free credit, the budget becomes the credit, capped at $50 for the whole study, instead of 65% of the weekly limit. *G1 (your decision, 30 November): until Thursday 3 December, 04:30 IST, the 65% rule and the one-heavy-thread-a-day rule are lifted by your message; then both apply again, and next week is the reserve. You used the free full reset on 30 November (about 19:58 UTC). The budget test's verdict waits for your readings* *Your message of 1 December (15:15 UTC, 20:45 IST): all testing and tuning is finished by 19 December 2026; the final dates and what "finished" means are in §8. That replaces the window above (working to 9 December, buffer 10–14 December) as the outer limit. The schedule inside it is set at the re-plan stop RP (`tasks/RP.md`), before any V thread.* *RP (your decision card, 1 December, 15:29 UTC): approved as recommended. The milestones are RP §6, the rule that takes the cuts (a)–(d) in your order is RP §9, and the checkpoints (12, 16 and 19 December) are RP §10; D51's RP note records the values of `g1` they replace. (a), a fresh coordinator conversation, is taken now; the rest is decided by the rule from your readings around L's check, before V1* |

## 3. What the study will contain

These are expected values. The exact counts are recorded when the networks are generated.

| Item | Count |
|---|---|
| Networks | 80 (40 tuning, 40 test), or 60 if gate G1 cuts |
| Machines per network | 6–17, about 11.5 on average |
| Attack catalogue | at least 20 documented incidents, giving about 13 distinct routes, the five existing ones included |
| Written attack paths per network | 7, or 8 for networks of 15 or more machines |
| Written attack paths in total | about 570 (80 networks) |
| Stage 2 route-rule paths | about 285, for the test networks |
| Weight combinations | 750 |
| Budgets | 1–4 |
| Cards your laptop scores | about 920 (80 networks) |

- **The first screen of the routes** is from the design chat, from memory, and every row is verified in batch R. *[v0.4: superseded by `03-attack-catalogue.md` §1 and §5: 12 routes, R06 and R14 dropped.]*

  | Route | Example incidents |
  |---|---|
  | workstation → PLC → HMI | Stuxnet |
  | workstation → PLC | INCONTROLLER 2022 |
  | jump host → RTU | Industroyer 2016, Industroyer2 2022 |
  | firewall → exposed workstation | reconnaissance, such as Xenotime 2019 |
  | workstation → historian → workstation | Havex/Dragonfly 2014 |
  | jump host → switch → PLC | the backup conduit (P5) |
  | jump host → HMI → PLC | Oldsmar 2021 (contested) |
  | jump host → HMI → RTU | Ukraine 2015, Sandworm 2022 |
  | jump host → workstation → PLC | TRITON 2017's movement |
  | firewall → exposed PLC | Unitronics 2023, FrostyGoop 2024, Israeli water 2020, Bowman Dam 2013 |
  | firewall → exposed HMI → PLC | BlackEnergy2 2014 |
  | jump host → HMI (wiper, ransomware, screen capture) | CaddyWiper 2022, EKANS 2020, Dragonfly 2.0 2017 |
  | firewall → historian → HMI | candidate, kept only if R finds a documented incident |

- **Out of scope:** IT-only incidents (Colonial, Norsk Hydro, NotPetya), Maroochy (an insider over radio) and Fuxnet (sensor networks).

## 4. Where everything is stored

```
data/tuning/
  plan.json                 the frozen plan: grids, seeds, counts, budgets, rules (written in B1)
  design-drafts/            the two D51 drafts, superseded once B1 commits D51
  tasks/<batch>.md          the coordinator's task for each thread
  handoffs/<batch>.md       each thread's closing note (template in §5)
  sessions.csv              one row per conversation or thread: tokens measured and planned, usage-page %
  ledger.csv                one row per file produced: batch, path, SHA-256, commit
  networks/                 the networks, generated once and frozen (networks.jsonl + hashes)
  paths/stage2.jsonl        the route-rule paths, frozen up front
  review/
    packets/                what the scorer saw, one file per network
    laptop/                 the laptop model's raw output, run metadata and summary
    validation/             Claude's decision and reason for each card, with thread and date
    candidates.csv          the final candidate set per network, with the path-rule set beside it
  runs/<run-id>/            run.json, results.json, log.txt (tune, test, testbed, stage 2)
  runs/index.csv
data/freeze/tuning-manifest.json
docs/03-attack-catalogue.md, docs/03-tuning-study.md, docs/03-tuning-study-results.md
```

**Branch rules:**
1. `tuning-study` is created from main at `c8a402a`, and all work commits there.
2. Never rebase, squash or force-push the branch. The freeze manifest and the order of commits (design before code, choice before test) are proved by commit hashes.
3. The merge into main happens after the results, with `git merge --no-ff tuning-study`, and is done by you.
4. Optional tags at the milestones: `tuning-design`, `tuning-frozen`, `tuning-results`.
5. The old claude.ai Project's Project Knowledge keeps mirroring main, and is synced after the merge.

## 5. The cycle for every batch

1. **Task:** the coordinator writes `data/tuning/tasks/<batch>.md`, holding what to read, the work, the files to produce, the acceptance checks, the token estimate, and when to stop and ask you. It then starts a thread on it.
2. **Work:** the thread checks out `tuning-study` at the named commit, does the work and runs its acceptance checks.
3. **Close:** the thread measures its own tokens with `/usage`. It writes `handoffs/<batch>.md` and adds its rows to `sessions.csv` and `ledger.csv`. It commits and pushes to `tuning-study`, if (w) is confirmed.
4. **Verify:** the coordinator checks out that commit and confirms that every file in the handoff is present with a matching SHA-256. It re-runs the self-tests, and the manifest check once a freeze exists, and compares tokens with the plan. It updates §8, then starts the next task, shrinks it, or holds it for a day.
5. **Failure:** a missing file, a hash mismatch or a failed test stops the plan. The fix is a new task, recorded as a defect in its own decisions-log entry (D39 item 1). Nothing runs past a failed check.
6. **Your part:** answer the decisions the coordinator asks; let the laptop-scoring thread run on your computer; give the coordinator the two readings before and after every thread (§8, the two-reading rule).

**The coordinator's standing duties** (from the design chat's handover, item 4):
- At every stop, explain the question plainly first, with the options and a recommendation, and check that you have understood before recording your decision.
- Before B3's and B4's results are reported, a separate thread that did not produce them checks them against the manifest, this plan and D51.
- When the coordinator conversation grows long, close it with a handoff and start a fresh one from this plan and the latest handoff.
- At MG, give you a table of the claude.ai Project Knowledge docs that changed, for you to sync.

**The handoff template:**
```
# <batch> handoff
Started from commit: <hash>     Date: <date>     Thread: <name>
Done: <one line per task>       Not done / deferred: <…>
Files: <path — SHA-256> (also in ledger.csv)
Checks run: <command — pass/fail>
Tokens: <from /usage>; plan was <x>
Decisions needed from the user: <none / list>
Next batch can start: yes / no, because <…>
```

## 6. The batches, in order

| ID | Thread | Work | Accepted when | Estimated tokens | Day |
|---|---|---|---|---|---|
| M0 | the design chat (done) | design, measurements, this plan to v0.2 | handed over | 2.6 M effective, measured over its first 44 requests (13.5 M metered); later turns not measured | 1 |
| C0 | coordinator | read this plan; ask you the open items in §2; record the answers here (v0.3) | §2 has no OPEN item (done, v0.3) | about 0.2 M | 1–2 |
| R | cloud | the attack catalogue: `docs/03-attack-catalogue.md`, `docs/sources.md` entries, screened-out incidents with reasons | every route backed by at least one incident with a free primary source opened and read; ATT&CK IDs checked on attack.mitre.org; unreadable free sources listed for you with links | 2–3 M | 2 |
| B1 | cloud (pilot, part 1) | the final D51, `docs/03-tuning-study.md`, `plan.json`, `sessions.csv`, `ledger.csv`; index, phases and timeline; this plan to v0.4 (v1.0 at S1) | D51 matches §2; `plan.json` parses; registry counts right | 0.7–1.2 M | 3 |
| S1 | coordinator, then you | **stop:** show you D51 explained plainly, and wait for your decision. The items marked "proposed" in §2 are decided here, and §2 is updated | your decision recorded in §2 and §11 | about 0.1 M | 3 |
| B2a | cloud (pilot, part 2) | the generator (catalogue routes, path rule, profile templates), the packet export, the scoring script; generator self-tests on seeds from 90001 | self-tests pass; the generator rebuilds the testbed's 18 connections, and P1–P4 from routes R01, R03, R04 and R05, with P5 supplied as the testbed's own path (D51 item 5) | 1.0–1.5 M | 3 |
| LT | your computer, through Remote Control | score 5 trial networks with Ollama | every card answered or marked failed; hashes written | under 0.1 M | 3–4 |
| VT | cloud | validate the 5 trial networks; measure tokens per network | every card decided, with a reason where changed | 0.3–0.5 M | 4 |
| G1 | coordinator | fix the network count, the validation scope and, if needed, the paths per network, from measured costs; a pre-run amendment to `plan.json` | projected total within your budget | about 0.1 M | 4 |
| B2b | cloud | measures, runner, logging, freeze tool and their self-tests; run times; D52; then generate the networks and Stage 2 paths and export the packets | self-tests pass; network hashes recorded; no measure computed on any study network; every command timed on generated networks finishes within 10 minutes (your opening brief; D51 by addition), and any that would take longer is split into resumable parts | 1.0–1.5 M | 5 |
| L | your computer, through Remote Control; *from network 3, by you in a terminal (your decision, 1 December): one command with `--max-minutes 720` in place of about 80 nine-minute parts (§7; D52's addition of 1 December)* | score every card, resumable, overnight | every card answered or marked failed; hashes match; *checked, committed and pushed by the next local session* | under 0.2 M | 5–6 |
| RP | coordinator role, then you | **stop:** the re-plan to the deadline of 19 December: milestones, your cuts (a)–(d) in order with what each saves, (e) as a question, checkpoints, and the rule that takes the cuts from the first readings on your Pro limit (`tasks/RP.md`) | your decision recorded in D51's RP note, §2 (v) and §11 (done: approved as recommended, 1 December 15:29 UTC) | not estimated; G1's 0.1 M is the comparable stop | 1 December |
| V1…Vk | cloud, one per block of networks | validate. *Held: a re-plan stop like G1 comes first (your message, 1 December 14:39 UTC); the coordinator starts it after the first readings after 22:18 IST. The re-plan is `tasks/RP.md` (a stop; nothing in it applies until you decide)*. *RP approved: V1 and V2 (G2 inside V2) after L's check and the rule, before Thursday's reset where the points allow; stop and ask if not done by 12 December* | every card in scope decided | about 2.5 M (sample) or 7 M (every card), for 80 networks | 6–8 *(RP: 2–3 December; latest 12 December)* |
| G2 | coordinator, or the last V thread | combine into `candidates.csv`, with the path-rule set beside it; hash it | every network complete | about 0.2 M | 8 *(RP: 4 December)* |
| B3 | cloud | freeze; tune; save and hash the choice; test; testbed check; results; D53 | manifest check passes; the test records the choice's hash; run once | 0.8–1.4 M | 9 *(RP: 5–7 December, its independent check 8 December; if both and D53 are not committed by the end of 16 December, B4 is dropped)* |
| B4 | cloud | Stage 2 run, its report, D54 | as for B3 | 0.4–0.8 M | 10 *(RP: 10–11 December, its check 12 December, if kept; write-up 13–14 December; ready to merge 15 December; buffer 16–19 December; nothing after 19 December)* |
| WN | cloud, outside the study | D50's Windows item: Smart App Control blocks the Node.js launcher (the likely fix is `python -m nodejs_wheel`); and a `.gitattributes` that keeps LF line endings, so Windows clones keep the frozen hashes valid | the fix documented and checked on your computer; hashes unchanged on a fresh Windows clone | about 0.2 M | after B4 *(RP: only in the buffer if budget is left, otherwise after 4 January)* |
| MG | you | merge `tuning-study` into main (`--no-ff`); sync the old Project's Project Knowledge | the merge keeps every tuning commit | about 0.1 M | 10 |

The coordinator's checks after each thread add about 30–60 k each. The independent checks before B3's and B4's results are reported (§5) add about 0.2–0.4 M and 0.1–0.2 M; they were missing from this table and were estimated at G1.

## 7. Laptop scoring

- **Where it runs:** on the machine that can reach Ollama: the Kali VM, at `192.168.115.1:11434`, or Windows directly. Claude Code's Remote Control must be running there when the coordinator starts the scoring thread.
- **What it does:** the thread runs the scoring script with the model `qwen3:4b-q4_K_M`. The script saves after each network, so it resumes where it stopped. It writes the raw answers, timings, the model tag and SHA-256 sums to `review/laptop/`, then commits and pushes.
- **Unreadable answers:** a card whose answer cannot be parsed is retried once, then marked failed and left for validation. It is never filled in by guesswork.
- **L from network 3 (your decision, 1 December 14:39 UTC):** you run the rest yourself tonight on Quasar, in a terminal, as one command: `tuning_score.py run data/tuning/review/packets data/tuning/review/laptop --max-minutes 720`, with `IDECOP_OLLAMA_URL` set to `http://192.168.115.1:11434`, the address L's first part used (`run.json`). The 720 minutes are a ceiling above the expected 5–6.5 hours of model time (894 cards left, at the 20–26 s per card seen in LT and L's first part); the scorer still saves after each network and resumes with the same command. Your reason: after 22:18 IST, each of about 80 Claude-run nine-minute parts would draw on your Pro limits. This departs from the 10-minute rule (D51's addition; D52 item 6) for L only; its effect is stated in D52's addition of 1 December. No Claude session watches the run. The next local session verifies the hashes (the laptop's `SHA256SUMS`, the manifest check), writes L's handoff and its rows, commits and pushes.

## 8. Budget and tracking

- **Assumptions,** confirmed in (v) on 30 November; plan type Pro (LT's usage card); under test in VT (below): 15 days from 30 November, 10 working days and 10–14 December as buffer, at 65% of each weekly limit. Plan limits are usually five-hourly and weekly, so the coordinator applies the 65% to the weekly limit and keeps each thread inside one five-hour window.
- **The final dates and the deadline (your message of 1 December, 15:15 UTC, 20:45 IST; fixed offline):** guide meeting **30 December 2026**, printing **31 December**, dry run **1 January 2027**, presentation **4 January 2027**. All testing and tuning is finished by **19 December 2026**; from 20 December you work only on the thesis and the slides. *Finished* means: B3's results and D53 committed; `docs/03-tuning-study-results.md` written in plain words; B4 and D54 if they fit; every check passed; and the branch ready for you to merge. This is the outer limit; it replaces the window in the assumptions above (working to 9 December, buffer 10–14 December). The weekly resets inside it are Thursdays at 04:30 IST: 3, 10 and 17 December. The milestones, cuts and checkpoints that fit the study inside it are set at the re-plan stop RP (`tasks/RP.md`), which comes before any V thread.
- **Estimated total for 80 networks:** about 16 M effective with every card validated, or about 11 M with the sample. With 60 networks, about 14 M or 10.5 M. These replace earlier figures; the pilot (B1, B2a, VT) replaces them in turn with measured ones.
- **Measured so far (your addendum, 1 December):** your free $100 credit went from about $95 at the start of the Windows setup to about $82 at the end of LT. C0, R, B1, S1, B2a, LT and their checks therefore cost **about $13 together**, one combined figure (`sessions.csv`); the batches cannot be separated.
- **The two-reading rule (from 1 December):** before and after every thread, you give the coordinator two readings: (1) the credit balance in dollars, and (2) the usage page's weekly and five-hour percentages. The coordinator records them in `sessions.csv` (`credit_before_usd`, `credit_after_usd`, `usage_before`, `usage_after`, `cost_usd`) and in this table. The thread itself takes no readings it cannot see; it leaves the "after" columns for the coordinator.
- **The hold (handover item 2) and the test (addendum item 2):** the handover held every heavy thread (VT, B2b, V) until the weekly reset on 2 December at 23:00 UTC, because LT ended at 92% of the weekly limit. Your addendum governs where they differ: VT runs now as the cost test. B2b and V stay held until the test's verdict.
- **The VT budget test:** VT is run as the test of what the threads draw on.
  - If the credit drops and the weekly percentage barely moves, the threads run on the credit. Then the hold is lifted until the weekly reset, and the budget becomes the credit, capped at **$50 for the whole study**, instead of 65% of the weekly limit.
  - If the weekly percentage rises too, the hold and the 65% rule stay.
  - The coordinator states the verdict in §8's VT row from your readings.
  - **Verdict (1 December, from your usage card at 03:11 UTC, 08:41 IST): the threads run on the credit.** *Verified:* the card names the balance "Projects credits for cloud sessions" ($56 of $100 left), and the five-hour limit read 0% forty minutes after B2b's last commit, while the weekly limit read 3% since the reset (its source is not known). So the hold is lifted and the budget is the credit, capped at $50 for the whole study. The study has spent about $39 of it ($95 → $56), so **about $11 is left under the cap**, and the credit itself expires on 1 December at 22:18 IST (16:48 UTC). What cloud threads draw on after that is *unconfirmed*. `plan.json`'s `g1.weekly_rate_rule` does not trigger, because B2b did not move the weekly limit; it passes to the first thread that does.
  - **The cap, lifted for today (your decision card, 1 December 14:44 UTC, 20:14 IST):** the $50 cap is lifted until the credit expires at 22:18 IST (16:48 UTC), so the remaining credit may be spent on the study until then. After that, the study runs on your weekly limit, which is free until Thursday 3 December at 04:30 IST under your message of 30 November. At the time of the decision, L had scored 2 of 80 networks and had been halted at your request (1 December 03:28 UTC, `c1bafbb`), so little study work could still run on the credit.
  - **Readings of 1 December, 14:38 UTC (20:08 IST; your usage card, read from the screenshot):** "Projects credits for cloud sessions" $52 of $100 left (expires 22:18 IST); weekly (all models) 36%, resets Thursday 04:30 IST; five-hour 13%, resets 23:50 IST. Since the reading of 03:11 UTC, the credit went $56 → $52, so **about $4**, for the readings update (`4b43462`), the coordinator's conversation and L's first part on your computer (03:19–03:28 UTC, `c1bafbb`); no batch thread ran in the cloud in between. The weekly limit rose 33 points (3% → 36%) while you also worked on another project, so its source is *unconfirmed*; it is not a heavy study thread's w, so `g1.weekly_rate_rule` does not trigger from it. The study has spent about $43 of the credit ($95 → $52). This reading is also the "before" of the thread "Verify B2b and record decisions".
  - **The first measured per-thread token figures** (the same card, "Threads using the most", as shares of the project's 89.8 M tokens, rounded by the card to 0.1 M): B2b 26.7 M (30%), G1 15.5 M (17%), R 9.5 M (11%), VT 8.7 M (10%), B2a 8.6 M (10%), B1 7.9 M (9%); 76.9 M together, and 12.9 M (13%) in threads the card does not list. Each is the whole thread, with the coordinator checks and updates it also ran (`sessions.csv` names them; G1's thread kept the coordinator role afterwards). *Unconfirmed:* the card does not say whether cache reads are counted. The plan's estimates are effective tokens, and M0 measured 2.6 M effective against 13.5 M metered (§6). The six threads' figures are about 10–15 times their 5.2–8.0 M planned; if the card counts cache reads, as metered figures do, that ratio overstates the overrun. The dollar readings stay the cost measure.
  - **Measured cost, VT's validation to the end of B2b:** credit $79 → $56, so **$23** for VT's validation, G1, the G1 check, B2b and the coordinator together (one combined reading; they cannot be split). That work was planned at about 1.4–2.2 M, so it cost **$10–16 per planned million**, against the $2.1–3.3 that G1's projection used. *Unconfirmed:* both readings include the coordinator's own conversation, and the plan's token estimates were never measured. At that rate the rest of the cloud work (V, G2, B3, B4 and their checks, 4.2–5.5 M planned) would cost about $42–88, against G1's $9–18 for the same work.
- **The free full reset (30 November, about 19:58 UTC; 1 December, 01:28 IST):** you used it after VT ended and before VT's "after" reading. The weekly and five-hour limits started fresh, and the next weekly reset is Thursday 3 December, 04:30 IST (2 December, 23:00 UTC). No reset is left in reserve. VT's weekly change can no longer be read, so the weekly side of the budget test moves to the first heavy thread after the reset (G1, `tasks/G1.md` §3); the credit side is read from your next credit reading. The credit itself expires on 1 December at 22:18 IST (16:48 UTC). Your message of 30 November (19:49 UTC), verbatim: "do not worry about the token in this week untile thrusday . use as much as you like".
- **At G1:** the rest of the study is projected in dollars from these readings (or in percent of the weekly limit, if the test shows the threads draw on it). The coordinator explains the options in plain words, with a recommendation: the pre-declared cut to 60 networks, dropping B4, more weeks, or a lighter model for mechanical threads if the plan allows one. You decide. Your estimate, scaling the plan's token estimates by the $13 measured: the remaining batches cost roughly **$12–24 with sample validation**, or **$21–38 with every card validated**. G1 checks this against VT's measured cost. If the credit expires, the schedule is set around that date (asked of you, 1 December). *Done: G1's projection is $12–25 for the rest with the sample, $22–39 with every card (`tasks/G1.md` §3); you approved the recommended package on 30 November at 20:21 UTC (G1 row below).*
- **Rules:**
  - one heavy thread per day unless your share allows more;
  - if a thread runs over, the next waits;
  - G1 may cut to 60 networks, switch to sample validation, or drop B4;
  - *RP (1 December): the cuts are now taken by RP §9's rule, in your order (a)–(d), and (e) only by asking you (D51's RP note);*
  - the buffer days are only for failures.

**Tracking** (the coordinator fills it in after each thread):

| Batch | Planned (M) | Measured (M) | Usage page | Status | Evidence |
|---|---|---|---|---|---|
| Between the readings, 1 December 03:11 → 14:38 UTC (readings update, coordinator, L's first part) | — | **$4 measured** (credit $56 → $52, your readings) | weekly 36%, five-hour 13% at 14:38 UTC (from 3% and 0%; the source of the weekly rise unconfirmed) | measured, 1 December | your usage card of 14:38 UTC; `sessions.csv` |
| VT (validation) + G1 + B2b, combined | 1.4–2.2 | **$23 measured** (credit $79 → $56, your readings); not separable | weekly 3%, five-hour 0% at 1 December 03:11 UTC (after the free full reset) | measured, 1 December | your usage card; `sessions.csv`; verdict under "The VT budget test" |
| C0 + R + B1 + S1 + B2a + LT, combined | 4.0–6.1 | about $13 measured (credit $95 → $82, your readings); per-batch figures not separable | weekly 92%, five-hour 25% at the end of LT | measured, 1 December | your addendum of 1 December; `sessions.csv` |
| M0 | — | 2.6+ | | done | this file, design drafts (commit `c9860c7`) |
| C0 | 0.2 | | | done | plan v0.3 (commit `9d095bb`) |
| R | 2–3 | **9.5 M** on your usage card (1 December 14:38 UTC; unit unconfirmed, §8); earlier not measured, since `/usage` cannot run in a cloud thread; its 16 page-reading subagents reported 0.69 M metered | | done, verified by the coordinator 30 November | commit `15169e6`, `handoffs/R.md`; the four files match their SHA-256 in `ledger.csv`; all four self-tests pass on Python 3.14.6. 12 routes, 22 incidents. Your decision, 30 November 17:46 UTC: R06 (jump host → switch → PLC, P5's route) is dropped from the catalogue; the testbed's P5 is unchanged |
| B1 | 0.7–1.2 | **7.9 M** on your usage card (1 December 14:38 UTC; unit unconfirmed, §8), with its check of R; earlier not measured (`/usage` cannot run in a cloud thread) | | done, verified by the coordinator 30 November | commit `51be3d1`, `handoffs/B1.md`; the 12 hashed files match their SHA-256 in `ledger.csv` at `51be3d1`, and S1's four at `3704806`; all four self-tests pass on Python 3.14.6. D51; `03-tuning-study.md`; `plan.json`. Plan type still pending |
| S1 | 0.1 | inside B1's thread | | done: you accepted all proposed items as recommended, 30 November 18:00 UTC | plan v1.0; D51's status note |
| B2a | 1.0–1.5 | **8.6 M** on your usage card (1 December 14:38 UTC; unit unconfirmed, §8), with its check of B1; earlier not measured (`/usage` cannot run in a cloud thread) | | done, verified by the coordinator 30 November | commit `4bc738f`, `handoffs/B2a.md`; the 19 hashed files match their SHA-256 in `ledger.csv` at `4bc738f`; the trial `SHA256SUMS` checks; all five self-tests pass on Python 3.14.10 on your computer (tuning 61 of 61, evaluation, explanations 40, Screen 2 41, structure check), and the regenerated self-test log is byte-identical. Five trial networks, 61 cards, 35 paths |
| LT | under 0.1 | in the combined row above | weekly 92%, five-hour 25% (Pro), at the end | done, verified 1 December | commit `ea3dc09`, `handoffs/LT.md`; the 15 hashed files match their SHA-256 in `ledger.csv`, which now carries `ea3dc09`; the laptop `SHA256SUMS` checks (10 of 10) and the trial packets' too; all five self-tests pass on Python 3.14.6 in the cloud (tuning 61 of 61, evaluation, explanations 40, Screen 2 41, structure check), and the regenerated self-test log is byte-identical. 61 cards, 60 scored, 1 failed (90005 HMI, 1.6%) |
| VT | 0.3–0.5 | **8.7 M** on your usage card (1 December 14:38 UTC; unit unconfirmed, §8), with its check of LT and the v1.1 update; 11 cards read, 20,117 characters | before: credit $79, weekly 94%, five-hour 35% (30 November 19:43 UTC); after: not yet given (pending; a reading taken now also covers G1, which started at 19:49 UTC, two minutes after VT's commit). You used the free full reset at about 19:58 UTC, after VT and before any "after" reading, so VT's weekly percentage can no longer be compared with the 94% before it: only the credit reading measures VT's cost (together with G1's) | done, verified by the coordinator 1 December | commit `c663f48`, `handoffs/VT.md`; the 9 hashed files match their SHA-256 in `ledger.csv`, which now carries the commit where each reached that content (`scope.csv`, `tuning_validate.py` and `tasks/VT.md` at `fb3d250`, so the draw came before any card was read; `M0-close.md` at `2c66917`; the rest at `c663f48`); the validation `SHA256SUMS` (3 of 3), the laptop's (10 of 10) and the trial packets' check; the scope draw re-runs byte for byte and `tuning_validate.py check` passes (27 decisions); all five self-tests pass on Python 3.14.6 in the cloud (tuning 61 of 61, evaluation, explanations 40, Screen 2 41, structure check), and the regenerated self-test log is byte-identical; Phase D's 19 frozen files match their manifest; main is unchanged at `c8a402a`. 1 failed and 1 rejected card decided (the rejection overturned), sample disagreement 0 of 9 on Filter 1. After (your usage card, 1 December 03:11 UTC): credit $56, weekly 3%, five-hour 0%, one combined reading with G1 and B2b ($23 together). Budget-test verdict: the threads run on the credit (see "The VT budget test") |
| G1 | 0.1 | **15.5 M** on your usage card (1 December 14:38 UTC; unit unconfirmed, §8), with its check of VT, the amendment and the coordinator work it kept doing; no subagents | no separate "before" (it started two minutes after VT's commit); the free full reset was used during it | done: you approved the package as recommended, 30 November 20:21 UTC (1 December, 01:51 IST); the amendment is committed and verified by the coordinator, 1 December | amendment commit `df6bba1`: its five hashed files (this plan, `00-decisions-log.md`, `03-tuning-study.md`, `plan.json`, `sessions.csv`) match their SHA-256 in `ledger.csv`, which now carries `df6bba1` for them; every earlier ledger row matches at its commit; all five self-tests pass on Python 3.14.6 in the cloud (tuning 61 of 61, evaluation, explanations 40, Screen 2 41, structure check), and the regenerated self-test log is byte-identical; Phase D's 19 frozen files match their manifest; main is unchanged at `c8a402a`; no commit on the branch has trailers. `tasks/G1.md`: the rest projected at $12–25 (80 networks, sample) on the $13 scale, $22–39 with every card; the validation scope (A kept, with a stop rule); 80 or 60 networks with the sign test's power; B4, more weeks, a lighter model; VT's technique-name question for B2b; a schedule that uses the credit and the fresh weekly limit before they lapse; a rule that sets the cut from the first thread measured on the weekly limit. Your decision: 80 networks (the 60-network subset only for cost, before the first V thread), validation A with the stop rule, B4 kept, no extra weeks or lighter model, technique names added in B2b, the fast schedule until Thursday; `plan.json`'s `g1` block, D51's G1 note, `03-tuning-study.md` §3's note |
| B2b | 1.0–1.5 (1.1–1.7 with the technique names, G1) | **26.7 M** on your usage card (1 December 14:38 UTC; unit unconfirmed, §8), with its check of G1 and its task | before: not given; after: in the combined row above (weekly 3%, five-hour 0% at 03:11 UTC) | done, verified by the coordinator 1 December (thread "Verify B2b and record decisions"). One stop: the technique names (your option A, 02:23 UTC). D52 item 4's three main calls read and accepted by you (1 December 14:39 UTC; D52's addition) | `tasks/B2b.md`, `handoffs/B2b.md`; D52; code frozen at `843a1f0` (manifest `f8c98f9`), networks, packets and Stage 2 at `5d7914c`. Verified: the 20 files the handoff lists match its SHA-256; all 93 rows of `ledger.csv` match at their commits, and the four B2b rows that said "pending" now carry `745c5ee`, where each reached that content; `tuning_freeze.py check` and `tuning_run.py check` pass (121 files; the code's 37 hashed at `f8c98f9` before any network existed, the networks first added at `5d7914c`); the networks' and packets' `SHA256SUMS` check (1 and 80 files); the scorer's dry run checks 80 packets and 918 cards against their hashes; the runner still refuses `tune` with `--batch B2b` and with `--batch B3`; all six self-tests pass on Python 3.14.6 in the cloud (tuning study 65 of 65, tuning 61 of 61, evaluation, explanations 40, Screen 2 41, structure check), and both regenerated self-test logs are byte-identical; Phase D's 19 frozen files match their manifest, and they, the manifest and Phase D's results are unchanged since `c8a402a`; main is unchanged at `c8a402a`; no commit on the branch has trailers; no `runs/` folder exists, so no measure has been computed on any study network; L's first part (`c1bafbb`) changed only `review/laptop/` |
| L | 0.2 | | | part 1 done: networks 1 and 2 scored on your computer, then halted at your request (`c1bafbb`, 1 December 03:28 UTC); the rest run by you tonight as one command (§7) | `review/laptop/1.csv`, `2.csv`, `run.json` |
| RP | — | in this thread's row of `sessions.csv` (cloud thread, on the credit before 22:18 IST) | readings before: yours of 14:38 UTC (the verification thread's) | done: approved as recommended, 1 December 15:29 UTC (20:59 IST); (a) taken; the rule applied before V1 from your readings around L's check | `tasks/RP.md` (`9fa8458`); D51's RP note and this plan (the RP amendment); the dates and the deadline at `617ca59` |
| V1…Vk | 2.5–7 | | | | |
| G2 | 0.2 | | | | |
| B3 | 0.8–1.4 | | | | |
| B4 | 0.4–0.8 | | | | |
| WN | 0.2 | | | after B4, outside the study | |
| MG | 0.1 | | | | |

## 9. Integrity rules

- No measure is computed on any study network before B3.
- The networks, Stage 2 paths, reviews and candidate sets are frozen and hashed before anything is scored.
- The tuning choice is saved and hashed before any test network is scored, and the test run records that hash.
- Every run records its commit, the manifest, the plan's hash and the hashes of its inputs.
- Nothing is re-run because of a result.
- A change after G1 goes in a decisions-log entry, with its effect stated whichever way it falls.

## 10. Risks and what happens then

- **Project threads misbehave (the feature is beta):** fall back to v0.1's process, with new chats and the script run by you. The plan and the repo are unchanged.
- **Remote Control is unreachable:** the scoring thread waits, and the buffer absorbs it.
- **The laptop model fails to parse more than a quarter of the trial cards:** G1 decides first, for example on a shorter answer format.
- **Token use cannot be measured in cloud threads:** `/usage` does not run there, so R, B1 and B2a were never measured. *Fix (v1.1):* the two-reading rule (§8): you give the credit balance and the usage page's weekly and five-hour percentages before and after every thread, and the difference is the cost unit G1 uses.
- **Validation costs more than measured:** sample validation, or 60 networks, at G1.
- **A source cannot be read:** R lists it for you with its link, free sources only. A route with no readable free primary source is dropped.

## 11. Change log

- **v1.1, 1 December 2026, RP decided (thread "Re-plan to finish by 19 December"; your decision card of 15:29 UTC):** you approved the re-plan as recommended. D51 gains an RP note by addition, recording which values of `plan.json`'s frozen `g1` block give way (`weeks`, `weekly_rate_rule`, and `lighter_model` if (b) is taken); `plan.json` is unchanged. The header, §2 (v), §6 (an RP row; the dates in the V, G2, B3, B4 and WN rows), §8's rules and tracking table are updated. `sessions.csv` gains this thread's row; `ledger.csv` gains the RP rows in the next commit, with this commit's hash. Next: (a), the coordinator's handoff and a fresh coordinator conversation; L tonight; your reading after 22:18 IST; L's check on Wednesday morning with your readings before and after; then the rule, V's task and V1.
- **v1.1, 1 December 2026, the re-plan stop RP (thread "Re-plan to finish by 19 December"):** `data/tuning/tasks/RP.md` holds the milestones to 19 December, your cuts (a)–(d) in order with what each saves, (e) as a question with VT's figures, the checkpoints of 12, 16 and 19 December, and a rule that takes the cuts from your first readings on the Pro limit. It is a stop: nothing in it applies, and no V thread starts, until you decide. §6's V row points to it. Its `ledger.csv` row is added in the RP amendment, as G1's was.
- **v1.1, 1 December 2026, the final dates and the deadline (thread "Re-plan to finish by 19 December"; your message of 15:15 UTC):** §8 records the dates fixed offline (guide meeting 30 December, printing 31 December, dry run 1 January, presentation 4 January), the deadline (all testing and tuning finished by 19 December) and what "finished" means; §2 (v) points to it. `00-project-timeline.md` records the same, and `00-action-items.md` A14 gains a note. The re-plan stop RP follows in its own commit.
- **v1.1, 1 December 2026, B2b verified; readings; D52 item 4; L's run (thread "Verify B2b and record decisions"; your message of 14:39 UTC):** §8's B2b row records the coordinator's verification (every check passes) and `ledger.csv`'s four B2b rows that said "pending" carry `745c5ee`. §8 records your usage card of 14:38 UTC ($52, weekly 36%, five-hour 13%; $4 since 03:11 UTC; the weekly rise's source unconfirmed) and the card's per-thread token figures, the first measured, in the tracking table and `sessions.csv`. D52 gains an addition: you read item 4's three main calls and accept them, and L runs from network 3 as one command with a 720-minute ceiling, a departure from the 10-minute rule for L only (§6's L row, §7; D51's addition gains a pointer). §6's V row records the re-plan stop before any V thread. The cap decision is §8's previous entry and is not repeated.
- **v1.1, 1 December 2026, the cap lifted for today (coordinator role, thread "Prepare G1 gate decision"; your decision card of 14:44 UTC):** §8 records that the $50 cap is lifted until the credit expires at 22:18 IST.
- **v1.1, 1 December 2026, readings and budget-test verdict (coordinator role, thread "Prepare G1 gate decision"):** your usage card of 03:11 UTC gives $56 of credit, weekly 3%, five-hour 0%. §8 records the verdict (the threads run on the credit), the $23 combined cost of VT's validation, G1 and B2b, the $11 left under the $50 cap, and the higher cost rate; §8's VT row and a new combined row are filled in; `sessions.csv` gains the combined row. `plan.json` is frozen (B2b) and is not changed, so its `g1.readings.vt_after` stays "pending" as the record of G1's time.
- **v1.1, 1 December 2026, batch B2b (thread "Freeze study code (batch B2b)"):** §2 (o) records your decision at B2b's stop (option A: on the 5 steps with no technique matching the declared tactic, the label follows the incident's technique). §8's B2b row is filled in as done by the thread, awaiting the coordinator's verification. D52 is committed; the code is frozen in `data/freeze/tuning-manifest.json` before the 80 networks, the packets and Stage 2's paths were generated and added to it.
- **v1.1, 1 December 2026, tracking update (coordinator, after verifying the G1 amendment):** §8's G1 row records the verification (hashes, self-tests, Phase D manifest, main unchanged); `ledger.csv`'s five G1 amendment rows carry `df6bba1`. §8's B2b row is marked under way. `data/tuning/tasks/B2b.md`, batch B2b's task, follows in its own commit.
- **v1.1, 1 December 2026, G1 decided (coordinator; your decision card of 30 November, 20:21 UTC):** you approved G1's package as recommended. `plan.json` gains its `g1` block, its `status` names G1, and `budget_assumptions.plan_type` now says Pro (no longer stale). D51 gains a G1 note by addition, and `03-tuning-study.md` §3 a note on technique names. The header, §2 (o), (j2), (r) and (v), §6's note on the independent checks, §8's "At G1" and G1 row are updated. Next: the coordinator writes B2b's task.
- **v1.1, 1 December 2026, G1 prepared (coordinator; stop):** `data/tuning/tasks/G1.md` holds the projection, the validation scope, the options and a recommendation; G1 is a stop, so nothing in it is applied and B2b does not start until you decide. §8 records your free full reset and your message lifting the token limits until Thursday; §8's VT row notes that only the credit reading can now measure VT; §8's G1 row is filled in. Named as stale, to be fixed in the G1 amendment: `plan.json`'s `budget_assumptions.plan_type` still says "pending", though §2 (v) records Pro.
- **v1.1, 1 December 2026, tracking update (coordinator, after verifying VT):** §8's VT row is filled in (verified: hashes, scope re-draw, decision check, self-tests, Phase D manifest). Your "after" readings for VT were not yet given, so they and the budget-test verdict are recorded as pending, not estimated. `ledger.csv`'s VT rows carry their commits.
- **v1.1, 1 December 2026 (coordinator, after verifying LT; your addendum of 1 December):** §8 records the combined $13 for C0, R, B1, S1, B2a and LT, and gains the two-reading rule, the VT budget test and the G1 dollar projection; §5 item 6 asks for the two readings; §2 (v) records the plan type (Pro) and the budget test; §8's LT row is filled in (verified) and VT's row added. `sessions.csv` gains the five reading columns; `ledger.csv`'s LT rows carry `ea3dc09`. `data/tuning/tasks/VT.md`, batch VT's task, is committed with this update. The design chat's handover is saved verbatim as `data/tuning/handoffs/M0-close.md`, with the addendum appended; where they differ, the addendum governs (VT runs now as the cost test). From the handover: §5 gains the coordinator's standing duties; §6's B2b acceptance gains the 10-minute rule (also D51 by addition); §6 and §8 gain WN, the Windows task after B4; §8 gains the hold and G1's options; §10 gains the measurement gap and its fix.
- **v1.0, 30 November 2026, tracking update (coordinator, after verifying B1):** §8's B1 row is filled in (verified: hashes and self-tests), S1 stays done, B2a is under way. Plan type still pending. `data/tuning/tasks/B2a.md`, batch B2a's task, is committed with this update; `ledger.csv`'s B1 and S1 rows carry their commits.
- **v1.0, 30 November 2026 (stop S1):** you accepted every item D51 marked "proposed" as recommended: (a)–(i), (k), (r), the exposed-device rule's ½ probabilities, the eight new routes' step templates, keeping switches, and leaving off-path cards out of the validation sample. §2's statuses and §8 are updated. Next is B2a.
- **v0.4, 30 November 2026 (batch B1):** D51 is written, with `docs/03-tuning-study.md` and `data/tuning/plan.json`; the header, §1, (o), §3's route note, B2a's acceptance check (the testbed self-test without R06) and §8's B1 row are updated. The plan reaches v1.0 at stop S1, not at B1 as §6's B1 row said, because the items marked "proposed" are decided there.
- **v0.3, 30 November 2026, tracking update (coordinator, after verifying R):** §8's C0 row names its commit; §8's R row is filled in, with your decision to drop R06. Plan type still pending. `data/tuning/tasks/B1.md`, batch B1's task, is committed with this update.
- **v0.3, 30 November 2026 (C0):** your answers to §2.
  - (j) and (w) confirmed; (j1), (j2), (o) and (p) decided as A, with your additions: (j2) reports the sample's disagreement rate with the results, and G1 weighs VT's overturn rate as well as its cost; (o)'s new connection rule is stated in D51 as an extension of (a).
  - (v): the reading is confirmed. The plan type is pending, to be supplied by you; it was not guessed.
  - The header's "nothing runs until D51 is committed" was loose wording from v0.2. It now says what (i) says: D51 comes before any study code. Batch R writes documents only and runs before B1, which needs the catalogue for D51.
  - §6 gains stop S1, after B1 and before B2a: D51 explained plainly to you, and your decision on the items marked "proposed". §8 gains its row.
  - `data/tuning/tasks/R.md`, batch R's task, is committed with this version.
- **v0.1, 30 November 2026:** first version, written in the design chat.
- **v0.2, 30 November 2026, corrected after its first commit (`c9860c7`):** "master" becomes "main", the repository's default branch, throughout; `tuning-study` was made from `main` at `c8a402a`. §8's M0 row now names that commit.
- **v0.2, 30 November 2026, revised before its first commit:** the tuning entries are renumbered (design D51, build D52, run D53, Stage 2 D54), because D50 records the switch to Python 3.14. The drafts titled D50 are superseded by D51.
- **v0.2, 30 November 2026:**
  - The work moves to a Claude Code project: a coordinator plus threads, with threads pushing to `tuning-study` subject to (w).
  - The catalogue holds at least 20 documented incidents, about 13 routes.
  - Paths are capped at 7–8 per network (q, your decision).
  - Costs are updated.
  - The design drafts are committed under `data/tuning/design-drafts/`.
  - `00-project-index.md` has no rows for this file or the drafts until B1 adds them.
