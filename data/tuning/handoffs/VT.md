# VT handoff
Started from commit: ea3dc09 (LT); verification and task in 18ae8a8, handover in 2c66917, scope draw in fb3d250     Date: 30 November 2026 (UTC; 1 December in IST)     Thread: Validate trial scores (batch VT)

Done:
- Coordinator verification of LT (commit 18ae8a8): the 15 files hashed in handoffs/LT.md match ledger.csv; laptop `SHA256SUMS` 10 of 10 and trial packet sums check; all five self-tests pass on Python 3.14.6 in the cloud (tuning 61 of 61, evaluation, explanations 40, Screen 2 41, structure check); the regenerated self-test log is byte-identical. ledger.csv's LT rows carry ea3dc09.
- The user's addendum and the design chat's handover (commits 18ae8a8, 2c66917): `handoffs/M0-close.md` saved verbatim with the addendum appended; plan v1.1 (combined $13; two-reading rule; VT budget test; 10-minute rule in B2b's acceptance and D51 by addition; task WN; coordinator duties; §10 measurement gap); sessions.csv's combined row and five reading columns; `tasks/VT.md`.
- Scope (commit fb3d250, before any card was read): `scripts/tuning_validate.py scope`. Of 61 cards: 1 failed, 1 rejected on a path, 16 rejected on no path, 43 passed; sample 9 of 43 with `random.Random(51020)`.
- Validation: Claude read and decided the 11 cards in scope (`decisions.csv`, a reason on each); the 16 off-path rejections are decided by the path rule (D26 item 4, D51 item 7) with the laptop's answers kept.

Result:
- Failed card 90005 HMI: decided by Claude, Mostly Yes on all four; passes.
- Rejected on a path, 90005 PLC-01: **overturned** to pass. The laptop scored T7 No saying PLC-01 is on no path, but it is step 2 of T7 and step 3 of T2.
- **Sample disagreement rate (j2): 0 of 9 on the Filter 1 outcome.** Some level differed on 8 of 9. The laptop is systematically more generous on Malice fidelity and Feasibility (Yes where the testbed's confirmed cards, which Claude followed for consistency, give Mostly Yes or Mostly No) and stricter on some Interaction levels (Mostly No for paths that start or end at the asset). None of these flips Filter 1, since Mostly No passes.
- Overturn rate over the cards with a laptop answer that Claude read: 1 of 10 (rejected 1 of 1, sample 0 of 9).
- Final passes per network: 90001 11, 90002 8, 90003 9, 90004 8, 90005 9 (45 of 61 cards).
- Observation for G1/B2b, not changed here: in the packets, steps of the routes added by the catalogue (for example "Jump host to HMI to PLC", "Internet-exposed HMI") show no technique, only the tactic. The laptop still answered, but these cards give it less to go on than the testbed routes.

Not done / deferred:
- No study network was generated and no measure was computed on any network (plan §9). LT's files are unchanged.
- The budget-test verdict and the "after" readings: for the coordinator.

Files (also in ledger.csv):
- data/tuning/trial/validation/scope.csv — 4a837cf419f104ab7535ee0f7af335a36d07285b768cd6dc61d8a43215d03050
- data/tuning/trial/validation/decisions.csv — 264721ae4602b8ffc2dd57fa8b69497179b571b30bcea4d6c5a9c273cb7cce16
- data/tuning/trial/validation/summary.json — ac157c2d116cddb5dfbea95f125eaaa16886b87a423235cfdcaa59352bd4feb0
- data/tuning/trial/validation/SHA256SUMS — f18a88c10af2057a36130208c83549c43b30b440de8a05367892f608a2231cf5
- scripts/tuning_validate.py — 6e12c30849abfa24a1ce46656a07de5425a2106c1500f309bb71854069ab4e89
- data/tuning/handoffs/M0-close.md, data/tuning/tasks/VT.md, data/tuning/sessions.csv, data/tuning/handoffs/VT.md — hashes in ledger.csv
- (also changed, not hashed: data/tuning/ledger.csv, docs/03-tuning-execution-plan.md, docs/00-decisions-log.md)

Checks run:
- `python scripts/tuning_validate.py scope ...` re-run reproduces scope.csv byte for byte — pass.
- `python scripts/tuning_validate.py check data/tuning/trial/validation/scope.csv data/tuning/trial/validation/decisions.csv` — pass (27 decisions: every card in scope decided, every final answer passes the sequential and path rules, a reason wherever Claude differs).
- `sha256sum -c SHA256SUMS` in `trial/validation/` 3 of 3, in `trial/laptop/` 10 of 10 — pass.
- `git status` showed only this batch's files before commit — pass.

Tokens: not measured (`/usage` cannot run in a cloud thread). Counted: 11 cards read, 20,117 characters of card context, no subagents. Plan was 0.3–0.5 M. This thread also did the LT verification and the v1.1 plan update.
Readings before (the user's screenshot, 30 November 19:43 UTC): credit $79 of $100; five-hour 35%; weekly 94% (Pro). Credit expires 1 December 2026, 22:18 IST (16:48 UTC). A free full reset is available until 11 December 2026, 03:30 IST.
Readings after: ______ (coordinator)
Budget-test verdict: ______ (coordinator)

Decisions needed from the user:
- None from VT itself. For G1: the sample agreed with the laptop on every Filter 1 outcome, while the one real rejection on a path was wrong. That argues for keeping "every rejected card plus a sample" (j2 A).
- The credit expires before the weekly reset; the coordinator should plan around that (addendum item 4).

Next batch can start: yes on the evidence (every card in scope decided with reasons; checks pass), subject to G1 and the budget test.
