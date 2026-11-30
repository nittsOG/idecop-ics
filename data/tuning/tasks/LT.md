# Task LT: laptop scoring of the five trial networks

*Written by the coordinator role, 30 November 2026, with plan v1.0 (`docs/03-tuning-execution-plan.md`), after batch B2a was verified (commit `4bc738f`). Where this file and the plan disagree, the plan governs; where it and D51 or `docs/03-tuning-study.md` disagree, those govern. Stop and ask.*

## 0. Setup

- **Branch:** `tuning-study`, at the commit that added this file or later. Never touch `main`.
- **Where:** the user's computer (plan §7), in its local clone, with the `.venv` and the testbed database already present. Ollama serves `qwen3:4b-q4_K_M`; set `IDECOP_OLLAMA_URL` to the address that reaches it (as for the explanations, `docs/04-setup-guide.md` §7).
- **Integrity (plan §9):** no study network (seeds 50001–50080) is generated; no measure (F, greedy, any evaluation measure) is computed on any network. The trial networks (seeds 90001–90005) are scored only. Nothing is re-run because of a result.
- **Estimated tokens:** under 0.1 M.

## 1. The work

1. `python scripts/tuning_score.py check` (preflight; scores nothing).
2. `python scripts/tuning_score.py run data/tuning/trial/packets data/tuning/trial/laptop --dry-run`.
3. `python scripts/tuning_score.py run data/tuning/trial/packets data/tuning/trial/laptop`, resumed if stopped, never restarted from scratch because of an answer.

## 2. Files produced

`data/tuning/trial/laptop/`: `<k>.csv` and `<k>.raw.jsonl` for k = 90001…90005, `run.json`, `summary.json`, `SHA256SUMS`.

## 3. Acceptance checks (plan §6)

- Every one of the 61 cards is answered or marked failed (none guessed).
- `SHA256SUMS` written and checks; the packets' hashes in `run.json` match the B2a hashes in `ledger.csv`.
- `git status` shows only this batch's files.
- Report the failure rate: above a quarter of the cards goes to G1 (plan §10).

## 4. Close

`/usage` (a local session, so it can run), recorded in `sessions.csv`. Handoff `data/tuning/handoffs/LT.md` (plan §5 template), rows in `ledger.csv`. Commit `LT: laptop scoring of the five trial networks (plan §6, batch LT)`, no attribution trailers; push to `tuning-study`; never amend, rebase or force-push. Then stop: VT is a cloud batch.

## 5. Stop and ask

- Ollama unreachable, or the model tag differs from `qwen3:4b-q4_K_M`.
- A packet refused by the hash checks.
- The run needs a change to the scoring script.
