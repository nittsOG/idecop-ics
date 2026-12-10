# Task V: Claude's validation of the 80 study networks (V1, V2), and G2

*Written in the thread "Apply re-plan rule and write V task", Wednesday 2 December 2026, after the coordinator's check of L (`b6dcaae`) and RP §9's rule (`d30a7c4`). Where this file and the plan (`docs/03-tuning-execution-plan.md`) disagree, the plan governs; where it and D51 item 7, D52 or `docs/03-tuning-study.md` §5 disagree, those govern. Stop and ask. Times are IST unless marked UTC.*

## 0. What V is, in plain words

Your laptop's model gave every machine of every network four answers on D26's rubric. Filter 1 turns those answers into pass or fail, and a machine that passes is a candidate decoy site (the set L). V is Claude re-checking the answers that matter, as you decided at C0 (j2, A) and kept at G1:
- every card the laptop could not answer: L marked none failed (0 of 918), but a card whose answers break D26's sequential or path rule also counts as failed here (`tuning_validate.py`);
- every card the laptop failed while the machine is on an attack path;
- a fixed-seed 20% sample of the cards the laptop passed.

A machine on no path fails by D26 item 4 whatever anyone answers, so it is decided by that rule and not re-read. Claude's answer is final for every card it decides, with a written reason where it differs. G2 then writes the final L and the path-rule set for each network into `candidates.csv` and freezes it. **No measure is computed** (plan §9): no F, no greedy, no evaluation, and no `tuning_run.py tune` or `test`.

RP's rule took cut (a) only (D51's addition of 2 December), so V runs on **Opus 5.5** over **all 80 networks**. (b) and (c) can no longer be taken once V1 starts.

## 1. Before V1 (the coordinator)

1. **RP §3's row.** From your readings around the thread "Apply re-plan rule and write V task" (the first cloud thread on the Pro limit with a known task), the coordinator confirms that cloud threads move your weekly and five-hour percentages. If instead a dollar balance falls, it stops and asks you for a cap before V1 (RP §3, second row). If that thread alone moved the weekly reading by more than about 6 points (4 M, RP §4's top for that step, at L's upper rate of 1.5 points per million), it stops and asks you before V1, while (b) and (c) can still be taken.
2. **Readings.** Your two readings before each V thread (plan §8): the weekly and five-hour percentages, with the time, and a dollar balance if one exists. The coordinator passes them in the thread's opening note; the thread records them and leaves the "after" for the coordinator.

## 2. Setup (both threads)

