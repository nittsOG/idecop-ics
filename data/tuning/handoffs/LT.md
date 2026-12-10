# LT handoff
Started from commit: 4bc738f (B2a), verified and task written in f90988c     Date: 30 November 2026 (UTC)     Thread: LT: verify B2a, score trial networks (on the user's computer)

Done:
- Coordinator verification of B2a (commit f90988c): all 19 files hashed in handoffs/B2a.md match their SHA-256 in ledger.csv at 4bc738f; `data/tuning/trial/SHA256SUMS` checks; all five self-tests pass on Python 3.14.10 on the user's computer (tuning 61 of 61, evaluation, explanations 40, Screen 2 41, structure check), and the regenerated `selftest-B2a.log` is byte-identical to the committed one. ledger.csv's B2a rows carry 4bc738f; plan §8 updated; tasks/LT.md written.
- LT: the five trial networks (seeds 90001–90005, 61 cards) scored with Ollama 0.40.19, model `qwen3:4b-q4_K_M` (digest 2bfd38a7…14e0, Q4_K_M, 4.0B), thinking off, temperature 0, seed 0, num_ctx 8192, num_predict 900, reached at `IDECOP_OLLAMA_URL=http://192.168.115.1:11434` (Ollama on Windows, listening on the host-only address). One uninterrupted session, 18:30:49–18:57:09 UTC; no resume was needed.

Result: 61 cards, 60 scored on the first attempt, 1 marked failed after one retry (1.6%, well under plan §10's quarter). The failed card is network 90005, HMI (asset 8): both attempts parsed as JSON but lacked the interaction entry for T1 (`no interaction entry for T1`); no levels were written for it, and it is left for VT. Model time 1579.8 s in all (90001 337.5 s, 90002 298.7 s, 90003 332.8 s, 90004 263.4 s, 90005 347.4 s), about 26 s a card.

Not done / deferred:
- No study network was generated and no measure was computed on any network (plan §9). Answers were not read or judged here; that is VT's work.

Files (also in ledger.csv):
- data/tuning/trial/laptop/90001.csv — b34d14f8453937a0af88d7c50b9caefcf4756142fef153aef33a9d3dc502ecd5
- data/tuning/trial/laptop/90001.raw.jsonl — fb4817fdfcfed8bd9a950fd9e3f487b43f13a6fad80426518cad1fb53b6954b1
- data/tuning/trial/laptop/90002.csv — 4b86478e76e01c07d1905a3a87fc5afb6439f4acfd4e03683b38737d366780d3
- data/tuning/trial/laptop/90002.raw.jsonl — ef0ebdc6a776beaccfb39f95a07e03f863cc50960818ceefd6c2765e622444b8
- data/tuning/trial/laptop/90003.csv — 8e20fe8e17eafaf98eac5b6553c1644586d936b00fc5bae0dfb60b9c385d4368
- data/tuning/trial/laptop/90003.raw.jsonl — cf05a4ac141e9e8b51522c752eb1a865d71682c70991b4f2146fb9f7c39f199c
- data/tuning/trial/laptop/90004.csv — 5a7dd54c7ad485632c073ee46acc07af99189d18a2871a0df86073eb7a610f0a
- data/tuning/trial/laptop/90004.raw.jsonl — 7ab13f6acde11b3dab182c1e5eef4f6cbfce06e1e8bd3f1037cfefec68a110f8
- data/tuning/trial/laptop/90005.csv — 325c9968d7cc3137937ab51df65e60153ac0d3890fb52dec3d9d3ec66f7bc252
- data/tuning/trial/laptop/90005.raw.jsonl — 4d9bfcfb8deb22fd6984424244ab2681948b02233e8c21b443b011ba2b14c660
- data/tuning/trial/laptop/run.json — 9bc63606a3dd57ae2d1508b17035688076d0e7253f3438f0de968d87a7306133
- data/tuning/trial/laptop/summary.json — 77edeeab1c0da9c916da7b4a43d71118d978ed9987ee5fa74d291b754c2d4347
- data/tuning/trial/laptop/SHA256SUMS — 2bc799c4df778097ea39231e140efd7f8081c10e2720be134b1369acb93ba2d5
- data/tuning/sessions.csv — hash in ledger.csv
- data/tuning/handoffs/LT.md — this file; its hash is in ledger.csv
- (also changed, not hashed: data/tuning/ledger.csv)

Checks run:
- `python scripts/tuning_score.py check` — READY (model present, warm-up answered).
- `python scripts/tuning_score.py run data/tuning/trial/packets data/tuning/trial/laptop --dry-run` — pass: 5 packets, 61 cards, every context matches its hash, longest prompt 8,212 characters.
- `python scripts/tuning_score.py run data/tuning/trial/packets data/tuning/trial/laptop` — exit 0; every card answered or marked failed.
- `sha256sum -c SHA256SUMS` in `data/tuning/trial/laptop/` — pass, 10 of 10.
- The five packet hashes in run.json equal the B2a rows in ledger.csv — pass. run.json records commit f90988c and the system prompt's SHA-256.
- `git status` showed only `data/tuning/trial/laptop/` before the close files — pass.

Tokens: `/usage` is a terminal command Claude cannot run itself; the app's usage reading was taken at the end instead: Pro plan, 5-hour window 25% used, weekly (all models) 92% used, resetting 2 December 23:00 UTC. Context at close 114,456 tokens; the thread total was not metered. Plan was under 0.1 M. No subagents.

Decisions needed from the user:
- The weekly limit is at 92% with two days to reset (plan type: Pro, now known). VT is estimated at 0.3–0.5 M; the coordinator should check it fits before starting VT, or wait for the reset.

Next batch can start: yes on the evidence (every card answered or marked failed, hashes written, failure rate 1.6%), subject to the usage check above.
