# B2b handoff
Started from commit: df6bba1 (the G1 amendment; this thread then verified it at b2d98a5 and wrote the task at 5e8a4a6)     Date: 30 November – 1 December 2026     Thread: Freeze study code (batch B2b)

Done:
- Coordinator verification of the G1 amendment (commit `b2d98a5`): its five hashed files match `ledger.csv`, now carrying `df6bba1`; every earlier ledger row matches at its commit; the five self-tests pass on Python 3.14.6; Phase D's 19 frozen files match; main unchanged at `c8a402a`; no trailers on the branch. Plan §8 updated.
- `data/tuning/tasks/B2b.md` written (`5e8a4a6`), with the technique-name rule, the 10-minute rule, B2a's `compute_criticality` note and `g1.weekly_rate_rule`.
- **Stop:** technique names. 15 of the 20 steps of the eight catalogue routes have a technique that matches the declared tactic; 5 do not (`tasks/B2b-techniques.md`, `900e5ef`). You chose **option A** on 1 December at 02:23 UTC: on those 5 steps the tactic label follows the technique the incident records.
- The study's code (`f7e04ac`, `843a1f0`): `src/tuning/measures.py`, `runio.py`, `stage2.py`, `freeze.py`; `scripts/tuning_run.py`, `tuning_freeze.py`, `tuning_stage2.py`, `tuning_study_selftest.py`; changes to `routes.py` (the technique table), `tuning_packets.py` (the study's packets go to `review/packets/`, plan §4) and `tuning_score.py` (`--max-minutes`).
- D52 in `docs/00-decisions-log.md` (with an addition after the generation); `03-tuning-study.md` §3 (the technique table) and §11 (a note).
- **Freeze, then generate:** the code, plan.json, the catalogue and the Phase D files the study reads were hashed in `data/freeze/tuning-manifest.json` (37 files, committed in `f8c98f9`, recording code commit `843a1f0`) before any study network existed. Then, with that frozen code: the 80 networks, their 80 packets and Stage 2's paths (`5d7914c`), added to the manifest (121 files in all).
- Plan §2 (o), §8's B2b row and §11 updated; rows in `ledger.csv` and `sessions.csv`.

Not done / deferred:
- No measure was computed on any study network (plan §9). The runner refuses every study stage now: in B2b by batch, and with `--batch B3` because `candidates.csv` is not frozen yet.
- `/usage` cannot run in a cloud thread (below). Your "before" readings were not passed on, so they are marked pending.
- `tuning_score.py run` was not run against Ollama (none in the cloud); its time limit was tested with a stand-in model and clock.

Files (also in ledger.csv):
- data/tuning/tasks/B2b.md — ccd1959f7fc2cb5b7d37fbc4a499464fb55f3b246bfa83e1dce06f2e7819b9e7
- data/tuning/tasks/B2b-techniques.md — d9feb925d8239aff6602e0a47ed53b9b8881d514d2c192cac68a7430252fc044
- src/tuning/routes.py — 234e2970f5d90bb9174ef91586beea356642bb19cc137f20823c81d475922bb4
- src/tuning/measures.py — 96c0a7723ddf86ff28de1d10dee844da1f51c3ad58f70e96eed1777a95f6df81
- src/tuning/stage2.py — 038d2a3a5b9da83c0ef0ac069e820651f2b32936310a6025c384fdfd09071d99
- src/tuning/freeze.py — e31e1a23fa4b5b6046a9fa03714bc4bfb590f2db1a1a82839d18e7b51bce1882
- src/tuning/runio.py — ed27055c0e2c4c41f453df4d4beee9dfca9bf420fbb1b3d057064a05ab463d11
- scripts/tuning_packets.py — 80fafdcebf3e6e828ae73a204f96a4f34e9917b723b296a8f6d50457f930a81b
- scripts/tuning_score.py — 364f153199dca856aded2cfaf84a775fe6f7fadd69eec96a3831edd4791833a7
- scripts/tuning_freeze.py — 1abd12733179fc9256bff11ea3854791ef33714260a058d3d539f5342203c0b6
- scripts/tuning_stage2.py — b74690f8ea91cfa0126f1c2f197c5b29d8c028c96126f2b61a9067042019c9b7
- scripts/tuning_study_selftest.py — 62dc0a0d63e91ae4704210a98822c43168a455d30b201d6a2c9bb8254310abf7
- scripts/tuning_run.py — f9e47e5a4611d102de721e3c32fbee7ee915b5bb83694a9da5d0b1615d1c1405
- data/tuning/selftest-B2b.log — 3f1beebeb74f6d351f3fa9e430d73eab2b90df72a8944f2aaef50c305d989fe4
- docs/03-tuning-study.md — f5fab626b63ebdd66ed123e2007e962c6ce02b90a1fd42a326f8c7684567154b
- data/freeze/tuning-manifest.json — 7164bd6afd8f7a026ca5ca6dc86bbe6bdc243f9eadc15e2f1845ca337f9b018f
- data/tuning/networks/networks.jsonl — 690cb6c178c73348aebf4b8aa212e70000c6e8b7a66b43824a7c257f2b014846
- data/tuning/networks/SHA256SUMS — 80dea6c20682f7b83dd3ea02b36876bee044a53fc9686c3451f0a05e7cd9d438
- data/tuning/paths/stage2.jsonl — e9b3c7faa07640a722966c4d3e41b3a47abfccf6e1b0a0e062bbae5282d96c56
- data/tuning/review/packets/SHA256SUMS — 97cb151b74c37bcfa192c705cea72cd7124b22c42080bebb2f93abcc49fd9b71 (covers the 80 packets `review/packets/<k>.json`; each is also in the manifest)
- docs/00-decisions-log.md, docs/03-tuning-execution-plan.md, data/tuning/sessions.csv — hashes in ledger.csv (this commit)
- data/tuning/handoffs/B2b.md — this file; its hash is in ledger.csv
- (also changed, not hashed: data/tuning/ledger.csv)

