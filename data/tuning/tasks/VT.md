# Task VT: Claude's validation of the five trial networks, and the budget test

*Written by the coordinator role, 1 December 2026, with plan v1.1 (`docs/03-tuning-execution-plan.md`), after batch LT was verified (commit `ea3dc09`). Where this file and the plan disagree, the plan governs; where it and D51 or `docs/03-tuning-study.md` disagree, those govern. Stop and ask.*

## 0. Setup

- **Branch:** `tuning-study`, at the commit that added this file or later. Never touch `main`.
- **Where:** a cloud thread. The testbed database is built from `data/schema.sql` and `data/seed.sql`, then `scripts/review_io.py restore data/review/plausibility_review.csv`; Python 3.14 with `requirements.lock`.
- **Integrity (plan §9):** no study network (seeds 50001–50080) is generated; no measure (F, greedy, any evaluation measure) is computed on any network. The trial networks (seeds 90001–90005) are validated only. Nothing is re-run because of a result; the laptop's files from LT are not changed.
- **Estimated tokens:** 0.3–0.5 M (plan §6).
- **The budget test (plan §8, your addendum of 1 December):** the Claude validation (§1 step 3) does not start until the coordinator passes on your "before" readings: credit balance in dollars, and the usage page's weekly and five-hour percentages. The thread records them in the handoff. Your "after" readings and the test's verdict are filled in by the coordinator, not by the thread.

## 1. The work

1. **Scope** (D51 item 7, j2 A; `03-tuning-study.md` §5). Over the 61 trial cards, in network then machine (asset id) order, apply Filter 1 (`passes` in `src/plausibility/__init__.py`, with each card's `n_paths` from its packet) to the laptop's answers in `data/tuning/trial/laptop/<k>.csv`:
   - **failed:** the laptop could not answer (`parse_status` not `ok`, or answers that break the sequential or path rule). Claude validates every one.
   - **rejected, on a path:** Filter 1 fails and `n_paths` > 0. Claude validates every one.
   - **rejected, on no path:** Filter 1 fails and `n_paths` = 0. D51's detail (item 7, accepted at S1) says such a machine fails Interaction by D26 item 4 whatever the model answers, needs no written reason, and that no answer could change it. These cards are decided by the path rule (final = fail, reason "on no path: D26 item 4"), with the laptop's answers kept; Claude does not re-score them. The count is reported.
   - **sample:** of the cards the laptop passes (all on a path), a 20% sample: `random.Random(51020).sample(passed, k)` with `passed` in network then asset order and `k = round(0.2 * len(passed))`. Drawn once, before any card is read.
   The draw is written to `data/tuning/trial/validation/scope.csv` and committed before any card is read (so the commit order proves the draw came first); it is not redrawn.
2. **Before readings:** wait for the coordinator's message with your readings; record them.
3. **Validation:** for each card in scope, Claude reads its packet context and the scoring rubric (the laptop's system prompt, `src/plausibility/prompt.py`, and D26), and gives its own four levels, per path where the card is on several, under D26's rules. Then it compares with the laptop's levels. Where Claude differs, Claude's levels are final, with a written reason (D26's reason triggers also apply). Claude's answer is final for every card it decides.
4. **Measures to report** (handoff and `summary.json`):
   - overturn rate: cards whose Filter 1 outcome changed, over the cards Claude read, split by failed / rejected / sample;
   - **the sample disagreement rate** (j2): sample cards where Claude's Filter 1 outcome differs from the laptop's, over the sample size; and, beside it, the rate of any level differing;
   - tokens per network: `/usage` cannot run in a cloud thread, so record what can be counted (cards read, characters of context read, the thread's context size at close) and leave the dollar and percentage cost to the coordinator's before/after readings.

## 2. Files produced

`data/tuning/trial/validation/`: `scope.csv` (every card: network, asset id, name, `n_paths`, laptop outcome, scope category, drawn y/n); `decisions.csv` (one row per card in scope: the laptop's four levels, Claude's four levels, the final four, Filter 1 outcome before and after, changed y/n, reason, thread, date); `summary.json`; `SHA256SUMS`. The handoff `data/tuning/handoffs/VT.md`, rows in `ledger.csv` and `sessions.csv`.

## 3. Acceptance checks (plan §6)

- Every card in scope decided, with a reason wherever Claude's levels differ from the laptop's; the failed card (90005 HMI) decided.
- `scope.csv` reproduces from the rule in §1 step 1 (re-run the draw and compare).
- Every final answer passes `check_answers` (sequential and path rules).
- `SHA256SUMS` written and checks; LT's files unchanged (`sha256sum -c` in `trial/laptop/`).
- `git status` shows only this batch's files.

## 4. Close

Handoff (plan §5 template), with the "before" readings and blank "after" lines for the coordinator. Commit `VT: validation of the five trial networks (plan §6, batch VT)`, no attribution trailers; push to `tuning-study`; never amend, rebase or force-push. Then stop: G1 is the coordinator's.

## 5. Stop and ask

- No "before" readings yet: do the scope draw, then wait.
- A card whose packet context fails its hash.
- The rubric cannot decide a card without a new rule.
- The overturn rate on the sample is above a quarter: report it for G1, do not widen the scope yourself.
