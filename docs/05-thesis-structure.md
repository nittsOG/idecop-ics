# Thesis Structure and Writing Plan

Defines the chapter structure for the final project report, what each chapter contains, which existing document supplies its material, and the order in which to write them. This is the plan document, not the thesis — chapter drafts live in separate `05-*` files.

**Template caveat.** The institutional template is not yet available. Everything below is structured to survive that: chapter *content* and *order* rarely change between templates, while front matter, numbering conventions, citation style and margins always do. Those template-dependent items are isolated in §6 so that only that section needs revisiting.

---

## 1. The central fact about this thesis

Most of it is already written.

Eleven specification and research documents exist, produced during Phases A and B, containing the problem definition, the threat model, the testbed design, the optimisation formulation, the AI architecture and a decisions log recording the rationale for every significant choice. The writing task is therefore **transformation, not creation**: converting working documents into thesis prose, adding the connective argument, and filling genuine gaps.

Two consequences follow:

- The Literature Review and Methodology chapters are draftable now, before the build finishes. Leaving them until after Phase D is the largest avoidable schedule risk in the project.
- The decisions log is an unusual asset. Most students reconstruct their rationale months later from memory. Here, every design choice has a dated record of what was considered, what was chosen, and why — including the choices that turned out to be wrong. That is what makes a Methodology chapter defensible under questioning rather than merely descriptive.

---

## 2. Chapter structure

Six chapters. This is the standard shape for an M.Tech project report and maps cleanly onto the existing material.

### Chapter 1 — Introduction
**Purpose:** establish the problem and why it matters, before any technical content.
**Target: 8–10 pages.**

| Section | Content | Source |
|---|---|---|
| 1.1 | Background — OT/ICS security, why detection is constrained in OT | New writing; NIST SP 800-82 grounding |
| 1.2 | Cyber deception as a detection mechanism | `01-thesis-citation-shortlist.md` §III |
| 1.3 | Motivation — placement determines value | `01-original-brief.md` §2 |
| 1.4 | Problem statement | `formal-problem-definition.md` |
| 1.5 | Research questions, primary and secondary | `formal-problem-definition.md` §8 |
| 1.6 | Scope and boundary — what this is not | `01-original-brief.md` §4 |
| 1.7 | Contributions | Synthesised from the whole |
| 1.8 | Report organisation | Written last |

**Note:** §1.6 is not padding. The boundary is the most common misreading of this project, and stating it in the introduction prevents the examiner from spending the viva on a question you already answered.

---

### Chapter 2 — Literature Review
**Purpose:** establish what exists, what does not, and where this work sits.
**Target: 15–18 pages. Status: substantially drafted for TA-1.**

