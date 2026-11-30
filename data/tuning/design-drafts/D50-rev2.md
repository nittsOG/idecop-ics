# DRAFT — D50 revision 2: the execution plan under your token budget

*[B1, 30 November 2026: superseded by D51 in `docs/00-decisions-log.md` and by `docs/03-tuning-study.md`. Kept as the drafts' record.]*

*Committed on branch `tuning-study` as a design draft (30 November 2026). It is superseded by D50 when batch B1 commits it. Where it disagrees with §2 of `docs/03-tuning-execution-plan.md`, the plan governs.*


*Reading copy for your decision. Not a repository file. It changes the v1 draft (`D50-draft.md`) only where it says so. After your answer, both become the final D50, `docs/03-tuning-study.md` and `data/tuning/plan.json`, which is the stored initial plan.*

---

## 1. What uses tokens, measured on this chat

*This chat* (29–30 November), measured by the usage tool before this reply:

| Metered | Tokens | Weight | Effective |
|---|---|---|---|
| Cache reads (the conversation re-read on every request) | 13,030,477 | ×0.1 | 1,303,048 |
| Cache writes (new text entering the conversation) | 351,055 | ×2 | 702,110 |
| Output (my replies and thinking) | 123,442 | ×5 | 617,210 |
| Plain input | 88 | ×1 | 88 |
| **Total, 44 requests** | **13,505,062** | | **2,622,456** |

*Where the effective tokens went:*
- 38%: my standing instructions, re-read on every request;
- 44.5%: files and commands (reading the repository's documents and code 28%, commands 9.6%, writing 6.5%);
- 13.5%: the conversation itself;
- 4%: Project Knowledge and memory.

The split between groups is an estimate, because usage is metered per request, not per tool.

*What this means for planning:*
- **The tests themselves cost almost nothing in tokens.** Tuning and testing are Python code running in my workspace. 750 weightings × 100 networks takes minutes and returns one short summary, so the count of tests is limited by run time, not by tokens.
- **Tokens go to three things:**
  - the chat sessions that build, run and report: their size, and how many requests they make;
  - how much text is read into a chat, which is then re-read on every later request;
  - any AI step done once per network: plant profiles, plausibility reviews, path selection.
- **A long chat gets dearer with every request.** This chat now re-reads about 300,000 tokens per request. A fresh chat starts at roughly a third to a half of that. So each batch below runs in its own new chat, starting from the repository.

## 2. The budget, as I read your message

- *Window:* 15 days of tokens, of which 5 are buffer, so 10 planned working days (30 November–9 December), with 10–14 December as buffer.
- *Share:* 65% of your allowance, the rest being for your other work. Per day, that is 0.65 × your daily limit.
- *What I cannot see:* your limit in tokens. **Calibration:** look at your usage page now and tell me what share of your daily (or weekly) limit it shows used. This chat is about 2.6 M effective tokens (13.5 M metered), so that share converts the plan below into percentages of your limit. If you know the limit in tokens, give me that instead.
- *If my reading is wrong* (for example 15 working days plus 5 buffer), the plan still fits: it needs 4–5 working days.

## 3. Per-network inputs: plant profiles, plausibility and an agent

**What the study needs: no input per network from you or an agent.**
- The study's candidate set comes from Filter 1's path rule: every asset on an attack path (v1 item 4). Detectability comes from the frozen rubric's factors by zone and type. Neither reads a plant profile or a review.
- So the number of weightings does not multiply any review work. Even the number of networks does not, under this rule.

*Why the path rule is a faithful stand-in, from the testbed's own review (verified today from `data/review/plausibility_review.csv`):*
- The AI's first pass (Qwen3-14B) was changed by you on 6 of its 38 criterion answers, on 4 of the 10 cards.
- Yet no card's pass or fail would differ if the AI's answers had been final: 0 of 10. Every asset on a path passed, under both the AI's answers and yours, and PLC-02 failed by the path rule.
- So on the testbed, AI-only, human-confirmed and path-rule candidate sets are the same nine assets.

*What an agent standing in for you would cost* (estimated from measured prompt sizes: one plausibility prompt is about 1,800 tokens, the answer about 280, and a plant profile about 1,300):
- *First pass, validation and profiles, all by Claude:* about 130–160 k effective per network, so **about 25–30 M for 200 networks**.
- *First pass on your laptop (Ollama) and validation by Claude:* about 15 M.
- *Everything else in this plan:* about 5 M (item 7). The agent would therefore cost 3–6 times the rest of the plan together, and would likely reproduce the path rule's candidates.

*The integrity problem, besides cost:* an agent checking an AI's answers is not a human check.
- D26 built Filter 1 as AI first, human confirms, and reports the AI's acceptance rate as a limitation, not as evidence.
- A candidate set validated by an agent could not be presented as human-reviewed.
- Using an agent in the product at real-plant scale is a fair future question, but it is a change to the product's design, not part of tuning, and it would need its own entry and its own test.

**Recommendation:** the path rule for all 200 networks (v1 as drafted); no agent; no plant profiles.

*Optional, about 1 hour of your laptop and no Claude tokens to run:* score 10 generated networks with the existing scoring code on your laptop's model, with plant profiles filled from the testbed's own profile texts by asset type (a template, no writing). It counts how often an AI review would fail an asset that is on a path. If rarely, the path rule is confirmed. If often, you decide before the main run. One caveat: your laptop has the 4B model, not the 14B used for A32, so failures may reflect the smaller model.

## 4. Attack-path selection

- **Not inside the test cases.** Paths are the threat model, an input describing the attacker, not a setting to tune.
  - Choosing them to improve results would be fitting the threat model to the outcome, which D27 refused for PLC-02.
  - Mixing path choice into the test would also blur two questions together: do the weights matter, and do the paths matter.
- **Main study:** the five shapes of P1–P5 (v1 item 4), unchanged.
- **Stage 2, path robustness (recommended, declared now in D50, run after the main test):**
  - *Same networks and weights:* the same 100 test networks, with the same chosen and default weights.
  - *New paths by a second rule, in code:* each network gets as many paths as it had, each drawn uniformly from the loop-free routes (at most one hop longer than shortest) from an entry asset (the firewall, a jump host or a workstation) to a controller or historian, with no repeated steps.
  - *Why this rule:* it breaks the main study's built-in pattern, where paths share entry assets (T3).
  - *How it is judged:* by the same sign-test rule, labelled as a robustness stage.
  - *Cost:* no extra tokens to run, and about 0.4–0.8 M for its chat.
- **Stage 3, paths written by an AI (optional):**
  - *Scope:* 20 of the test networks. An AI writes five paths per network from the five scenario classes and their ATT&CK tactics.
  - *Checks:* code checks every move against the network's connections and every target. Bad paths are reported, not fixed, and everything is frozen before the stage runs.
  - *Who writes them:*
    - another chatbot, which costs no Claude tokens and about 1 hour of your copy and paste, in batches of five networks with a fixed prompt and a fixed answer format; or
    - a minimal Claude chat, about 0.4–0.6 M.

  A separate agent is not needed.

## 5. The weights: every combination, counted

Placements depend only on the ratios β/α, γ/α, δ/(α·K) and ε/(α·K). Multiplying every weight by the same number changes no placement, and K only divides δ and ε. So:
- **K is not an independent knob.** K = 2 places exactly what K = 4 places with δ and ε doubled. Testing K repeats (δ, ε) points under another name.
- **α > 0 is not either.** α = 2 places exactly what α = 1 places with β, γ, δ and ε halved.
- **α = 0 is a real choice:** it switches the coverage term off. It is the one α value worth testing.
- **ε is a real knob:** the per-decoy charge.

| Grid | α | β, γ, δ | ε | K | Combinations | Distinct placements possible |
|---|---|---|---|---|---|---|
| v1 draft | 1 | {0, 0.5, 1, 2, 3} each | 0.1 | 4 | 125 | 125 |
| **Proposed** | **{0, 1}** | **{0, 0.5, 1, 2, 3} each** | **{0, 0.1, 0.5}** | **4** | **750** | **716** |
| α also varied | {0.5, 1, 2} | same | 3 values | 4 | 1,125 | 1,071 |
| K also varied | 1 | same | 3 values | {2, 4, 8} | 1,125 | 975 |
| Everything varied | {0.5, 1, 2} | same | 3 values | {2, 4, 8} | 3,375 | 2,439: 936 are exact repeats, and the rest only widen the β–ε ranges |

*The work the proposed grid makes, all in code:*
- *Tuning:* 750 weightings × 4 budgets × 100 networks = 300,000 placements, plus leave-one-path-out (about 5–6 folds each), so about 2 million greedy runs. That is about 6–7 minutes on throwaway graphs of this size (0.64 s per network per 125 weightings, measured), run as two commands of 50 networks each to stay inside the 10-minute limit. Splitting changes no number.
- *Test:* 100 networks × (default, chosen, risk-blind, the variant twice) × 4 budgets, the comparators, enumeration for random's expectation and greedy's rank, and the exhaustive F check. Estimated at about 3 minutes.
- *Stage 2:* the same again on new paths, about 3 minutes. *Testbed check:* seconds.

## 6. What is logged

- **The initial plan:** `data/tuning/plan.json`. It holds every grid, seed, count, generator setting and verdict constant, the batch plan and the budget assumptions. It is frozen with the code, and its hash is in every run record.
- **Every run:** `data/tuning/runs/<run-id>/`, where a run is tune, test, testbed or paths:
  - `run.json`: stage, start and end time (UTC), commit, manifest hash, plan hash, Python and package versions, command, seeds, the hashes of its inputs (the test stage records the tuning choice's hash) and wall time;
  - `networks.jsonl`: each network in full: assets, zones, connections, conduits, paths, candidates, risk and Crit values;
  - `results.json`, plus a CSV of each weighting's score and exposure on each tuning network (750 × 100 rows);
  - `log.txt`: the console output.
- **The index:** `data/tuning/runs/index.csv`, one row per run.
- **The token log:** `data/tuning/sessions.csv`. Each chat gets one row: date, batch, requests, metered and effective tokens (measured at the chat's end with the usage tool), the planned figure and notes. This chat is its first row.

## 7. The execution plan: four batches, one new chat each

| Batch | When | What it does | Hands over | Your step | Estimated effective tokens |
|---|---|---|---|---|---|
| 0 | done (this chat) | design, measurements, this plan | — | decide | 2.6 M measured, plus this reply |
| 1 | day 2 | final D50, `03-tuning-study.md`, `plan.json`, `sessions.csv`, index, phases, timeline | about 7 files | apply, commit, push | 0.7–1.2 M |
| 2 | days 3–4 | build: generator, study code, logging, self-tests; run times measured; D51 | about 8 files | apply, commit, push | 1.5–2.8 M (can split into 2a and 2b) |
| 3 | day 5 | freeze; tune, test and testbed check, once; results and D52 | about 10 files | apply, commit, push | 0.8–1.4 M |
| 4 | day 6 | Stage 2, path robustness; D53 | about 5 files | apply, commit, push | 0.4–0.8 M |
| syncs | after each push | Project Knowledge sync and the usage log | — | — | about 0.1 M each, 0.4 M in all |
| **Total** | | | | | **3.8–6.6 M, about 5 M expected** |

*Optional extras:*
- the plausibility check: about 0.2 M to prepare, and 1 hour of your laptop;
- Stage 3, AI-written paths: 0, or 0.4–0.6 M;
- the agent pipeline: 15–30 M. Not recommended.

*How the budget is kept:*
- *At most one batch per day,* unless your daily share clearly holds two. Batch 2 is the largest. If your daily share is under about 2.5 M effective, it splits into 2a (generator and self-tests) and 2b (study code and logging).
- *Days 7–10 are slack* for a defect or a spill-over. The 5 buffer days stay untouched unless something fails.
- *Each batch ends by measuring its own usage.* The figure goes into `sessions.csv` against its estimate. If a batch overruns, the next one waits a day.
- *Integrity is unchanged:* nothing is run on generated networks before Batch 3, and Batch 3 runs once.
- *Your availability:* each batch needs one short step from you (apply, commit, push), and the next starts after your push. If that only happens at weekends, two batches can share a day when your daily share allows it.

## 8. Token-saving rules for every batch chat

1. Start each batch in a new chat with a short starter message naming exactly what to read.
2. Session-start reads as the project instructions require. *Optional, your call:* read only the open rows of `00-action-items.md` in batch chats, rather than the whole file.
3. Read only the parts a batch needs: search first, then read targeted sections.
4. Scripts print short summaries. Full results go to files and are never pasted into the chat.
5. Use fewer, larger commands, and never re-run something to look at it again.
6. Write each document once, from the run's summary file.

## 9. Changes to the v1 decision sheet

- **(b), changed:** α ∈ {0, 1}, β, γ, δ ∈ {0, 0.5, 1, 2, 3}, ε ∈ {0, 0.1, 0.5}, K = 4: 750 weightings (716 distinct).
- **(j), new:** no input per network. The path rule stands, with no agent and no plant profiles. The plausibility check is optional.
- **(k), new:** paths are never tuned. The main study uses the five shapes; Stage 2 (route rule) is declared now and run after the test; Stage 3 (AI-written, 20 networks) is optional.
- **(l), new:** logging as in item 6.
- **(m), new:** four batches in new chats, about 5 M effective tokens, with the buffer untouched.
- **(n), new, optional:** targeted session-start reads in batch chats.
- **Unchanged:** (a) and (c)–(i), as drafted in v1.

*Status: drafted by Claude on 30 November 2026 for the user's decision. Token figures for this chat are measured. Everything else is estimated from those measurements and from the measured prompt sizes, likely within about ±50%.*