- **Branch:** `tuning-study`, at this file's commit or later. Never touch `main`. No rebase, squash, amend or force-push. Commits carry no attribution trailers.
- **Model and effort:** Opus 5.5, medium effort (project memory: repeated runs). Record the model that actually served the thread in the handoff (the `get_session` tool's `last_served_model`), because j2's disagreement rate is reported with the model named.
- **Python:** `uv venv --python 3.14.6 .venv && uv pip install --python .venv/bin/python -r requirements.lock`. No testbed database is needed: V changes no code and runs no self-test.
- **Start checks:** `python scripts/tuning_freeze.py check` (121 files, and Phase D's manifest); `sha256sum -c SHA256SUMS` in `data/tuning/review/laptop/` (160) and `data/tuning/review/packets/` (80); `python scripts/tuning_score.py run data/tuning/review/packets data/tuning/review/laptop --dry-run` (80 packets, 918 cards, every context matches its hash).
- **Reading cards cheaply:** print each card's packet `context` compactly, a few networks at a time, with the laptop's levels and reasoning from `<k>.csv`; keep full outputs in files. The rubric is read once: D26 (`docs/00-decisions-log.md`, the entry starting at the line `**D26 — Filter 1 is defined before any scoring`), the laptop's system prompt (`src/plausibility/prompt.py`) and Filter 1 (`passes` and `check_answers` in `src/plausibility/__init__.py`).
- **Integrity:** the laptop's files and the packets are never changed. The scope is drawn once and never redrawn. Nothing is re-run or re-decided because of a result.

## 3. V1: the scope draw, then networks 1–40

1. **The scope draw, over all 80 networks at once, before any card is read:**
   `python scripts/tuning_validate.py scope data/tuning/review/packets data/tuning/review/laptop data/tuning/review/validation/scope.csv`
   It classifies every card (failed, rejected on a path, rejected on no path, passed) and draws the sample with `random.Random(51020)` over the passed cards of all 80 networks in network then machine order (`03-tuning-study.md` §5; the frozen `tuning_validate.py`). V2 uses the same file. Commit and push `scope.csv` on its own (`V1: the scope draw over all 80 networks, before any card is read`), so the commit order proves the draw came first. Report its printed counts. G1 expected about 145 cards for Claude at 80 networks (about 15 rejected on a path and 130 sampled; few or no failed cards now), about half in each thread.
2. **Decide networks 1–40's cards** with `in_scope` = `y`, in network then machine order. For each: read the packet context and the laptop's answer; give Claude's own four levels under D26's rules, per path where the machine is on several, recording the weakest path as VT did; compare with the laptop's levels. Claude's levels are final; where they differ, write the reason (D26's reason triggers also apply).
3. **Path-rule cards** (`in_scope` = `path-rule`, rejected on no path): one row each, `decided_by` "path rule (D26 item 4)", the laptop's answers kept as final, Claude's columns empty, the reason as in VT's rows.
4. **The file:** `data/tuning/review/validation/decisions.csv`, with exactly the columns of `data/tuning/trial/validation/decisions.csv` (VT's), `thread` = the thread's title, `date` = the day decided. V1 writes networks 1–40; V2 appends 41–80.
5. **Commit and push after every 10 networks** (`V1 part n: decisions for networks a–b`). A thread that stops, or hits the five-hour limit, resumes from the last network committed; it never re-decides a committed card.
6. **The stop rule (G1; D51's G1 note):** count the sample cards whose Filter 1 outcome Claude changes. As soon as that count is above a quarter of the thread's sample cards in scope (so the rate is above a quarter whatever follows), or at the end if the rate is above a quarter, stop and report. Do not widen the scope.
7. **Check:** the frozen check expects every in-scope card decided, so run it on a copy of `scope.csv` cut to networks 1–40 (a scratch file, not committed): `python scripts/tuning_validate.py check <scope 1–40> data/tuning/review/validation/decisions.csv` must pass. Also the laptop's `SHA256SUMS` still checks, and `git status` shows only V's files.
8. **Summary:** `data/tuning/review/validation/summary-V1.json`, with VT's fields (`data/tuning/trial/validation/summary.json`): cards read by category, outcome and level changes, the overturn rate, **the sample disagreement rate on Filter 1** and the any-level rate, final passes and cards read per network, characters of context read, the model, `readings_before`, and `readings_after` = "for the coordinator". Then `data/tuning/review/validation/SHA256SUMS` over `scope.csv`, `decisions.csv` and `summary-V1.json`.
9. **Close (plan §5):** `data/tuning/handoffs/V1.md` (the template), this thread's `sessions.csv` row (tokens not measured in a cloud thread; the readings), §8's V row marked "V1 done by the thread, awaiting verification", and a §11 line. Commit and push; `ledger.csv`'s rows follow in the next commit with that commit's hash. Then stop: the coordinator verifies V1 before V2 starts.

## 4. V2: the check of V1, networks 41–80, then G2

1. **The check of V1** (plan §5 item 4, inside V2 as RP §4 plans, unless the coordinator's opening note says it has done it): every file in V1's handoff matches its SHA-256 and every `ledger.csv` row matches at its commit; re-running the scope draw to a scratch file gives a file identical to the committed `scope.csv`, and `scope.csv` was committed before the first decision; the check on networks 1–40 passes; the start checks of §2 pass; no `runs/` folder exists; main is unchanged at `c8a402a`; no commit has trailers. Record it in §8's V row.
2. **Decide networks 41–80** as in §3 steps 2–6, appending to `decisions.csv`, committing after every 10 networks (`V2 part n: …`).
3. **The full check:** `python scripts/tuning_validate.py check data/tuning/review/validation/scope.csv data/tuning/review/validation/decisions.csv` passes over all 80 networks.
4. **Summaries:** `summary-V2.json` (this thread), and `summary.json` for the whole of V: both threads' figures and the totals, with **the sample disagreement rate on Filter 1 over all 80 networks**, the figure j2 reports with the results, with the model named. Rewrite `SHA256SUMS` over the validation folder's files.
5. **G2: `data/tuning/review/candidates.csv`.** One row per machine of each network, the Attacker excluded, in network then machine order, with exactly the columns `network,asset_id,name,L,path_rule` (D52; `CANDIDATE_FIELDS` in `src/tuning/runio.py`):
   - `L` = 1 when Filter 1 (`passes`) holds on the final answers: `decisions.csv`'s `final_` columns for decided cards, the laptop's answers for passed cards not drawn;
   - `path_rule` = 1 when the machine is on at least one of the network's written paths (`path_rule_set` in `src/tuning/runio.py`, from `networks/networks.jsonl`), cross-checked against the packet's `n_paths` > 0.

   Build it with a short script, `scripts/tuning_candidates.py`, committed with the file, which rebuilds it byte for byte. **Checks:** 918 rows, one per card; every machine with `L` = 1 has `path_rule` = 1; `read_candidates()` loads it. Report the size of L per network (smallest, largest, and how many networks have fewer than 4, the largest budget) as a description of the inputs, not a measure.
6. **Freeze:** `python scripts/tuning_freeze.py add G2 data/tuning/review/candidates.csv`, then `tuning_freeze.py check` and `tuning_run.py check` pass. Do not run `tune`.
7. **Close:** `data/tuning/handoffs/V2.md` with a G2 section; `sessions.csv` row; §6's and §8's V and G2 rows; §11. Commit and push; `ledger.csv`'s rows in the next commit. Then stop: the coordinator verifies, and B3's task follows.

## 5. Files produced

- `data/tuning/review/validation/`: `scope.csv`, `decisions.csv`, `summary-V1.json`, `summary-V2.json`, `summary.json`, `SHA256SUMS`.
- `data/tuning/review/candidates.csv` (in the study's manifest, stage G2) and `scripts/tuning_candidates.py`.
- `data/tuning/handoffs/V1.md`, `V2.md`; rows in `sessions.csv` and `ledger.csv`; the plan's §6, §8 and §11.

## 6. Acceptance checks (plan §6: "every card in scope decided")

- `scope.csv` committed before the first decision, and it re-draws identically.
- `tuning_validate.py check` passes: on networks 1–40 at V1's end, and on all 80 at V2's end.
- Every final answer passes the sequential and path rules; a reason wherever Claude's levels differ from the laptop's.
- The laptop's and the packets' `SHA256SUMS` still check; `tuning_freeze.py check` passes before and after G2.
- `candidates.csv` has 918 rows, L is inside the path-rule set on every network, and the script rebuilds it byte for byte.
- No `data/tuning/runs/` folder; main unchanged; no trailers.

## 7. Estimates and budget

| Thread | Card-M (RP §4) | Weekly points at L's upper rate (under 1.5 per M) |
|---|---|---|
| V1 | 7–13 | under about 20 |
| V2 with G2 and the check of V1 | 9–15 | under about 23 |

The plan's own estimate for all of V is about 2.5 M effective tokens (§6), a different unit. The weekly reading was 54% at 14:00 UTC on 2 December, and this week's unused points lapse at the reset, Thursday 3 December, 04:30 IST. The five-hour limit moved 3 points over L's 1.33 M (1.5–3 per million, from whole points), so one V thread may use a large part of a five-hour window: if it hits the limit, it waits for the reset and resumes from its last commit. That costs time, not budget.

**Schedule (RP §6):** V1 on Wednesday 2 December, after your readings; V2 and G2 on Wednesday night, or on Thursday 3 December after the reset; G2 verified by Friday 4 December. **Checkpoint:** if V, with G2 verified, is not done by the end of 12 December, the coordinator stops and asks you (RP §10).

## 8. Stop and ask

- No "before" readings yet: do the start checks (and, in V1, the scope draw and its commit), then wait.
- A packet's context fails its hash, or a laptop file fails `SHA256SUMS`.
- The scope re-draw differs from the committed `scope.csv`.
- The rubric cannot decide a card without a new rule.
- The sample disagreement on Filter 1 in a thread is above a quarter (§3 step 6).
- `candidates.csv`'s checks fail (a machine in L off every path; `n_paths` and the paths disagree).
- Anything that would need a measure, a change to the frozen code, or the 60-network subset (it can no longer be taken: G1 allowed it only before the first V thread, and RP's rule did not take it).
