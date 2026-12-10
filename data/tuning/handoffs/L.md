# L handoff
Started from commit: `beff095` (the scoring itself ran at `745c5ee` for networks 1–2 and `09a353e` for networks 3–80; the scorer, prompt and packets are frozen and the same at all three)     Date: 2 December 2026     Thread: Check and commit laptop scoring (L), on your computer

Done:
- **Scoring (you, 1 December):** networks 1–2 were scored in two nine-minute parts and committed at `c1bafbb`. Networks 3–80 were scored by your one command (`--max-minutes 720`, plan §7) in one session, 15:25:48–21:06:50 UTC (20:55–02:36 IST), 5 h 41 min, with no stop and no resume.
- **The check (this thread):** every check below passes. The 78 new networks' answers, `run.json`, `summary.json` and `SHA256SUMS` are committed here.

Result: 918 cards in 80 networks, all 918 with a usable answer, 0 marked failed (0%; plan §10's limit is a quarter). 917 were answered on the first attempt. One needed its one allowed retry and was then usable: network 68, HMI (72.1 s for both attempts, the slowest card). Model time 20,975.8 s in all (5 h 50 min), 22.8 s a card on average. Model `qwen3:4b-q4_K_M`, digest 2bfd38a7…14e0 in all three sessions, Ollama 0.40.19, thinking off, temperature 0, seed 0, num_ctx 8192, num_predict 900.

One thing that looks odd and is harmless: the timestamps of networks 57 and 58 are 6.3 s closer together than network 57's model time. Every other network's timestamps agree with its model time to about a second. The likely cause is the computer's clock being corrected by about 6 s during network 57 (*likely*, not confirmed). The model times come from a separate timer and are not affected.

Not done / deferred:
- The answers were not read or judged here, and passes and rejections were not counted. That is V's work (D51 item 7).
- No measure was computed on any study network (plan §9); there is no `data/tuning/runs/` folder.
- The self-tests were not re-run: L changed no code, and `tuning_freeze.py check` confirms that the frozen code is unchanged.
- The Colab side check is not part of L and waits for your decision.
- RP §9's rule was not applied. That is the coordinator's step; the readings it needs are under Tokens.

Files (also in ledger.csv). As for B2b's packets, one `SHA256SUMS` row covers the 160 answer files (`1.csv`–`80.csv`, `1.raw.jsonl`–`80.raw.jsonl`):
- data/tuning/review/laptop/SHA256SUMS — e557130fefbe59d26ce651d6a9e61acc0e74dd50ce9efec32b47ee78bd77a5a4
- data/tuning/review/laptop/run.json — 013f84151ecff45a5ecc03c223b8b7b5154c2ef4bba6a1e504aff9a6e5e1874a
- data/tuning/review/laptop/summary.json — d542ce64e39ed3da4282073cf9aa52d0c9083fccf9c44d759d4cab0d1ececc42
- docs/03-tuning-execution-plan.md, data/tuning/sessions.csv, data/tuning/handoffs/L.md — hashes in ledger.csv
- (also changed, not hashed: data/tuning/ledger.csv; the L rows are added in the next commit, with this commit's hash)

Checks run (Python 3.14.10, on your computer):
- `sha256sum -c SHA256SUMS` in `data/tuning/review/laptop/` — pass, 160 of 160; the folder holds those 160 files, `run.json`, `summary.json` and `SHA256SUMS`, and nothing else.
- `python scripts/tuning_freeze.py check` — pass: 121 frozen files match, and Phase D's manifest too. `python scripts/tuning_run.py check` — pass.
- `python scripts/tuning_score.py run data/tuning/review/packets data/tuning/review/laptop --dry-run` — pass: 80 packets, 918 cards, every context matches its hash.
- `sha256sum -c SHA256SUMS` for the packets (80 of 80) and the networks (1 of 1) — pass.
- A one-off script (not committed) — pass on all 80 networks:
  - each packet's SHA-256 is the same in the manifest, in `run.json` and in the header of that network's raw file;
  - model, options and thinking setting are the same in every header;
  - every packet card has exactly one answer row and one raw record, in the same order, with the same context hash;
  - re-reading each raw answer with the frozen parser gives exactly the levels, reasoning and notes in its csv row (918 of 918);
  - `summary.json` agrees with the rows.
- Networks 1–2's four files and the first two sessions in `run.json` are byte for byte (files) and entry for entry (sessions) as committed at `c1bafbb` — pass.
- Every row of `ledger.csv` (97) matches its file at its commit — pass.

Tokens: 1.85 M in 14 requests, counted from this session's own transcript on your computer up to the 'after' reading below (all input, output and cache tokens; 1.72 M of it is cache reads, which are billed at a fraction of the input price). `/usage` cannot be run by Claude. No subagents. Plan was under 0.2 M (effective tokens, a different unit); RP §4 projected 3–5 M for this check.

Readings for RP §9 (read by this thread from the app's usage card, Pro plan; the weekly limit resets 2 December 23:00 UTC, Thursday 04:30 IST):
- before: weekly 53%, five-hour 3% (13:57 UTC, a few minutes into the thread, so its first requests are already in it);
- after: weekly 54%, five-hour 6% (14:00 UTC, before this commit; writing the last files, the commit, the push and the last messages are not in it).
- change: weekly +1, five-hour +3 points, over 1.33 M tokens between the two readings (of which most are cache reads). The card shows whole points only, so the true weekly change is under 2 points. So RP §9's *r* is under 1.5 points per million tokens as counted here, and *w* (9 M) is under 14 points. This is an upper bound from a short thread, not a measurement of *w*. It assumes that the usage card counts tokens as the transcript does, cache reads included, and that its percentages were up to date; both are *unconfirmed*. A V thread, which writes more, may use more per million. Any other use of your plan in those minutes is in it too.

Decisions needed from the user: none for L.

Next batch can start: yes as far as L is concerned (every card answered, hashes match). The coordinator first verifies this commit and applies RP §9's rule; V1 does not start before that.
