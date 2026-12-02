# W handoff: results document and ready-to-merge check
Started from commit: 25dc3f6 (the B4 check's ledger rows)     Date: 2 December 2026 (from 19:58 UTC; 01:28 IST on 3 December)     Thread: Write tuning study results document

*[Note, 2 December 2026, 20:40 UTC (thread "Challenge and re-verify all tuning results"): by your decision of 20:21 UTC, everything stays on `tuning-study` until it is finalized, and the merge into main is the very last step, done by you when you decide. This handoff's checks stand as of `dba4c46`, and its merge commands are for that day, after the final check (plan §6, FC; §6.1). Nothing has been committed to main. The rest of this file is unchanged.]*

*[Note, 2 December 2026, 23:30 UTC (thread "Run final check before merge"): two passages below are out of date. "Not part of the merge": WN's line-ending part is done (`.gitattributes`, `d95cc22`), and the Colab side check is in, outside the study, by your yes (`tools/colab/` merged from `claude/project-thread-upjybj` at `a7f3b58`; `data/tuning/side-checks/colab/` at `ba52cba`). Check 10's "no merge commits" held at `dba4c46`; since `a7f3b58` the branch has one, the Colab merge. The final check at the commit to merge, and the merge commands to use, are in `handoffs/FC.md`.]*

**Verdict: the branch is ready for you to merge.** Every check below passes on `tuning-study` at `dba4c46` (the results document), and the ledger rows of this thread's commits are checked at their commits in the ledger commit. RP milestones 11 (results) and 12 (ready to merge) are done, 11–13 days ahead of their targets (13–15 December). Only you merge into main.

Done:
- The user's go-ahead: "i agree with your recommendation continue" (19:57 UTC), on the coordinator's two recommendations: start the results document now, and include the after-the-fact observations, clearly labelled.
- `scripts/tuning_posthoc.py` and `data/tuning/analysis/posthoc-counts.json` (`285dc4d`): post-hoc descriptive counts from the saved run files only, no stage run, nothing imported from `src/` or the runner. Byte-identical on Python 3.13 and 3.14.6. Its headline counts equal the B4 check thread's separate count (project files `tuning/B3-B4-thesis-analysis.md`, `tuning/B4-check/`); a further re-count of the rest with separate inline code by this thread gave the same numbers (a sanity check, not an independent check).
- `docs/03-tuning-study-results.md` (`dba4c46`), RP milestone 11, in plain words: the networks, paths, candidates, protections, B3 and B4 results with their expectations, the post-hoc observations (§8, labelled), their meaning (§9: why centrality scores higher and what the optimiser offers beyond it), limitations, and what the thesis may and may not claim (§11, with suggested wording and an examiner's questions). Every number names its file and commit; every short SHA-256 in its §13 was checked against the file.
- D54 gains a dated addition recording the post-hoc counts; no verdict or number of D53 or D54 changes. `00-project-index.md` (a row for the results; `03-tuning-study.md`'s stale "draft until stop S1" status corrected; 49 files), `00-project-phases.md` and `00-project-timeline.md` updated; plan §6, §8 and §11.
- The ready-to-merge check (below), this handoff, `sessions.csv`'s row; `ledger.csv`'s rows in the next commit.

## Ready-to-merge check (RP milestone 12)

| # | Check | Result |
|---|---|---|
| 1 | Every `ledger.csv` row matches its SHA-256 at its commit (`git show`, own script) | pass: 159 of 159 before this thread's rows; this thread's rows are checked after the ledger commit and the result is in its message |
| 2 | `tuning_freeze.py check` | pass: 125 frozen files (code, networks, packets and Stage 2, G2, B3 opening, B4 opening), and Phase D's manifest |
| 3 | `tuning_run.py check` | pass |
| 4 | `tuning_candidates.py check` | pass: rebuilt byte for byte; 918 rows; L 680, path-rule set 680; L 5–12 per network |
| 5 | `tuning_validate.py check` (scope, decisions) | pass: 385 decisions |
| 6 | `SHA256SUMS`: `review/validation/`, `review/laptop/`, `review/packets/`, `networks/` | pass: 5, 160, 80, 1 |
| 7 | Self-tests on Python 3.14.6 (`uv run scripts/setup.py`, review restored) | pass: `tuning_study_selftest.py` 65 of 65; `tuning_selftest.py` 61 of 61; `evaluation_selftest.py` all; `explain_selftest.py` 40; `screen2_selftest.py` 41; `structure_check.py` exit 0 (F's gain part monotone and submodular, its cost part modular, as D25 states); both self-test logs unchanged (`git status` clean) |
| 8 | Phase D untouched | pass: its 19 frozen files match `data/freeze/manifest.json`; that manifest, `data/results/phase-d.json` and `scripts/evaluate.py` are identical to main |
| 9 | Run files written once | pass: `runs/index.csv` has one row per stage (tune-L, test-L, testbed, stage2); no path-rule or `--cut60` run; every session `dirty` false (both checks) |
| 10 | Branch state | pass: `origin/main` at `c8a402a`, an ancestor of `tuning-study`; 77 commits on the branch at `dba4c46` (this thread's two included), no merge commits, no attribution-trailer lines in any message (72 by Claude, 5 by you: B2a's verification, LT, L part 1, L checked, L's ledger) |
| 11 | Trial merge | pass: in a throwaway worktree from `origin/main`, `git merge --no-ff tuning-study` merges with no conflict, and the merged tree is identical to `tuning-study`'s (parents `c8a402a` and `dba4c46`). Nothing was pushed; the worktree was removed |
| 12 | `sessions.csv` | a row for every batch and check thread from R to the B4 check, and this thread's. *Not listed* (named here, not invented): the thread that wrote the executive report (2 December; a Claude Doc, no repository file), the Colab side check (outside the study) and the coordinator's own conversations. Tokens are "not measured" from V1 on, by your rule of 2 December |
| 13 | Size | `data/tuning/` is 25 MB in the working tree (largest file `networks.jsonl`, 1.0 MB); already on GitHub, so the merge adds no upload |

**Not part of the merge:** the remote branch `claude/project-thread-upjybj` holds only the Colab side check's `tools/colab/` files; it waits for your yes/no and is not merged by the commands below. WN (Windows line endings and the Node launcher) is outside the study and still open: there is no `.gitattributes`, so a Windows clone that converts line endings would fail the hash checks locally. Your own clone passed `tuning_freeze.py check` on Windows during L (`handoffs/L.md`), so its settings are fine as they are.

## How to merge (you; about 0.1 weekend-unit)

In a terminal, in your clone (`C:\Users\naiti\Projects\idecopDIR\idecop-ics`):

```
git fetch origin
git checkout main
git pull --ff-only origin main
git merge --no-ff origin/tuning-study -m "Merge branch 'tuning-study': the testing-and-tuning study (D51-D54)"
git push origin main
```

Then, as a check: `uv run python scripts/tuning_freeze.py check` should print "125 frozen files match … Phase D's manifest matches too", and `git log --oneline -1` should show the merge commit. Keep `tuning-study` (do not delete it): the commit order is part of the evidence. If you prefer GitHub's web page, a pull request from `tuning-study` into `main` merged with **"Create a merge commit"** is the same as `--no-ff`; never "Squash and merge" or "Rebase and merge" (plan §4, rule 2). Optional: tag the merge `tuning-results` (plan §4, rule 4).

## After the merge: Project Knowledge to sync (MG)

Of the 9 files in the old claude.ai Project's Project Knowledge (`00-project-index.md`), these changed on the branch and need re-uploading from main:

| File | What changed |
|---|---|
| `docs/00-decisions-log.md` | D50's correction, D51–D54 and their additions (332 lines added) |
| `docs/00-project-index.md` | rows for the tuning plan, catalogue, specification and results; 49 files |
| `docs/00-project-phases.md` | the D51 update and the results update |

Unchanged, no action: `00-workflow-and-rules.md`, `01-original-brief.md`, `research-synthesis-implementation.md`, `formal-problem-definition.md`, `threat-attack-model.md`, `testbed-architecture.md`.

Files (also in ledger.csv):
- scripts/tuning_posthoc.py — 6f297ee059b2a9a775de83c922224f6fb83bf20c32a2d087b729a2356e652c27
- data/tuning/analysis/posthoc-counts.json — 42576188cbee43962d949919d1ccc4b4df29e3b9b90309a468762d65078a1282
- docs/03-tuning-study-results.md, docs/00-decisions-log.md, docs/00-project-index.md, docs/00-project-phases.md, docs/00-project-timeline.md, docs/03-tuning-execution-plan.md, data/tuning/sessions.csv, this handoff — hashes in ledger.csv
- Unchanged and still valid: every frozen file (125), every run file, `plan.json`, `candidates.csv`.

Checks run: the table above, plus every short hash and commit cited in the results document checked against the files and `git cat-file`.

Not done / deferred:
- No stage was run; nothing under `runs/` or in the manifest changed.
- The coordinator's check of this thread (plan §5 item 4), then your read of the results document and your merge.
- The extra runs on Stage 2 (risk-blind, variant, comparators): not recommended (results §12).

Tokens: not measured (cloud thread; no readings, by your rule of 2 December). No subagents. Plan was RP §4's 6–10 card-M for the write-up and the ready-to-merge check.

Decisions needed from the user: none to finish. To close the study: read `docs/03-tuning-study-results.md` (§0, §8, §9, §11), then merge as above.

Next batch can start: nothing in the study remains but MG (your merge). WN runs only in the buffer if wanted, otherwise after 4 January.
