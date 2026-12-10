# FC handoff: the final check before your merge
Started from commit: 3ca1b84 (the Colab side check's ledger rows)     Date: 2 December 2026 (from 23:06 UTC; 04:36 IST on 3 December)     Thread: Run final check before merge

**Verdict: every check passes at `3ca1b84`.** This is plan §6's FC row: W's ready-to-merge list run again at the final commit, because every commit after W's check (`dba4c46`) changed documents and records. Three items were added: a clone made the way Git for Windows makes it, the Colab side check's labelling, and GitHub's push log. Three passages in the records were out of date. They are fixed in this thread's commit, which changes records only. The ledger commit after it changes `ledger.csv` only, and that ledger commit is the one you merge. Nothing was merged and nothing was pushed to main, which stays at `c8a402a`. The merge waits for your word (plan §2 (u), §6.1).

## What FC checked

| # | Check | Result at `3ca1b84` |
|---|---|---|
| 1 | Every `ledger.csv` row against the file's bytes at its commit (`git show`, own script) | pass: 221 of 221 rows match, and every row's commit is on the branch. Each of the 148 paths' latest row equals the working tree. Since W's check (`dba4c46`), every changed file has a ledger row (`ledger.csv` itself excepted) |
| 2 | `tuning_freeze.py check` | pass: 125 frozen files (code (B2b), networks, packets and Stage 2 (B2b), G2, B3 opening, B4 opening), and Phase D's manifest. No frozen file has changed since B4's opening (`ecd90db`), and nothing under `runs/`, nor `analysis/B4-analysis.json`, since `ffee0df` (`git diff` empty) |
| 3 | `tuning_run.py check` | pass |
| 4 | `tuning_candidates.py check` | pass: rebuilt byte for byte; 918 rows in 80 networks; L 680, path-rule set 680; L 5–12 per network |
| 5 | `tuning_validate.py check data/tuning/review/validation/scope.csv data/tuning/review/validation/decisions.csv` | pass: 385 decisions |
| 6 | `SHA256SUMS` of `review/validation/`, `review/laptop/`, `review/packets/`, `networks/` | pass: 5, 160, 80, 1, none failing |
| 7 | The six self-tests, Python 3.14.6, a fresh environment from `requirements.lock`, the database built by `scripts/setup.py`'s `build()`, the review restored (10 cards) | pass: `tuning_study_selftest.py` 65 of 65; `tuning_selftest.py` 61 of 61; `evaluation_selftest.py` all; `explain_selftest.py` 40; `screen2_selftest.py` 41; `structure_check.py` exit 0, the same output as W's (the gain part monotone, submodular and non-negative, as D25 states). `git status` clean afterwards, so both self-test logs are unchanged |
| 8 | Phase D untouched | pass: its 19 frozen files match `data/freeze/manifest.json` (hashed again by own code as well), and that manifest, `data/results/phase-d.json` and `scripts/evaluate.py` are identical to main |
| 9 | Run files written once | pass: `runs/index.csv` has one row per stage (tune-L, test-L, testbed, stage2), each with `dirty` False |
| 10 | A clone made as on Windows | pass: a fresh clone of `3ca1b84` with `core.autocrlf=true` (Git for Windows' default): 0 of 615 files differ from their committed bytes, and `tuning_freeze.py check` passes inside it. Control: the same settings at `174eb81`, before `.gitattributes`, give 600 of 606 files differing, which is D50's addition's figure |
| 11 | The Colab side check is outside the study | pass: both READMEs open with "OUTSIDE THE STUDY" and "NOT STUDY INPUT". No file under `scripts/` or `src/` mentions Colab or `side-checks`, and neither folder is in the study's manifest. The merge `a7f3b58` brings in `tools/colab/` only (3 files; the side branch's 6 commits start from `beff095` on `tuning-study` and touch nothing else), and `0bcf7c6` is reachable. The zip's SHA-256 is `cb12a193…f8bf9`, as D53's addition says, and its own `SHA256SUMS` passes (160 of 160). `compare.py`, run again on the zip and `review/laptop/`, gives `comparison.json` byte for byte (912 of 918 the same on Filter 1, 838 on all four answers; all 6 differences turn on Interaction, as results §9.4 says) |
| 12 | Branch state | pass: `origin/main` at `c8a402a` (locally and on GitHub), an ancestor of `tuning-study`. 92 commits on the branch: 86 on its own line and the side branch's 6. One merge commit, `a7f3b58`, the Colab merge by your yes. W's "no merge commits" held at `dba4c46`. No attribution-trailer line in any commit message. Authors: 87 by Claude, 5 by you. No model identifier in any tracked file |
| 13 | GitHub's push log for `tuning-study` (activity API, duplicates from paging removed) | pass: the branch's creation and 74 pushes, every one a fast-forward (each push's old tip is an ancestor of its new one), no force-push; the last push ends at `3ca1b84`. Main's last push was 29 November, to `c8a402a` |
| 14 | Trial merge | pass: in a throwaway worktree from `origin/main`, `git merge --no-ff tuning-study` has no conflict. Parents `c8a402a` and `3ca1b84`; the merged tree is the branch's tree (`3f264913…`); 521 files differ from main. Nothing was pushed, and the worktree was removed |
| 15 | Records agree with each other and with the files | pass after three fixes (below): plan v1.2, the decisions log's D50–D54 and their additions, the results document, the handoffs, `ledger.csv` and `sessions.csv` were read against each other. Their numbers agree with the files: D50's 600; D53's 912 of 918, 838, 22.8 s and 5.7 s a card and the zip's hash; D53's 0.437; D53's and D54's "independently checked" statuses |

## Fixed in this thread's commit (records and wording only)

1. **Plan §6.1 item 3** still had a sentence saying the Colab side check "waits on its own branch for your yes or no; it is not part of this merge either way". That contradicts the sentence just before it: the check was merged in by your yes (`a7f3b58`). The sentence is removed.
2. **Results document:** §12's WN line pointed to `W.md` for WN's effect on the merge, and `W.md` says there is no `.gitattributes`. It now says the line-ending part is done (D50's addition) and the Node launcher fix waits until after 4 January, outside the merge. "What to do with this document" now points to this file for the merge commands, and §13 gains a row for it.
3. **`handoffs/W.md`** gains a dated note. Its "Not part of the merge" paragraph and check 10's "no merge commits" are out of date (WN's line endings `d95cc22`; the Colab side check `a7f3b58` and `ba52cba`), and the commands to use are here.

Also in the plan: the header, §6's FC and MG rows, §6.1 items 1, 4 and 5, §8's FC row and a §11 entry. §6.1 item 1 (the coordinator's check of X) is not recorded as a separate step in the repository. FC covers it, because X's ledger rows are among the 221 that match and the checks X lists were run again here. `sessions.csv` gains this thread's row.

## Not done, by design

No study stage was run. No frozen file, run file or result changed. Nothing was merged or pushed to main. No work on a second study. WN's Node launcher fix waits until after 4 January.

Still named, not invented (as in W): `sessions.csv` has no rows for the thread that wrote the executive report or for the coordinator's own conversations.

## How to merge (you, when you decide; about 0.1 weekend-unit)

In a terminal, in your clone:

```
cd C:\Users\naiti\Projects\idecopDIR\idecop-ics
git status
```

It should say "nothing to commit, working tree clean". If it does not, stop and ask before going on.

```
git fetch origin
git log --oneline -2 origin/tuning-study
```

The top line must start "Ledger: FC's rows" and the second "FC: the final check". If anything else is on top, something was pushed after FC; ask for FC to be run again before merging.

```
git checkout main
git pull --ff-only origin main
git merge --no-ff origin/tuning-study -m "Merge branch 'tuning-study': the testing-and-tuning study (D51-D54)"
uv run python scripts/tuning_freeze.py check
```

The check should print "125 frozen files match … Phase D's manifest matches too." If it prints anything else, do not push; ask first. If it passes:

```
git push origin main
git log --oneline -1
```

The last command should show the merge commit. Keep `tuning-study`; do not delete it, because its commit order is part of the evidence. You may delete `claude/project-thread-upjybj`, since all of it is inside `tuning-study` now, or keep it. Optional: tag the merge `tuning-results` (plan §4, rule 4).

If you would rather use GitHub's web page, open a pull request from `tuning-study` into `main` and merge it with **"Create a merge commit"**, which is the same as `--no-ff`. Never use "Squash and merge" or "Rebase and merge" (plan §4, rule 2).

## After the merge: Project Knowledge to sync (MG)

Re-upload these three files from main to the old claude.ai Project's Project Knowledge. They are the same three W named, and the commits since W changed no other Project Knowledge file:

| File | What changed |
|---|---|
| `docs/00-decisions-log.md` | D50's correction and addition, D51–D54 and their additions |
| `docs/00-project-index.md` | rows for the tuning plan, catalogue, specification and results; 49 files |
| `docs/00-project-phases.md` | the D51 update, the results update and the note that the merge is last |

No action for the other six: `00-workflow-and-rules.md`, `01-original-brief.md`, `research-synthesis-implementation.md`, `formal-problem-definition.md`, `threat-attack-model.md`, `testbed-architecture.md`.

## What to read first

1. This file's verdict and merge steps, about 5 minutes.
2. `docs/03-tuning-study-results.md`: §0 (the headline), §14 (what the challenge changed), then §8 (post hoc, labelled) and §11 (what the thesis may claim, with wording).
3. `data/tuning/handoffs/X-challenge.md`: the table of 17 challenges.

Items 2 and 3 are plan §6.1 item 2, about 0.2 weekend-unit together. Any change you ask for goes on `tuning-study` as a dated addition or a wording fix, and then FC is run again before the merge.

Files (also in `ledger.csv`, in the next commit): this file, `docs/03-tuning-execution-plan.md`, `docs/03-tuning-study-results.md`, `data/tuning/handoffs/W.md`, `data/tuning/sessions.csv`. Unchanged and still valid: every frozen file (125), every run file, `plan.json`, `candidates.csv`.

Checks run: the table above. This thread's own scripts and outputs were scratch files and are not committed. As a second opinion, the challenge thread's `data/tuning/challenge/integrity.py` was run again at `3ca1b84` (output to a scratch file), and it agrees: 221 ledger rows with no mismatch at their commits and none differing from the working tree; 125 manifest files matching; Phase D's manifest and the code it covers (`scripts/evaluate.py`, `src/optimizer`, `src/evaluation`, `src/graph_model`, `src/explain`, `src/plausibility`, `data/results`) identical to main; its saved push log (to `c3280fd`) one fast-forward chain. Row 13 extends that log to the branch's current tip.

Tokens: not measured (cloud thread; no readings, by your rule of 2 December). No subagents. Plan was "about the size of W's check".

Decisions needed from the user: none to finish FC. The merge is yours, when you decide.

Next: your read (plan §6.1 item 2), then your merge (MG), last.
