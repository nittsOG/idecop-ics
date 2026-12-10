# Task B2a: the generator, the packet export and the scoring script (pilot, part 2)

*Written by the coordinator role, 30 November 2026, with plan v1.0 (`docs/03-tuning-execution-plan.md`), after batch B1 was verified (commit `51be3d1`) and stop S1 passed (commit `3704806`). A fresh thread can run this batch from this file alone. Where this file and the plan disagree, the plan governs; where this file and D51 or `docs/03-tuning-study.md` disagree, those govern. Stop and ask.*

## 0. Setup

- **Branch:** `tuning-study`, at the commit that added this file or later. Never touch `main`.
- **Where:** the cloud. Python 3.14 in `.venv` from `requirements.lock`; the testbed database built from `data/schema.sql` and `data/seed.sql`, then `scripts/review_io.py restore data/review/plausibility_review.csv`. Never run `scripts/freeze.py` to check it (it has no `--help` and rewrites Phase D's manifest).
- **Integrity (plan §9, D51 item 15):** no measure is computed on any network: not F, not greedy, not any evaluation measure. No study network (seeds 50001–50080) is generated in this batch; B2b does that. The self-tests use seeds from 90001 and the testbed. Crit is computed on the testbed only, by Phase D's frozen functions, for the self-test D51 item 5 requires.
- **Estimated tokens:** 1.0–1.5 M effective. If you project more than 2 M, stop and ask.

## 1. What to read (search first)

1. `docs/03-tuning-study.md` §2–§5 (the generator, the routes, paths per network, candidates) and §11.
2. `data/tuning/plan.json` (the values; the code reads them from there).
3. D51 items 4–7 in `docs/00-decisions-log.md` (grep `^\*\*D51`).
4. `data/seed.sql`: assets, paths and steps, conduits, edges, plant facts, profiles, SL-T vectors, process shares.
5. `src/graph_model/__init__.py` (load_graph, compute_criticality), `src/plausibility/__init__.py` and `prompt.py` (asset_context, run, derive), `src/explain/ollama.py` (the Ollama client and its settings).
6. `docs/03-attack-catalogue.md` §1 (the route table), for path descriptions only.

## 2. The work

1. **The generator** (`src/tuning/`, new package), exactly as `03-tuning-study.md` §2: counts, the twelve connection rules in order, the four conduits, detectability with D33's exposure exception, the machine order, `random.Random(50000 + k)` for study networks and `random.Random(k)` for k ≥ 90001. Every random draw goes through one draw interface, so the testbed can be built by forcing draws (§2.5) on the same code path. Protocols follow the testbed's edge kinds; the new firewall → HMI / PLC edges carry no protocol, as D30's firewall → Engineering WS-2 does. Edge weights are 1.0 (recorded placeholders that no computation reads, D33 A35).
2. **Routes and paths** (§3–§4): placements of the 12 routes (moves on recorded connections in either direction, D30), the shuffle, the round-robin with the no-shared-machine preference, n = 7 or 8, shortfall reported. R01, R03, R04 and R05 take P1–P4's step templates exactly; the other eight take the declared labels with empty technique IDs.
3. **Profile templates** (j1): role, runs and routine activity by machine type, made from the testbed's own texts, filled from the network's connections, with no tokens. On the testbed they must reproduce the seed's texts exactly.
4. **SQLite export:** each network written to a database built from `data/schema.sql`, so Phase D's loaders and `src/plausibility/prompt.py`'s `asset_context` read it unchanged.
5. **Packet export** (`scripts/tuning_packets.py`): one packet per network: plant facts, the paths, one card per machine (the Attacker excluded) with the exact prompt context and its `context_sha256`. In this batch it exports only the five trial networks LT and VT need (seeds 90001–90005, plan.json `trial_networks_lt_vt`), under `data/tuning/trial/`, apart from the study's folders, with their SHA-256.
6. **The scoring script** (`scripts/tuning_score.py`), for LT and L on the user's computer: reads packets, calls Ollama with `qwen3:4b-q4_K_M` (thinking off, temperature 0), uses `prompt.run`'s retry-once rule (an unparseable answer is retried once, then marked failed, never guessed), saves after each network and resumes, and writes raw answers, timings, the model tag, run metadata and SHA-256 sums. It has a preflight and a `--dry-run` that needs no Ollama.
7. **Self-tests** (`scripts/tuning_selftest.py`): the testbed rebuild (18 connections with protocols; P1–P4 from R01, R03, R04, R05; P5 supplied; the nine path-rule candidates; risk values; Crit equal to the frozen values on the testbed database; profile texts); plan.json agrees with the spec (routes, counts, grid size); generator invariants over seeds 90001 onwards (counts in range, every edge from a rule, conduit check passes, paths valid and counted, determinism); the packet export and the scoring loop with a stand-in model (retry, failure, resume). Short summary to the screen, full output to a file.
8. **Record-keeping:** the registry row(s) for new files in `docs/00-project-index.md` if the registry lists code; `README` or setup notes only if a command changes; the plan's §8 B2a row is the coordinator's, not this thread's.

## 3. Acceptance checks (plan §6)

- `tuning_selftest.py` passes; the four existing self-tests still pass.
- The generator, given the testbed's counts and draws, rebuilds its 18 connections, and P1–P4 from routes R01, R03, R04 and R05; with P5 supplied as the testbed's own path, it gives the testbed's nine path-rule candidates, risk values and Crit (D51 item 5).
- No measure is computed on any network; no study network is generated.
- The five trial packets exist and their SHA-256 match the handoff and `ledger.csv`.
- Every file in the handoff exists and its SHA-256 matches; `git status` shows only this batch's files.

## 4. Close

Measure tokens with `/usage`, or say it cannot be run. Handoff `data/tuning/handoffs/B2a.md` (plan §5 template), rows in `sessions.csv` and `ledger.csv`. Commit with the message `B2a: generator, packet export and scoring script (plan §6, batch B2a)` and no attribution trailers; push to `tuning-study`; never amend, rebase or force-push. Then stop: LT runs on the user's computer and needs the user.

## 5. Stop and ask

- A rule in `03-tuning-study.md` that cannot be coded without a choice it does not make, and that changes which networks or paths are drawn: stop and ask. A choice that changes only text shown on cards (a profile sentence, a path description) is made, declared in the handoff, and left for the user to see.
- The testbed rebuild fails in a way that needs a change to D51's rules.
- Projected tokens above 2 M.