What was generated (seeds `random.Random(50000 + k)`, Stage 2 `random.Random(52000 + k)`): 80 networks of 7–15 machines (mean 11.48); 565 written paths (283 tuning, 282 test), no shortfall, every route drawn; 918 cards, longest prompt 8,876 characters; Stage 2: 282 paths on the 40 test networks, no shortfall. An exposed workstation, HMI and PLC each occur on exactly 40 networks, which is chance (self-test seeds 90101–90180 give 44, 28, 41).

Checks run:
- `python scripts/tuning_study_selftest.py` — pass, 65 of 65 (log `data/tuning/selftest-B2b.log`). It covers the technique table against the catalogue's text and ATT&CK v20.1 tactics; the measures against Phase D's own code on the testbed at B = 1–4 (greedy, centrality, coverage-only: placements, fixed hold-out form, simulation); per-fold ≤ fixed for centrality and random, variant ≥ greedy, random's exact enumeration, on 20 self-test networks; the variant's tie rule; the conduit check (a doctored testbed copy is refused); sign test 27/40 → 0.038 and 21/30 → 0.043; the median interval; the four outcomes; the choice's cap and tie-breaks; the freeze tool's refusals; the runner's refusals, stop and resume, and a tune → choose → test → verdict run on self-test networks; Stage 2's paths; the scorer's time limit.
- `tuning_selftest.py` (61 of 61, log byte-identical), `evaluation_selftest.py`, `explain_selftest.py` (40), `screen2_selftest.py` (41), `structure_check.py` — all pass.
- Phase D's 19 frozen files match `data/freeze/manifest.json`; `python scripts/tuning_freeze.py check` and `python scripts/tuning_run.py check` — pass (121 files).
- The networks' and packets' `SHA256SUMS` check (1 and 80 files); `python scripts/tuning_score.py run data/tuning/review/packets <tmp> --dry-run` — 80 packets, 918 cards, every context matches its hash.
- `tuning_run.py tune --batch B2b` and `--batch B3` — both refuse, as intended.
- Mutation-style checks inside the self-test: a doctored conduit, a tampered saved network, a changed frozen file and a second `choose` or `verdict` are each refused.
- sha256sum of each listed file matches this handoff and ledger.csv; each non-pending file equals its content at the commit named — pass. `git status` shows only this batch's files.

Timings (the 10-minute rule; cloud, self-test networks of the study's size, path-rule candidates): tune 80 networks in 417 s (at most 9.0 s each; one arm of 40 about 3.5 minutes); test 40 networks 7 s; Stage 2 run 2.2 s; choose 0.6 s; verdict, testbed, dry run, Stage 2 generation under 0.2 s; the study generation itself 1.7 s and 0.3 s. Every runner stage stops cleanly before `--max-minutes` (default 9) and resumes (exit code 3 = run again). L on your computer: at LT's 25.9 s per card the largest network (15 cards here) takes about 6.5 minutes, so `tuning_score.py run ... --max-minutes 9` stops between networks and resumes.

Tokens: not measured. `/usage` is a terminal command this cloud thread cannot run. No subagents. About 8 minutes of cloud compute went to timing runs on self-test networks. Plan was 1.1–1.7 M effective. This is the first heavy thread after your free full reset, so its weekly-limit cost sets `g1.weekly_rate_rule`; the coordinator needs your readings for that.

Decisions needed from the user: none to continue. D52 item 4 lists readings made in code that the spec left open, for you to see before B3 (the main ones: Score's choice uses the per-fold hold-out form; the path-rule set gets a full repeat of tune, choice and test, reported beside the primary; Stage 2 draws routes without replacement). Each stands unless changed by a dated addition before B3.

Notes for later batches:
- L (your computer, Remote Control): `python scripts/tuning_score.py check`, then `python scripts/tuning_score.py run data/tuning/review/packets data/tuning/review/laptop --max-minutes 9`, repeated until it finishes (exit code 3 means "not finished; run again"). With the 9-minute limit it scores about one network per command, so about 80 commands for 918 cards (about 6.6 hours of model time). Whether L may instead run as one overnight background command is the coordinator's question for you, since it departs from the 10-minute rule.
- V threads: `tuning_validate.py scope data/tuning/review/packets data/tuning/review/laptop data/tuning/review/validation/scope.csv` (frozen as it was in VT).
- G2 writes `data/tuning/review/candidates.csv` with columns network, asset_id, name, L, path_rule (1 or 0), one row per machine without the Attacker, and freezes it with `python scripts/tuning_freeze.py add G2 data/tuning/review/candidates.csv`.
- B3: `tuning_run.py tune --batch B3`, `choose`, commit `choice.json`, `test`, `verdict`, `testbed`, then the same with `--set path_rule`; B4: `stage2`, `stage2-verdict`. The testbed database must be present (B2a's note).

Next batch can start: yes, because every acceptance check of plan §6 passes. L needs you: your computer on, with Ollama and Remote Control running (plan §7).