| Section | Content | Source |
|---|---|---|
| 2.1 | Review methodology and its stated limitations | TA-1 §2.1 |
| 2.2 | OT/ICS deception systems — generation and fidelity | Shortlist §III |
| 2.3 | Placement optimisation in enterprise IT and adjacent domains | Shortlist §II |
| 2.4 | Deception placement in OT — the closest prior art | Shortlist §I *[D47: with the four commercial distinctions of `iteration-13-findings.md`, and how IEC 62443 zones and conduits enter the objective: numerically through Crit(v), structurally through the paths]* |
| 2.5 | Criticality scoring methods | Shortlist §VI |
| 2.6 | Candidate feasibility and decoy detectability | Shortlist §VII *[D47: the threat model's assumption that an emulated decoy can be recognised, from #3, #334 as reported in #3, and #352 §4.9]* |
| 2.7 | Deterministic planning with model-generated explanation | Shortlist §II (SPEAR, i-EXAM) |
| 2.8 | Standards and frameworks — IEC 62443, ATT&CK for ICS, NIST 800-82 | Shortlist §IV |
| 2.9 | Comparative summary table | TA-1 §2.3 |
| 2.10 | Research gap | TA-1 §3 *[D47: the working novelty claim is A28's, final after A17's update re-run]* |

**The one section that needs care:** 2.4. Jay (2023) requires a full paragraph arguing the three distinctions explicitly — single VLAN versus multi-zone, IEC 61850 versus IEC 62443, equilibrium over decoy type versus composite multi-metric objective. Rowe (2025) needs its own disambiguation, being the closest-*sounding* work. Everything else in the chapter can be grouped and summarised. *[D35, 11 November 2026: 2.4 must also treat A17's two T2 works, Park & Dagher and Dong et al., with the differences mapped in `01-search-screening-record.md` §3. It must cite Gong et al. from its abstract and say its full text was not accessible (shortlist entries 8, 45 and 46).]* *[D36, 15 November 2026: 2.4 must also treat the patent arm: CN 122339846 A/B (proposed T2, if the user confirms), US 12,261,855 B2 and CN 121356815 A as the closest patents by method, and BAG-HRF and Tan et al. from their abstracts (shortlist entries 50–54). If the user rules CN 121012683 A T2, 2.4 needs a sentence that its construction is Jay's.]* *[D37, 16 November 2026: he ruled CN 122339846 A/B and CN 121012683 A T2 and CN 117675308 A T1, so 2.4 treats both T2 patents and gives that sentence (shortlist entries 50 and 56).]* *[D38, 16 November 2026: 2.4 must also treat Zhan et al. 2026, beside Dong et al., from its abstract (shortlist entry 57).]*

---

### Chapter 3 — Methodology and System Design
**Purpose:** the formal core. This is where the contribution is stated precisely enough to be checked.
**Target: 15–18 pages. Status: draftable now — Phase B is closed.**

| Section | Content | Source |
|---|---|---|
| 3.1 | Overall approach and system architecture | `02-prototype-architecture.md`, `02-system-flow.md` |
| 3.2 | Network model — G, zones, conduits, Purdue levels | `formal-problem-definition.md` §1 |
| 3.3 | Asset criticality formulation | `formal-problem-definition.md` §2 |
| 3.4 | Threat model and attack path construction | `threat-attack-model.md` |
| 3.5 | Candidate location derivation — both filters | `formal-problem-definition.md` §4 |
| 3.6 | Objective function and constraints | `formal-problem-definition.md` §5–6 |
| 3.7 | Optimisation methods — greedy, exact, and the submodularity argument | `02-optimization-formulation.md` |
| 3.8 | Baseline methods and rationale | `formal-problem-definition.md` §7 |
| 3.9 | AI role — the decide/explain separation | `02-ai-role.md` |
| 3.10 | Testbed architecture | `testbed-architecture.md` |
| 3.11 | Design decisions and their justification | `00-decisions-log.md` |

**§3.11 is the differentiator.** Rather than presenting choices as inevitable, it presents them as decisions with alternatives that were considered and rejected — including D16, where the originally specified MILP formulation was wrong and was caught by implementing it. Reporting that strengthens the chapter; concealing it would be both dishonest and weaker.

---

### Chapter 4 — Implementation
**Purpose:** demonstrate that the design was realised, and describe how.
**Target: 12–15 pages. Status: writable in parallel with the remaining build.**

| Section | Content | Source |
|---|---|---|
| 4.1 | Technology stack and rationale | `01-original-brief.md` §8 |
| 4.2 | Data model and schema | `02-data-model.md` |
| 4.3 | Graph model implementation | `src/graph_model/` |
| 4.4 | Optimiser implementation — all five methods, incl. distorted greedy (D23) | `src/optimizer/` |
| 4.5 | API layer and contract | `src/api/main.py` |
| 4.6 | User interface — three screens | `src/frontend/` *[D46: all three are built; Screen 2 is D46.] [D55: a fourth, Plant input.]* |
| 4.7 | Explanation layer | `02-ai-role.md` — pending build *[D44: built (D42); its counted run and ratings are D44, with the result in `03-evaluation-methodology.md` §6.]* |
| 4.8 | Plausibility-scoring assist | `02-ai-role.md`; `notebooks/plausibility_scoring.ipynb` — written in D26, not yet run *[D44: run once, on 24 October 2026 (D31).]* |
| 4.9 | Testbed deployment | Pending build |
| 4.10 | Verification and issues encountered | `00-decisions-log.md` D14–D19 |
| 4.11 | Plant data input *(added by D55)* | `04-plant-data-input.md`; draft text in `05-thesis-plant-input.md` |

**§4.10 is worth writing deliberately.** Three substantive problems surfaced only when the specification was built against: the unseeded graph, the incorrect MILP proxy, and the behaviour of the earliness term as a mean. These constitute a real argument for incremental verification, and they are the kind of content that distinguishes an implementation chapter from a manual.

---

### Chapter 5 — Results and Analysis
**Purpose:** answer the research questions with evidence.
**Target: 12–15 pages. Status: blocked on Phase D.**

| Section | Content |
|---|---|
| 5.1 | Experimental setup — testbed, paths, candidates, budget range |
| 5.2 | Evaluation metrics and their definitions |
| 5.3 | Comparative results across all five methods, on the declared grid (D24) |
| 5.4 | Weight sensitivity sweep |
| 5.5 | Optimality gap — greedy against the exact solver (what it may show is fixed by D25's claim rule) |
| 5.6 | Explanation layer assessment |
| 5.7 | Discussion — what the results do and do not support |
| 5.8 | Threats to validity |

**Two things to settle before writing.** First, the primary research question asks whether the proposed method achieves higher coverage and criticality protection than the baselines. Current output shows it winning on the composite objective while covering fewer paths, because the objective charges for risk and cost that the baselines ignore. Either the question is rephrased to ask about the objective-defined tradeoff, or the normalisation issues in the risk and criticality terms are resolved first. Second, §5.8 must exist. A results chapter without a threats-to-validity section invites the examiner to supply one.

> *Updated by D25.*
> - **The first point is overtaken.** D20 rephrased §8 and fixed the normalisation. D25 then fixed the Risk/Cost divisor at K = 4 instead of the budget.
> - **§5.3 and §5.5 are bounded by D25's claim rule.** If every attack path meets exactly one candidate, the optimality gap shows only that the implementation is correct, not that the search is good. Whether that still holds is settled by A32. The evaluation criterion beyond F is A12's.

> *D48, 29 November 2026: stale. Chapter 5 is no longer blocked: Phase D ran once (D41), and its secondary question was answered in D44. The section plan above predates A12 and leaves out the pre-registered evaluation. The thesis chat replans the chapter around:*
> - *hidden paths (H1), the attack simulation (H2) and the coverage-only comparator (H3), all mixed;*
> - *the post-run checks of F;*
> - *the counted explanations;*
> - *threats to validity, including those measured after the run.*
>
> *The F-based grid and sweep become secondary counts. Sources: `03-phase-d-results.md` and `03-independent-analysis.md`.*
>
> *D49, the user's decision: the threats-to-validity section reports every post-hoc number in `03-independent-analysis.md`, each labelled post hoc. None is presented as a corrected result. T6 comes first: H2's success at B = 2 holds against Phase D's centrality only. The random comparator is reported with greedy's rank among all random placements, beside its average (T1).*

---

### Chapter 6 — Conclusion and Future Work
**Purpose:** state what was achieved, honestly, and what follows.
**Target: 5–6 pages.**

| Section | Content |
|---|---|
| 6.1 | Summary of contributions |
| 6.2 | Answers to the research questions, stated plainly |
| 6.3 | Limitations |
| 6.4 | Future work |

**§6.4 has substantial material already** — `04-deployment-requirements.md` §7 lists six open problems: exact-solver scalability, topology drift, validation methodology, criticality elicitation at scale, quantitative detectability measurement, and safety analysis of decoys on live control segments. Naming these precisely is stronger than a vague gesture at "further research."

---

## 3. Front and back matter

Template-dependent in *format*, but the list is standard:

**Front:** title page · certificate · declaration · acknowledgement · abstract · table of contents · list of figures · list of tables · list of abbreviations.

**Back:** references · appendices.

**Abbreviations list** is worth taking seriously here — this project uses a lot of them (OT, ICS, SCADA, PLC, HMI, RTU, IED, DMZ, SL, FR, MILP, CP-SAT, ATT&CK, LLM). `00-glossary.md` already contains the expansions; the list is an extraction task, not a writing task.

**Suggested appendices:**

| Appendix | Content | Source |
|---|---|---|
| A | Full attack path specifications with technique IDs | `threat-attack-model.md` |
| B | Database schema | `data/schema.sql` |
| C | API endpoint reference | `src/api/main.py` |
| D | Plausibility rubric scores per candidate | `data/` seed + review output |
| E | Full sensitivity sweep results | Phase D output |
| F | Glossary | `00-glossary.md` |

*D49, the user's decisions:*
- *Appendix A* lists P as seeded in `data/seed.sql`, which is what F reads, and marks the four steps that carry a tactic but no technique ID: P1 step 3, P2 step 2 and both steps of P3. The threat model's tables number some steps differently (`threat-attack-model.md`, *How this feeds the rest*). The novelty claim says "attack paths built from ATT&CK tactics and techniques" (A28).
- *No appendix plans a code listing.* If one is added, it annotates or omits the stale comments in the frozen files (`03-independent-analysis.md` I7).

---

## 4. File naming and organisation

Per the project's existing convention, one canonical file per chapter:

```
05-ch1-introduction.md
05-ch2-literature-review.md
05-ch3-methodology.md
05-ch4-implementation.md
05-ch5-results.md
05-ch6-conclusion.md
05-front-matter.md
05-appendices.md
```

Same rules as every other document in this project: corrections happen in place, never in a `-v2` copy; each file gets a registry row in `00-project-index.md` when created.

**Assembly happens once, late.** Draft in markdown, convert to the institutional template format at the end. Drafting directly in the template means fighting formatting on every edit, and the template is not available yet in any case.

---

## 5. Writing order and sequencing

Ordered by *readiness*, not by chapter number.

| Order | Chapter | When | Blocked by |
|---|---|---|---|
| 1 | Ch 2 — Literature Review | Now — substantially done via TA-1 | Nothing |
| 2 | Ch 3 — Methodology | Now | Nothing; Phase B is closed |
| 3 | Ch 4 — Implementation, §4.1–4.6 | Now | Nothing; those components are built |
| 4 | Ch 4 — §4.7–4.9 | After the remaining build | Explanation layer, notebook, VMs *[D44: only the VMs remain. The explanation layer (D42, D44) and the notebook (D31) are done.]* |
| 5 | Ch 5 — Results | After Phase D | Full evaluation campaign |
| 6 | Ch 1 — Introduction | Late | Easier once the contributions are settled |
| 7 | Ch 6 — Conclusion | Last | Results |
| 8 | Front matter, appendices, assembly | Last | Template |

**Why the Introduction is written late.** It reads as though it comes first, but a good introduction promises exactly what the thesis delivers. Writing it before the results are known produces either vague promises or promises that have to be walked back.

**Immediate priority order, given weekend hours:**

1. ~~TA-1 submission — 21 September, fixed~~ TA-1 did not take place as scheduled and has not been rescheduled (A14) *(corrected by D28)*
2. Chapter 3 draft — the largest chapter that is fully unblocked
3. ~~Resolve the risk/criticality normalisation question — this blocks Phase D, which blocks Chapter 5~~ Resolved by D20 and D25. Phase D, and so Chapter 5, is now gated on A32, the inputs to settle before the freeze (A35–A38, A40), A12 and A15; see `00-project-phases.md` *(corrected by D28)* *[D44: all of these are done, and Phase D ran once (D41), so Chapter 5 is no longer gated.]*
4. Chapter 4 §4.1–4.6 — while the implementation details are fresh
5. Everything else in readiness order

---

## 6. Template-dependent items — revisit when the template arrives

Isolated here so that only this section needs changing:

- Page size, margins, line spacing, font
- Heading numbering depth and style
- Figure and table caption position and numbering scheme
- Citation style — IEEE numeric is assumed above; confirm
- Reference list format
- Whether chapter-end or thesis-end references are required
- Front matter wording and order, certificate and declaration text
- Page limit, if any — the targets above total roughly 70–90 pages plus appendices
- Whether an abstract keyword list is required
- Plagiarism-check requirements and threshold

---

## 7. Writing conventions to apply throughout

Carried over from the project's own rigor rules, and worth stating once rather than deciding repeatedly:

- **Confidence language is explicit.** Verified, likely and unconfirmed are different claims. Write which one applies.
- **Every claim traces to a source or a result.** If neither exists, it does not go in.
- **Negative findings are reported.** D16's incorrect formulation, the earliness term's behaviour, and any unfavourable comparison in Chapter 5 are all reported as found.
- **The novelty claim is stated at its defensible strength** — sparsely populated with a meaningfully narrower closest occupant, never "nobody has done this." *[D35: several close occupants now, none of them combining all the claim's clauses; see 2.4's note.]*
- **Figures are captioned and referenced in text.** A figure nobody points at is decoration.
- **First use of every acronym is expanded**, in each chapter, not only the first time in the document.

---

## 8. What is missing and needs deciding

Recorded so it does not surface late:

1. **Actual final submission deadline.** The ordering above is relative; converting it to dates requires the real date.
2. ~~**Four incomplete references** flagged in the TA-1 document, including the sole source for weighting operational risk.~~ A8 and A9 completed three of them, [23], [12] and [26], on 6 October 2026, and the full text of [23] does not support weighting operational risk heavily (D28). The fourth is not named anywhere in the repository; check the TA-1 document for it. *(Corrected by D28.)*
3. **The systematic database review** — still the one systematic gap in Chapter 2's methodology. No institutional library is available (A2), so A17 is now a documented sweep of open indexes, and the thesis states that the subscription databases were not swept. Whether that is acceptable is the guide's call. *(Corrected by D28: this said "the institutional database review".)* *[D32, D34: the user decided it on 2 November 2026: a structured search of open indexes, with citation chasing and a patent arm, fixed in `01-search-protocol.md`. The thesis calls it a structured search, not a systematic review.]* *[D36, 15 November 2026: the search and the patent arm have run (`01-search-screening-record.md` §12–§17). One re-run of the OT keywords, which have no power-grid words, is recommended before the freeze (D36 item 6); the limitation text of `01-search-protocol.md` §13 now says so.]* *[D48: D38 made that re-run; only A17's update re-run within a month of submission remains.]*
4. ~~**Whether Chapter 5 can be written at all** under the current objective formulation, per the note in §2 above. This is the highest-priority technical decision outstanding.~~ Overtaken: D20 and D25 resolved the formulation question. Chapter 5 now waits on the gates in §5's priority list. *(Corrected by D28.)*
