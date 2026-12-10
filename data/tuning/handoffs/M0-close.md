Handover from the design chat (claude.ai), 1 December 2026. Save this message
verbatim as data/tuning/handoffs/M0-close.md, then act on it. From now on this
project runs the whole tuning study. The design chat steps back and is consulted
only if the user asks.

1. Verified by the design chat at ea3dc09:
- All work is on tuning-study; main is untouched at c8a402a; no commit has trailers.
- All 54 ledger.csv rows match their SHA-256; Phase D's 19 frozen files are
  unchanged; both trial SHA256SUMS files check.
- scripts/tuning_selftest.py, re-run independently: 61 of 61 pass.
- D51 matches plan §2 and the C0 answers. The catalogue's 39 technique IDs are
  real ATT&CK for ICS techniques with matching names (T0873.001 not confirmed
  offline).
- LT: 61 cards, 1 unparsed, 25.9 s per card; scoring about 920 cards takes
  about 6.5 hours, one overnight run.

2. Budget, first:
- The user is on the Pro plan (LT's usage reading). Record (v) as Pro.
- At LT's end the weekly limit was 92% used, against the plan's 65%; it resets
  on 2 December at 23:00 UTC. Start no heavy thread (VT, B2b, V) before the
  reset. If one is running, stop it cleanly at a commit unless the usage page
  shows room.
- /usage cannot run in cloud threads, so R, B1 and B2a were never measured.
  From now on, ask the user for the usage page's weekly and five-hour
  percentages before and after every thread, and record both in sessions.csv
  and §8. The difference is the cost unit G1 needs.
- At G1, project the rest of the study in percent of the weekly limit from
  those readings. Explain the options to the user in plain words, with your
  recommendation: the pre-declared cut to 60 networks, dropping B4, more weeks,
  or a lighter model for mechanical threads if the plan allows one. The user
  decides.

3. Gaps to close before B2b freezes the code:
- The user's opening brief requires every command to finish within 10 minutes.
  Neither D51 nor 03-tuning-study.md states it. Add it to B2b's acceptance:
  time each command on generated networks, and split any that would take
  longer into resumable parts. Record it in D51 by addition.
- D50's Windows item (Smart App Control blocks the Node.js launcher; the likely
  fix is python -m nodejs_wheel) has no batch. Add a small task after B4,
  outside the study, together with a .gitattributes that keeps LF line endings
  so Windows clones keep the frozen hashes valid.

4. Duties that move here from the design chat:
- At every stop, explain the question plainly first, with the options and your
  recommendation, and check that the user has understood before recording his
  decision.
- Before B3's and B4's results are reported, a separate thread that did not
  produce them checks them against the manifest, the plan and D51.
- When this conversation grows long, close it with a handoff and start a fresh
  coordinator conversation from the plan and the latest handoff.
- At MG, give the user a table of the claude.ai Project Knowledge docs that
  changed, for him to sync.

5. Record this as plan v1.1: commit this file; update §2 (v), §6 (the small
   task), §8, §10 (the measurement gap and its fix) and §11. Commit and push
   without trailers, then tell the user what changed and when VT can start.

Addendum to the handover, 1 December 2026 (append it to M0-close.md):

The user's free $100 credit went from about $95 to about $82 between the start of
the Windows setup and the end of LT. So C0, R, B1, S1, B2a, LT and their checks
cost about $13 together. Record that in sessions.csv and §8 as one combined
measured figure for those batches.

1. From now on, record two readings before and after every thread: the credit
   balance in dollars, and the usage page's weekly and five-hour percentages.
2. Run VT as the test. If the credit drops and the weekly percentage barely
   moves, the threads run on the credit: lift the hold until the weekly reset
   (handover item 2), and make the budget the credit, capped at $50 for the
   whole study, instead of 65% of the weekly limit. If the weekly percentage
   rises too, keep the hold and the 65% rule.
3. At G1, project the rest in dollars from these readings. The plan's estimates,
   scaled by the $13 measured, put the remaining batches at roughly $12–24 with
   sample checking, or $21–38 with every card checked.
4. Ask the user whether the credit expires, and schedule around that date if
   it does.
