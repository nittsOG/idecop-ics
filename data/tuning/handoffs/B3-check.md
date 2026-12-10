# B3 independent check handoff
Started from commit: f9eb57c (B3's ledger rows)     Date: 2 December 2026 (17:09–17:16 UTC; paused for the user's token limit; resumed 18:54 UTC)     Thread: Independently check B3 results

**Verdict: the check passes.** Every item of `tasks/B3.md` §7 holds. This thread did not produce B3. It changed no committed file except this note, `sessions.csv` and `ledger.csv`; nothing under `runs/` was written, and no B3 stage was re-run.

## Checks (tasks/B3.md §7)
1. **Handoff and ledger.** All 142 `ledger.csv` rows match their SHA-256 at their commits (own script, `git show`); B3's 13 files are unchanged at `f9eb57c`. — pass
2. **Freeze.** `tuning_freeze.py check` (123 files, and Phase D's manifest) and `tuning_run.py check` pass. Independently, every one of the 123 manifest entries was hashed at each of `f1084b0`, `63bc55d`, `068fbca`, `fe78f4b`, `c1d2fa2`, `f9eb57c`: no mismatch. Against the manifest at `f37894e` the only change is the added `scripts/tuning_candidates.py` (history entry "B3 opening" appended; earlier history unchanged). Phase D's `data/freeze/manifest.json` is byte-identical to `main`, and its 19 files match. — pass
3. **Sessions.** The three sessions (tune at `f1084b0`, test at `63bc55d`, testbed at `068fbca`) are on `tuning-study`, `dirty` false, manifest `f16bc89f…1564`, `plan.json` `853e04f5…b58a`, inputs `networks.jsonl` `690cb6c1…4846`, `candidates.csv` `48a18978…41d3`, `stage2.jsonl` `e9b3c7fa…6c56`, each equal to the frozen file. — pass
4. **Order.** `data/tuning/runs/` first appears in any fetched ref at `63bc55d`, holding `tune-L/` alone (networks 1–40). The test session ran at `63bc55d`, so it could not have run before that commit existed; `choice_sha256` `4330dd61…cd48` (equal to `choice.json`) is in `test-L/run.json`, every test network's file and the testbed's. GitHub's activity log: `63bc55d` pushed 17:00:57 UTC; the test started 17:01:09. The other remote branch (`claude/project-thread-upjybj`) holds only `tools/colab/` files. — pass
5. **The choice recomputed** with code written for this check (not importing the runner or `src/tuning`), from the 40 tuning files (hashes equal `choice.json`'s `tune_files_sha256`; network lines and L candidates equal the frozen files; the 750-weighting grid rebuilt from `03-tuning-study.md` §6). Each weighting's score and exposure were rebuilt from the per-budget cells. Chosen (1, 2, 1, 1, 0.5), mean score 0.55288, exposure 0.38670, alone at the top of 416 eligible; risk-blind (1, 1, 1, 0, 0.1), tied with (1, 1, 1, 0, 0) and taken by least Σ|w − default|; cap binds; the fixed form gives the same choice (its means equal the per-fold means for all 750). Equal to `choice.json` and `tune-L/results.json`. — pass
6. **The verdicts recomputed** from the 40 test files the same way (scores rebuilt from cells; |D| > 10⁻⁹; exact two-sided p with `Fraction` and `math.comb`; D51 item 12's outcome rule; the order-statistic median interval). Primary: no difference detected, 20/9/11, p = 0.149613, 22 of 31 needed, mean D 0.000911, median 0.000517, interval [0, 0.0238] (ranks 14, 27; coverage 0.9615), 0 small losses, exposure 0.3991 vs 0.3943. Secondary: improves, with more exposure, 32/4/4, p = 1.94 × 10⁻⁶. Fixed form and both variant comparisons also equal. Per-measure-per-budget counts, H1–H3, greedy against the F-optimum (391/480, gap 0.601) and early stops (0, 0, 4, 26) equal `results.json`. — pass
7. **Reproduction.** In a temporary folder with the frozen code: tuning networks 1 and 40, test networks 41 and 80 (first and last of each range, chosen before looking) and the testbed check give results identical to the saved files (all fields but `seconds`). Exposure equals Σ detectability / 4 on every single-placement cell checked. Nothing written into `runs/`. — pass
8. **Run once.** `runs/index.csv` has one row per stage; each `run.json` has one session, none resumed; no stage folder for `--set path_rule`. — pass
9. **D53.** Every number in D53 items 1–5 and the testbed figures equals the recomputation. L equals the path-rule set on all 80 networks (680 of 918), re-checked from `candidates.csv`; D52's addition of 2 December records the skip. Claims stay within D51 items 16–18, with one wording note below. — pass
10. **Branch.** `main` at `c8a402a`, an ancestor of `tuning-study`; 65 commits since, no merges, no attribution trailers (`09a353e`'s "Checks:" line is not one). — pass

## Observation (not a defect)
- D53 item 7 says the risk-blind weights "improve the score only by placing more exposed decoys". The data show an improvement together with more exposure (D51 item 12's label "improves, with more exposure"); "only by" reads as a cause. The results document should use the label.

## What this check cannot prove
- That nothing was computed outside the runner before `63bc55d`. It cannot matter: the choice is a fixed function of the frozen code and the tuning files (recomputed, and two of them reproduced exactly).
- Only 2 + 2 networks were reproduced (§7's scope); the rest rest on the freeze, clean sessions and determinism.

## Stale, for the coordinator
- Plan §6 and §8 B3 rows ("awaiting the independent check") and D53's status line ("Awaiting the independent check") are now out of date; this check passes.

Files: this note; `sessions.csv` row; ledger rows in the next commit. The check's scripts are kept outside the repo, in the project's files (`tuning/B3-check/`).
Tokens: not measured (cloud thread; no readings, by the user's rule). No subagents.
Next batch can start: yes, B3's results may be reported. B4 waits for the user's approval of the executive report.
