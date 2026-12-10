# Task RP: the re-plan before any V thread

*Written in the thread "Re-plan to finish by 19 December", Tuesday 1 December 2026, about 21:00 IST, at `617ca59`. Your message of 1 December (15:15 UTC, 20:45 IST), part B, governs. Plan v1.1 §8 holds the dates and the deadline. RP is a stop like G1: nothing below is applied until you decide, and no V thread starts before that. Times are IST unless marked UTC.*

## 1. What RP is, in plain words

The study has to be finished by **Saturday 19 December**. "Finished" means B3's results and D53 are committed, `docs/03-tuning-study-results.md` is written in plain words, B4 and D54 are done if they fit, every check has passed, and the branch is ready for you to merge. From 20 December you work only on the thesis and the slides.

Two things have changed since G1:
- The work cost about five times what G1 projected.
- The free credit ends tonight at 22:18. After that, the rest most likely runs on your Pro limits.

RP sets four things before any V thread starts:
- the dates of the remaining milestones;
- the cuts, taken in your order (a)–(d) only as far as they are needed, with what each saves;
- the rule that decides how far that is, from your first readings on the Pro limit;
- the checkpoints of 12, 16 and 19 December.

No measure has been computed on any study network, and none is computed here.

## 2. What was measured

| Reading | Value | Confidence |
|---|---|---|
| Credit, VT's validation to the end of B2b | $79 → $56, so $23 | measured, rounded to the dollar |
| Credit, 03:11 → 14:38 UTC today (readings update, coordinator, L's first part) | $56 → $52, so $4 | measured |
| Usage card, "Threads using the most" | B2b 26.7 M, G1 15.5 M, R 9.5 M, VT 8.7 M, B2a 8.6 M, B1 7.9 M; 12.9 M in unlisted threads; 89.8 M in all | measured, rounded to 0.1 M |
| Dollars per card-million | $23 for VT + G1 + B2b (50.9 M on the card), so about **$0.45**. $13 for C0 to LT, where R + B1 + B2a alone are 26.0 M, so at most $0.50 | likely. Both intervals agree. At Opus 5.5's API prices ($4 input, $20 output, $0.20 cache reads per million), $0.45 is what a mix of mostly cache reads costs, so the card very likely counts cache reads |
| Dollars per *planned* million | $10–16, against the $2.1–3.3 that G1 used | measured; it is the 5× overrun |
| Weekly limit, 03:11 → 14:38 UTC | 3% → 36% while the study's cloud work ran on the credit and you also worked on another project | measured; the source of the 33 points is unconfirmed (most likely your other project, since the study's cloud work was on the credit) |
| Five-hour limit at 14:38 UTC | 13%, resets 23:50 | measured |
| Run times (B2b's handoff) | tune 40 networks about 3.5 min; test 7 s; Stage 2 2.2 s | measured on self-test networks of the study's size |
| L | networks 1–2 scored (`c1bafbb`); the other 78 (894 cards) are scored by you tonight, about 5–6.5 h | — |

**What is not measured:** how many points of your weekly limit one study thread uses. Nothing so far ran on the Pro limit with a known token count. So the plan below is a schedule with a rule, and the rule is set from your first readings (§6).

## 3. Unconfirmed: what cloud threads draw on after 22:18

Your usage card names the credit "Projects credits for cloud sessions". When it expires, cloud threads will draw on one of three things, and your first readings after 22:18 will show which. The local sessions on Quasar (the L check) draw on your Pro limits in every case.

| If, after 22:18, a cloud thread… | it means | the plan then |
|---|---|---|
| moves your weekly and five-hour percentages (most likely) | it draws on your Pro limits | §5–§7 as written: the weekly budget, the 65% rule and the fit rule |
| moves neither, and a balance in dollars falls | it draws on paid usage or a new credit | the budget is dollars. The rest costs about **$28–54** at $0.45 per card-million (§4), or $24–43 after (a). You set a cap, and the same cuts apply in the same order until it fits: (a) saves $4–10, (b) $2–5, (c) $1–3, (d) $4–7 |
| moves neither, and nothing falls | it is not charged to you | only the dates bind; the plan runs with (a) alone |
| will not start | — | the threads run as local sessions on Quasar through Remote Control, on your Pro limits (first row). Quasar must then be on while they run |

## 4. The rest of the study, projected

Each figure is in card-millions (the usage card's unit), from the measured thread sizes rather than the plan's estimates. Every thread so far was 8–10 M, including the check of the batch before it and its own task, except two heavy ones: G1 (15.5 M), which kept the coordinator role, and B2b (26.7 M), which built the code. *Confidence: likely within the ranges. The coordinator's share is the least certain.*

| Step | Card-M | Basis |
|---|---|---|
| L check: hashes, handoff, commit (local session) | 3–5 | a check thread |
| RP amendment and V's task (this thread, then the coordinator) | 2–4 | — |
| V1 and V2 (about 160 cards in scope across 80 networks: about 15 failed, 15 rejected on a path, 130 sampled; G1 §4), with G2 inside V2 and the check of each thread before it | 16–28 | VT (8.7 M for 11 cards and its other work); cards read in batches |
| B3: check of G2, task, tune, choose, test, testbed, path-rule repeat, results, D53 | 8–15 | the runs take minutes, so this is a typical thread, not a build like B2b |
| B3's independent check (§5's standing duty) | 5–9 | a check thread |
| B4: Stage 2, its report, D54 | 5–8 | Stage 2 runs in seconds |
| B4's independent check | 3–5 | — |
| Results write-up in plain words, and the ready-to-merge check | 6–10 | — |
| The coordinator's own conversation, 2–19 December | 15–35 | the card's 12.9 M in unlisted threads over about two days; *unconfirmed* |
| **Total** | **63–119** (about $28–54) | the plan's earlier figure for V to B4, $42–88, overlaps it |

Before Thursday's reset (the L check, the amendment, V1, V2 and G2) is 21–37 M. Week 3–10 December (B3 and its check) is 16–30 M with (a), or 3–8 M more without it. Week 10–17 December (B4, its check, the write-up, ready to merge) is 17–29 M with (a).

## 5. The budget

| Window | Study's share | Who can use it |
|---|---|---|
| Now → Thursday 3 December, 04:30 | about **50 points** (from about 40% to about 90%). Your message of 30 November lifts the 65% rule until then, and whatever is unused is lost | the L check, the amendment, V1, V2 |
| 3 → 10 December, 04:30 | **65 points** (the 65% rule) | G2 if not done, B3, its check |
| 10 → 17 December, 04:30 | **65 points** | B4, its check, the write-up, ready to merge |
| 17 → 19 December | at most **15 points**, for failures only | the rest of that week is kept for the thesis, which starts on 20 December and draws on the same limit |

- **Assumption:** your other project stays within the 35% that the study leaves each week. On 1 December the weekly limit rose 33 points in about 11 hours while the study's cloud work ran on the credit. If that was your other project, it alone could use a week's study share in two such days.
- **Rules from Thursday:** one heavy thread a day. A thread starts only if its projected use keeps the weekly reading under 65%. Each thread starts at the beginning of a five-hour window where possible. If it hits the five-hour limit, it waits for the reset and resumes, which costs time but no budget, because B3's and B4's stages are resumable.

## 6. Milestones

| # | Milestone | Target | Latest | Window |
|---|---|---|---|---|
| 1 | L scored (you, one terminal command) | Wed 2 Dec, about 04:00 | — | your laptop; no Claude |
| 2 | L checked: hashes, `tuning_freeze.py check`, handoff, commit, push (local session) | Wed 2 Dec morning | before V1 | now → Thu |
| 3 | **Re-plan decided** | tonight, or Wed 2 Dec morning | before V1, because (b) and (c) are fixed then | — |
| 4 | RP amendment committed; the fit rule applied from your readings around milestone 2; V's task written | Wed 2 Dec | before V1 | now → Thu |
| 5 | **V done**: V1 (networks 1–40), V2 (41–80) with G2; 1–30 and 41–70 if (c) is taken | V1 Wed 2 Dec; V2 Wed night or Thu 3 Dec | **12 Dec:** if V is not done, stop and ask you | now → Thu, then 3–10 Dec |
| 6 | **G2**: `candidates.csv` frozen, verified | Fri 4 Dec | with V | 3–10 Dec |
| 7 | **B3**, with D53 | Sat 5 – Mon 7 Dec | **16 Dec:** if B3 and its check are not committed by the end of 16 December, B4 is dropped | 3–10 Dec |
| 8 | B3's independent check | Tue 8 Dec | as 7 | 3–10 Dec |
| 9 | **B4**, with D54 | Thu 10 – Fri 11 Dec | only if 8 is in by 16 Dec and the rule keeps B4 | 10–17 Dec |
| 10 | B4's independent check | Sat 12 Dec | — | 10–17 Dec |
| 11 | **Results write-up** (`03-tuning-study-results.md`) | Sun 13 – Mon 14 Dec | — | 10–17 Dec |
| 12 | **Ready to merge**: every check, `ledger.csv`, `sessions.csv`, branch state | Tue 15 Dec | **19 Dec, 23:59: nothing runs after this** | 10–17 Dec |
| — | Buffer, for failures only | Wed 16 – Sat 19 Dec | — | at most 15 points |

V runs before Thursday's reset on purpose: this week's points lapse unused otherwise, and V is the only work that can use them. WN (the Windows task) is outside the study and has no slot. It runs in the buffer only if budget is left, otherwise after 4 January. MG (your merge) can follow milestone 12 at any time.

## 7. The cuts, in your order

| Cut | What it is | Saves (card-M; $ at the credit's rate) | What it costs the study | When it must be fixed |
|---|---|---|---|---|
| **(a)** | A fresh coordinator conversation, started from this plan and the latest handoff. It is already a standing duty (§5), and it is repeated at a Thursday reset if the conversation has grown again | 9–23 ($4–10) | nothing; one handoff (about 1 M). *How to start it in the app is unconfirmed: if the project chat cannot be reset, a new project on the same repository and branch does the same* | now |
| **(b)** | The V threads run on **Sonnet 5.5**. At API prices it costs half of Opus 5.5 per token ($2 / $10 / $0.10 against $4 / $20 / $0.20). That your Pro limits count it the same way is likely but unconfirmed. Haiku 5.5 costs far less but is the weakest judge, and V's whole job is to catch the laptop's mistakes, so it is not proposed | 5–10 ($2–5), after the safeguard | The validator is a lighter model than VT's (VT's handoff does not record its model; this thread is configured for Opus 5.5). **Safeguard:** V1 first re-decides VT's 10 decided trial cards without reading VT's decisions. If it differs from VT on more than 1 of the 10 Filter 1 outcomes, V stops and asks. The disagreement rate that j2 reports is measured in V itself, so it describes the model actually used, and the thesis names that model. This changes G1's "no lighter model" (frozen in `plan.json` as `g1.lighter_model`), so it would be recorded by addition in D51 | before V1 |
| **(c)** | The declared 60-network subset: tuning 1–30, test 41–70 (`plan.json` `g1.networks.fallback`) | 3–7 ($1–3); about 25% of V's cards, a little of B3 | The main test's power. At a true win share of 70%, the chance of detecting it falls from 70% to 59% (G1 §5). The laptop still scores all 80 tonight, which costs nothing | **before V1**, as G1 fixed |
| **(d)** | Drop B4 (Stage 2) and its check | 9–15 ($4–7) | No Stage 2 result and no D54. Stage 2's paths stay frozen and unrun, and are reported as dropped for time. Decided before B3 starts, or by the 16 December date rule, so it cannot follow B3's result | before B3 starts, or 16 Dec |

**My one note on the order:** (c) saves the least and costs the main result's power, while (d) saves more and costs a secondary result. I have kept your order. If you would rather swap (c) and (d), say so with your decision.

## 8. (e), as a question only

If (a)–(d) are not enough, I will stop and ask you about **(e): the laptop's answers alone, with no Claude validation.** This changes D51 item 7 ("Claude validates every card the laptop rejects, plus a 20% sample"). Here is what VT showed about the laptop:
- Claude decided 10 of the laptop's outcomes. It overturned 1: the laptop's only rejection of a machine on an attack path was wrong (90005's PLC-01 is on two paths). So rejections on a path were wrong 1 time in 1.
- The sample of passes agreed 9 of 9 on pass or fail. That is weak evidence: the true disagreement rate could still be up to 34% (95% upper bound).
- 1 of 61 cards (1.6%) could not be parsed at all. Under (e) such cards would need a fixed rule in place of a decision.
- Under (e), the error type VT found would stand uncorrected. The candidate sets could not be called validated, and the path-rule set, which D51 item 7 already reports beside every primary result, would carry more weight.

**What (e) saves:** V entirely, 16–28 M, or 8–14 M after (b). Most of V falls before Thursday's reset, when budget lapses anyway. So (e) helps only if V cannot finish before Thursday. It does nothing for B3's and B4's weeks.

A lighter form exists if you want it when I ask: Claude checks only the about 30 failed and rejected-on-path cards and drops the 130-card sample. That keeps the check on the one error type seen, at about a fifth of V's cost. It changes j2, which reports the sample's rate, rather than the principle of D51 item 7.

## 9. The rule that applies the cuts

**What gets measured:** the first thread measured on your Pro limit. That is the L check on Quasar (milestone 2), using your readings before and after it and its tokens on the usage card. If the card does not list it, the coordinator uses its estimate, 3–5 M. That gives *r*, the weekly points per card-million, and *w* = 9 × *r*, the points one typical 9 M thread uses. The first cloud thread after 22:18 confirms which row of §3 applies.

**Then, before V1**, in your order (mid-range figures from §4 against §5):

| One typical thread uses (*w*) | Cuts taken | Which constraint decides |
|---|---|---|
| up to 15 points | (a) only | V fits before Thursday on Opus |
| 16–22 | (a), (b) | V on Sonnet fits before Thursday; B3's and B4's weeks fit up to about 25 |
| 23–25 | (a), (b), (c) | B3's week |
| 26–30 | (a), (b), (c), (d) | without B4, B3's check moves into the second week, and both weeks fit up to about 30 |
| above 30 | stop and ask you | not even (a)–(d) fit by 19 December. I ask you about (e), and whether the study may use more of 17–19 December, which the thesis needs |

- The edges are mid-range estimates, each uncertain by about a third.
- **The rule runs again at each Thursday reset** (3 and 10 December) on the actual readings. A cut is taken there only while it can still be taken: (b) and (c) only before V1, and (d) only before B3 starts or by the 16 December date rule.
- If the rule takes (d), it is recorded before B3 starts.
- These thresholds are G1's `weekly_rate_rule` "scaled to the work left after it", as `plan.json` already provides (plan §8), with (b) added in your order.

## 10. Checkpoints (yours, made exact)

- **12 December:** if V (V1, V2, and G2 verified) is not done by the end of 12 December, the coordinator stops and asks you. No B3 work starts in the meantime.
- **16 December:** checked each day from 12 December. If B3, its independent check and D53 are not committed by the end of 16 December, B4 is dropped. That is a date rule fixed now, so it cannot follow B3's result.
- **19 December, 23:59:** nothing runs after this. Whatever is not done is reported as not done in `03-tuning-study-results.md` and the handoff. The branch is left at its last verified commit.
- **Every thread** still takes your two readings before and after (§8), and the coordinator still verifies each thread before the next starts. B3's and B4's results are still checked by a separate thread before they are reported.

## 11. Recommendation, as one package

1. **(a) now.** After RP is decided, the coordinator writes its handoff, and a fresh coordinator conversation takes over from the plan and that handoff.
2. **(b), (c) and (d) taken by the rule in §9, in your order, and only as far as needed.** (b) and (c) are fixed before V1, from your readings around the L check. (d) is fixed before B3 starts, or by the 16 December date rule. If (b) is taken: Sonnet 5.5, with the 10-card safeguard.
3. **The milestones in §6**: V before Thursday's reset, B3 in the week of 3 December, B4 and the write-up in the week of 10 December, ready to merge on 15 December, and 16–19 December kept as the buffer.
4. **The checkpoints in §10.**
5. If (a)–(d) are not enough, **stop and ask you about (e)**, with §8's figures.

As recorded in project memory, repeated runs (the L check, V, G2) run at medium effort, and B3's results, the independent checks and decisions run at higher effort.

*Confidence: likely to fit in every band except the last. Which band you are in cannot be known until the first Pro reading.*

## 12. What you need to do

1. Start L tonight (the command is in the thread).
2. After 22:18: one reading (credit, weekly %, five-hour %, with the time).
3. Decide on the package in §11, or on any part of it.
4. Wednesday morning: readings before and after the L check. They set the band in §9 before V1.

## 13. After you decide: the RP amendment (one commit)

- **D51:** an RP note by addition, as at G1. It records the deadline in place of `g1.weeks`, the rule of §9, (b)'s safeguard if (b) is taken, and the checkpoints. `plan.json` is frozen and is not changed. Its `g1` block stays as the record of G1's time, and the note says which values RP replaces.
- **The plan:** §2 (v), and (r) and (j2) if the rule takes (c) or (b); §6's rows for V, G2, B3 and B4; §8's tracking table with an RP row; §11.
- **`ledger.csv`:** this file's row at its commit. **`sessions.csv`:** this thread's row.
- **Then** the coordinator applies the rule from your readings around the L check, writes V's task, and starts V1.

## 14. Stop

Nothing above is applied until you decide. No V thread has started. No measure has been computed on any study network.
