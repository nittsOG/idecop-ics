# Decisions Log

Chronological record of significant decisions and why they were made. Appended to, not rewritten — a superseded decision gets marked superseded in place, with a pointer to what replaced it, so the history stays visible. This is the file to check before re-litigating something already settled, and the file to cite when the thesis methodology chapter needs to justify a choice.

---

**D1 — Optimization method: greedy (primary), MILP (validation), GA (reserve)**
Placement is proven NP-hard even on static graphs (source #14/15). A separate result (source #236) proves a comparable decoy-placement objective is submodular in structured cases, giving greedy a real (1−1/e) approximation guarantee — check whether this project's own objective satisfies the same property before claiming the guarantee. MILP is tractable and exact at the ~20-node testbed scale, used to report an optimality gap. Genetic algorithms have precedent in this literature but aren't the primary method.
*[D28: the guarantee sentence is superseded. D20 found F(x) submodular but not monotone, so plain greedy carries no approximation guarantee, and D23 attached the (1−1/e) bound to Distorted Greedy (#353). #236's result concerns its own objective. D20 recorded this, but this entry carried no pointer until D28.]*
*Status: confirmed. Reference: `research-synthesis-implementation.md`, `formal-problem-definition.md` §7.*

**D2 — Criticality scoring: combine two independent methods, not one**
IEC 62443 SL vectors (source #267, standards-grounded) multiplied by a network-centrality-and-operational-damage factor (source #282, graph-grounded). Neither alone was judged sufficient; citing both and explaining what each captures is stronger than picking one.
*[D28: "multiplied by" never described the formula as specified or built. Since the first commit Crit(v) has added SL to a product of centrality and damage, w₁·SL(v) + w₂·Central(v)·Damage(v), and D20 added w₃·ConduitSL(v). Nor is that product #282's pattern: the granted patent (#325, read in full on 6 October 2026) adds its three factors, C(i) = α·l(i) + β·c(i) + γ·d(i), and its centrality is a degree-and-strength measure over traffic shares, not betweenness. Whether Crit(v) should take the additive form is A40, undecided.]*
*Status: confirmed. Reference: `formal-problem-definition.md` §2.*

**D3 — Candidate locations are filtered, not the full asset list**
Two filters applied in sequence: a four-criterion plausibility rubric adapted from source #53 (can a decoy exist here / would an attacker reach it / does it yield signal / is it a reliable malice indicator), then a detectability check (sources #262, #263) excluding or down-weighting positions that are trivially fingerprintable. Demonstrated concretely in `testbed-architecture.md` — the OT Firewall fails the plausibility filter; OT-DMZ-zone candidates pass but get risk-adjusted downward for detectability.
*[D25: the seeded candidate set was not produced by these filters. Three of its five members (Historian, HMI, PLC-02) have no criterion scores, three assets on attack paths (Engineering WS, PLC-01, PLC-03) were never assessed, and the seed departs from the worked example cited here. The three confirmed rows are transcriptions from demo data, and the DMZ Jump Host's confirmed scores fail the only implemented Filter 1 rule. Re-deriving the set by these filters is A32, before Phase D.]*
*[D26: "source #53" above should read #40. #53 is an unrelated IEC 62443 paper. §4 now states how the four scores combine, and the seed no longer pre-judges the set.]*
*Status: confirmed. Reference: `formal-problem-definition.md` §4, `testbed-architecture.md`.*

**D4 — Baseline is betweenness centrality specifically, named as such**
Betweenness is the most common choice in comparable literature (source #1 finding). A recent role-aware centrality critique exists (source #237) arguing standard measures miss source/intermediate/target structure in lateral movement — cited explicitly as a known limitation rather than either ignored or independently re-implemented.
*Status: confirmed. Reference: `formal-problem-definition.md` §7.*

**D5 — Operational risk gets weighted heavily, justified by sensitivity sweep**
An ablation study (source #250) found removing a false-positive-control term cost 51.4% of a comparable system's performance — real evidence this term matters more than a default low weight would suggest. Weight justification method: parametric sensitivity sweep (source #272, the field's standard practice), not formal expert elicitation, which has no precedent in this literature.
*[D28: the first sentence is withdrawn, and with it the case for weighting operational risk heavily. Read in full on 6 October 2026, #250 gives its false-positive penalty a weight of 0.06, and that penalty concerns deception actions applied to benign traffic. Its ablation shows the term matters when present, not that it should weigh heavily. Separately, the link to δ lapsed at D20: this entry was written when §5 defined Risk as legitimate traffic interacting with decoys, but the code always summed each decoy's detectability, and since D20 aligned the definition with the code, #250's term corresponds to Filter 1's malice fidelity instead. The second sentence stands and is now the whole justification. Nothing in the objective changes: the default δ has always been 1, equal to α, β and γ.]*
*Status: confirmed in part: the sensitivity-sweep method stands, and the heavy weighting is withdrawn (D28). Reference: `formal-problem-definition.md` §5.*

**D6 — AI layer: deterministic optimizer decides, LLM only explains**
Matches the original project brief's own AI philosophy (section 9). Now has direct architectural precedent: sources #244 and #255 (i-EXAM/SPEAR) do the same decide/explain split for general network hardening; source #257 bridges that same planning formalism to IT-to-OT attack-path discovery specifically.
*Status: confirmed. Reference: `formal-problem-definition.md` §8, `testbed-architecture.md`.*

**D7 — Novelty claim, precise wording**
"No published work performs formal, quantitative deception-placement optimization across a multi-zone OT/ICS architecture using IEC 62443 zone/conduit structure and asset criticality as first-class inputs to a composite objective, validated against baselines." Devika Jay (2023) is the closest prior work but solves a structurally different problem — resource allocation under a guaranteed-full-observability requirement on one VLAN's message graph, using GOOSE-protocol-specific physics — not budget-constrained, multi-metric site selection across a multi-zone architecture. Confirmed against her full text, not just the abstract (source #312).
*Status: confirmed, and strengthened by the full-text read. Reference: `research-synthesis-implementation.md`, sources.md #305 & #312.*
*Note added 29 September 2026 — tested again after this entry.* Iteration 13 found a granted Acalvio patent disclosing a placement method (US 9,853,999, `sources.md` #347). A granted patent is published work, so "published" no longer does the distinguishing; `03-commercial-prior-art-analysis.md` §4 concludes the claim survives on a method-level distinction — the patent decides *how many* decoys go into the densest or most-attacked subnet, with no objective function, budget constraint, zone/conduit structure or baseline validation. No decisions-log entry had recorded that verdict until this note. Final wording is A28, pending.
*[D28: the note above is incomplete. The granted claims were read on 6 October 2026 (A29, #347). Besides the count, dependent claim 6 deploys the decoys "on or near the central node", so the patent combines a count rule with one central-node rule. The method-level distinction holds, since nothing in it maximises a stated objective over positions under a budget. This project's centrality baseline is the nearest analogue of the patented rule.]* *[D47: the working wording is A28's, adopted on 29 November 2026; it is final after A17's update re-run.]*

**D8 — Testbed scope: 7 physical VMs, 4 modeled-only graph nodes**
Kept the physical build close to the original brief's own skeleton (Kali, pfSense, DMZ host, Engineering WS, HMI, 2×PLC) rather than expanding it — the research process found no reason the original scope was wrong. Added a historian, second engineering workstation, a third PLC modeled as an IEC-104 RTU, and a redundant conduit as graph-only nodes, specifically so the optimizer has real tradeoffs to make rather than a single linear chain.
*Status: confirmed. Reference: `testbed-architecture.md`.*

**D9 — Stopped broad research iteration after iteration 10**
Pattern across ten iterations showed diminishing returns from general searching, punctuated by real finds only from genuinely new angles (a sector pivot, a specific paper's follow-up). Given weekend-hours constraints, further research is now targeted (closing named gaps as they arise) rather than open-ended.
*Status: confirmed. Reference: iteration-10-findings.md, this conversation's own discussion.*

**D10 — Water/manufacturing sector check: run, mostly resolved, one item still open**
Closed the single biggest named risk to the novelty claim (per D7 and the synthesis document's "what could still change this picture"). Water sector strengthens the novelty claim — its cybersecurity guidance doesn't yet discuss deception technology as a category, a less mature ecosystem than electric utility's. Manufacturing surfaced a real candidate (Shahin, Maghanaki, Chen 2026, `sources.md` #315) that looks like a general analytical framework rather than an OT-topology-structured placement system — but that conclusion rests on abstract evidence only, the same level that turned out to be misleading for the Jay paper before its full text was read.
*Status: mostly confirmed, one sub-item open — get the full text of source #315 before section 14 states the manufacturing comparison as settled. Reference: `sources.md` "Targeted Sector Check," `research-synthesis-implementation.md`.*
*[D28: the sub-item is closed. #315 was read in full on 6 October 2026 (A4): a Stackelberg game on decoy quality against quantity, choosing decoy types greedily, with no network topology, zones or set of positions. It is not a placement competitor.]*

**D11 — AI role: unstructured-OT-documentation interpretation cut from scope**
The original brief (§9) named this as a *possible* AI use, not a committed one. Nothing in the current pipeline produces or consumes unstructured OT documentation — no component reads it, nothing downstream expects it. Adding it now would mean inventing a use case to justify a capability, which the brief's own working principle (§16) explicitly warns against. Cut, not deferred silently.
*Status: confirmed. Reference: `02-ai-role.md` §1.*

**D12 — AI role expanded: plausibility-scoring assist added, interactive Q&A deferred**
Weighed three directions for giving AI a more substantial role than a single post-run explanation: (a) an interactive Q&A layer over completed runs, (b) AI-assisted first-pass scoring of formal-problem-definition.md §4's plausibility rubric with human confirmation, (c) replacing the optimizer itself with an AI-driven decision — rejected outright, since it would move the project out of the specific novelty gap ten research iterations found and into the crowded RL/game-theoretic placement literature, and would require an entirely different, much less certain evaluation methodology this late in the specification. Between (a) and (b): (b) chosen. Lower implementation cost, lower guardrail risk (single-shot per-asset scoring vs. open-ended multi-turn conversation), and it strengthens a real, currently-manual step already in the formal spec rather than adding a new demo-facing feature. Runs on Google Colab (Qwen3 14B) rather than local Ollama, since it's a disconnected one-time batch step, not part of the live system — see D6's local/no-paid-API constraint, which this doesn't violate since Colab's free tier is being used for a step that doesn't touch OT topology data at deployment time, only during offline testbed setup.
*[D26: the route stands, an AI first pass with a human reviewing every card, with safeguards against anchoring. D26 also corrects one claim in its documentation: a free Colab T4 cannot run Qwen3 14B unquantised. It needs 4-bit weights.]*
*[D56: for plants, the assist is called on demand by the running system, through a model profile the user chooses (local, free or paid), not on Colab. The testbed's record above is unchanged.]*
*Status: confirmed. Reference: `02-ai-role.md` Part B, `02-data-model.md`'s `candidate_locations` table, `formal-problem-definition.md` §4.*

**D13 — Three UI screens, not one; single write-path through the API**
The interface walkthrough left open how many distinct screens the prototype actually needs. Resolved as three, because they serve different moments (live demo, evaluation-data generation, one-time setup), not different views of the same data: a single-run dashboard, a sensitivity-sweep comparison view, and a plausibility-review screen. Build order given weekend hours: review screen first (nothing else works without confirmed candidates), dashboard second (most demo value, most already specified), comparison view last (simplest to build, only meaningful once Phase D generates multiple runs). Separately: only the `/api` module has database write access — `graph_model` and `optimizer` are libraries it calls, not independent services — keeping every write auditable at one layer, consistent with how AI-component writes are already gated in D12.
*[D26: the principle holds for the running system, but four offline setup steps also write to the database:*
*- the notebook import (`ai_*` columns only, as `02-prototype-architecture.md` §4 specified in Phase B);*
*- `scripts/review_io.py restore`, which replays a committed review through the API's rules;*
*- the legacy SQL, which reproduces historical numbers and which the loader refuses without `--legacy-d25`;*
*- `graph_model`'s `write_computed_scores`, when run as a script.]*
*Status: confirmed. Reference: `02-prototype-architecture.md` §1, §3.*

**D14 — Phase C started: Screen 3 built and tested, one spec gap found and fixed in the process**
Built and verified the actual SQLite database, FastAPI backend, and React frontend for the plausibility-review screen — not just specified, actually run: database queried, API hit with real requests including validation-error and not-found cases, frontend built to a clean production bundle. In the process, found that `02-data-model.md`'s seed data never populated `edges` or `conduits`, leaving the graph with zero connectivity — fixed by deriving real edges from `testbed-architecture.md`'s topology and the two attack paths with specified traversals, fed back into the canonical document rather than only patched locally. This is the kind of gap that only surfaces when a spec actually gets built against, which is itself worth noting as a reason to keep building incrementally rather than writing all remaining code before testing any of it.
*Status: confirmed. Reference: `phase-c-screen-3.zip`, `02-data-model.md` (edges/conduits section).*

**D15 — graph_model and three of four optimizer methods built, run, and a real methodology gap found — open, not yet resolved**
Built and ran greedy, random (30 trials), and centrality against the real 11-node graph (now with real edges, per D14) and the real 5-candidate subset of `L`. Confirmed greedy's early-stopping and risk-sensitivity behave as specified — it declined a second placement at DMZ Jump Host specifically because that location's detectability_risk outweighed its coverage gain, which is D5's "weight risk heavily" decision visibly doing something, not just being stated. Also surfaced a genuine gap: Engineering WS-2 is a valid, confirmed candidate location, but no attack path in `threat-attack-model.md` actually routes through it — only the primary Engineering WS appears in P1's steps — so it currently contributes zero coverage value despite testbed-architecture.md's stated reason for including it ("gives the optimizer an actual choice" between workstations). Two ways to resolve this: add branching to the threat model so a path could plausibly route through either workstation, or reframe this asset's documented purpose as topological search-space richness rather than attack-path coverage specifically. Not resolved yet — needs a call before Phase D locks in the final threat model, not urgent enough to block continued building.
*[D28: "D5's 'weight risk heavily' decision" is withdrawn with D5's evidence. What this entry observed was the operational-risk term at the default δ = 1, not a heavy weighting.]*
*Status: open. Reference: `phase-c-build.zip` README, `scripts/run_comparison.py`'s actual output.*

**D16 — MILP's "unnormalized Early proxy" (documented in 02-optimization-formulation.md §3, Option 2) was wrong, found by implementing and testing it**
Building the MILP validator using the originally-recommended Option 2 produced a placement that scored *worse* on the true, normalized F(x) than greedy's result — logically impossible for an exact validator whose entire purpose is confirming greedy's optimality gap. Root cause: an unnormalized sum of per-path early-detection contributions rewards covering more paths over covering fewer paths earlier, which the true (normalized) Early(x) does not — so the proxy and the real objective can rank placements differently, and the solver correctly optimizes the wrong thing. Fixed by switching to Option 1 (enumerate coverage count k = 0..|P|, fix the denominator per solve, keep the best true F(x) across all k) — tractable here since |P|=3 means only 4 solver calls, each still sub-second. Re-tested against greedy across four risk-weight configurations after the fix; the two methods matched exactly in every case on this testbed's scale, which is expected for a small instance and not itself evidence the guarantee from D1 holds in general. `02-optimization-formulation.md` §3 corrected to document Option 1 as the actual recommendation, with the Option 2 failure kept in the text rather than quietly removed, since it's a real, useful cautionary finding for the methodology chapter.
*Status: confirmed, fixed. Reference: `02-optimization-formulation.md` §3, `phase-c-build.zip`, `src/optimizer/milp.py`.*

**D17 — /optimize, /runs, /runs/{id} wired and tested; random baseline's API-stored result is one trial, not the 30-trial mean**
Connected graph_model and all four optimizer methods to the live FastAPI app, verified with real HTTP calls: all four methods run and write correctly, GET /runs and /runs/{id} return correct stored data matching the standalone script's results exactly, and bad-method/zero-budget/unknown-run all correctly return 422/404. One design nuance worth remembering for Phase D: `/optimize` with `method=random` still runs the full 30-trial sweep internally (per §4), but only stores the single best-scoring trial as that call's `placement_runs` row, since a stored run needs one concrete placement, not a distribution. The mean/std across all 30 trials is available by calling `random_baseline()` directly, not by reading a single stored run — Phase D's evaluation should use the direct function for the statistical comparison, and treat any one `/optimize(random)` call as illustrative, not the baseline's true average performance.
*Status: confirmed. Reference: `phase-c-build.zip`, `src/api/main.py`.*

**D18 — Prototype named iDECOP-ICS; thesis title unchanged**
The artifact needed a name distinct from the thesis title ("AI-Assisted Deception Placement Optimization for Industrial Control Systems"), for the repository, the FastAPI application, the UI header, and the Implementation chapter's shorthand. Chosen: **iDECOP-ICS** — *intelligent Deception Planning and Placement Optimization for Industrial Control Systems* (IEC 62443 zone-aware, with explainable AI). Repo `idecop-ics`. The letters carry AI (the `i`), deception, optimization, and planning; the expansion carries the zone/conduit grounding and the domain. The lowercase `i` is deliberate — it visually breaks the string `IDEC`, which in an OT context reads as IDEC Corporation, a Japanese PLC/HMI manufacturer. Styling rule: never begin a sentence with the name (write "The iDECOP-ICS prototype selects…"), since some style guides reject sentence-initial lowercase and Word will autocapitalize it. If a submission style guide forbids it outright, all-caps IDECOP-ICS is the accepted fallback.

Selection criteria, applied in order: (1) foreground placement/optimization rather than deception generation — the brief's §4 boundary exists to prevent the "another honeypot" misreading, and the name is the first thing an examiner parses; (2) the expansion must literally state the contribution; (3) a coined term rather than a common English word, so it is searchable and unambiguous in prose; (4) no collision with existing tooling, checked rather than assumed.

Candidates rejected, and why — recorded because the reasons are not reconstructable later: DECIDE, CONDUIT (common English words; CONDUIT additionally collides with the standard's own vocabulary, producing ambiguous prose); DePOT (the "POT" reading invites the honeypot association the boundary rejects); OPTIDEC (registered French trademark); ZONDEX (**live collision** — zondex.io is an active attack-surface-scanning security product, and Zondex Engineering manufactures industrial valves for oil, gas, mining, energy, and water plants — both inside this project's own domains); ZONDEC (Zondec 50 Injection, a pharmaceutical brand sold in India — would be the first search result domestically); ZODEX (zodex.dev, an AI coding IDE); DECOPLAN (design studios, a roofing manufacturer, a registered Westag product, a GitHub repo); DECIZONE (US SaaS and a Pune IT firm); DecoyPlan (too close to DecoyPlanner). A Sanskrit-themed name was considered and dropped: VYUHA — semantically the best fit available, meaning a strategic battle formation — is taken three times in Indian cybersecurity specifically (Vyuha Labs of the Telangana Cyber Security Bureau with IIIT Hyderabad; VYUH CISO Dashboard; Asta-Vyuha). The general finding is worth keeping: Sanskrit naming is heavily worked ground in Indian security branding, so collision risk in that theme is higher than for an invented acronym, not lower.

Suffix choice: `-ICS` over `-OT` and over `-CIS`. `-CIS` was rejected outright — in security, CIS means the Center for Internet Security (CIS Controls, CIS Benchmarks), so the name would imply compliance tooling, the territory §4 excludes. `-OT` is arguably more accurate about the search space, since the DMZ jump host, historian, and engineering workstations sit above Purdue level 2 and are candidate decoy sites — but the thesis title, the primary research question, and the novelty claim all say Industrial Control Systems, and an artifact name that disagrees with them makes a reader stop to check whether scope shifted between the research question and the implementation. The OT accuracy is carried in the expansion instead.

Accepted known risk: the `IDEC` proximity described above. Judged minor and mitigated by the lowercase `i` plus expanding the acronym on first use in each chapter — recorded here as accepted with eyes open, not overlooked.
*Status: confirmed; uniqueness checked on every channel reachable from this environment, all clear, including a second pass on the bare stem `IDECOP` (not just the hyphenated form) per D18's own follow-up — same two unrelated firms (Colombian metalworking, Dominican cooperative institute), nothing software/security/OT. GitHub, PyPI, npm: unregistered. IEEE Xplore: checked via NFSU access — no results. Still open and manual: Google Scholar, Indian/US trademark registries. Rename pass across the codebase completed in D19.*
*[D28: the IEEE Xplore check is withdrawn. It is recorded as made "via NFSU access", but the NFSU library is not available to the user (A2), and IEEE Xplore is not reachable from Claude's environment (A33). It is therefore treated as not made: IEEE Xplore is unchecked for the name, alongside Google Scholar and the trademark registries. A42 now tracks those checks.]*

**D19 — D15 resolved: P3 rerouted through Engineering WS-2, not left disjunctive; re-run confirms the structural fix, and surfaces a genuine property of Early(x) worth keeping for the results chapter**
Weighed three options. (A) Split P1 into two paths, one per workstation — rejected: `|P|` goes 3→4, the Stuxnet scenario is then represented twice, and CritProt double-counts one PLC target relative to P2/P3, a distortion an examiner could reasonably challenge. (B) Reframe Engineering WS-2's documented purpose as search-space richness rather than coverage — honest and zero-cost, but weaker than testbed-architecture.md's existing claim, and left as fallback only. (C) — **chosen** — resolve `threat-attack-model.md` P3 step 2's existing disjunction ("Engineering WS or HMI," never actually settled) toward WS-2 specifically. Keeps `|P|=3`, fixes a pre-existing ambiguity the spec needed to settle anyway independent of D15, and is realistic: a reconnaissance-stage scan plausibly lands on whichever workstation is discoverable, not necessarily the primary one.

Implemented and re-run, not just decided on paper: `threat-attack-model.md` and `seed.sql` updated (P3 step 2 → Engineering WS-2, replacing an unexamined default of HMI that the code had picked without real justification when first written); `demo_ai_suggestions.sql`'s stored AI reasoning for WS-2 corrected too, since it previously cited "P1 routes through the engineering workflow" — never actually true, WS-2 has no P1 involvement — now correctly cites its real P3 role.

Re-running all four methods surfaced something worth keeping, not a problem to hide: under the default weights, greedy now picks **DMZ Jump Host alone**, not WS-2 or HMI, at every budget from 1 to 3. Reason, confirmed by hand-computation: `Early(x)` is a *mean over intercepted paths*, and both WS-2 (P3, step 2 of 2) and HMI (P1, step 5 of 5) intercept at the latest possible stage — adding either after DMZ Jump Host's excellent early catch (step 1 of 4 on P2) *drags the average down*, so the coverage gain doesn't clear the combined cost, risk, and early-detection penalty. Confirmed this isn't WS-2 still being structurally excluded: with coverage weighted higher (α=3 instead of 1), the optimizer selects **all three** (DMZ Jump Host, Engineering WS-2, HMI), reaching full coverage. The fix achieves exactly what it needed to — WS-2 is no longer *impossible* to select — without forcing it to be selected under every weighting, which isn't what a correct optimizer should do anyway. Worth a sentence in the results chapter: this is a real, interpretable illustration of the coverage/early-detection tradeoff the sensitivity sweep in `formal-problem-definition.md` §5 exists to explore, found by re-running the model, not asserted from the formula alone.
*Status: confirmed, fixed, re-verified. Reference: `threat-attack-model.md` P3, `phase-c-build.zip`'s `seed.sql`/`demo_ai_suggestions.sql`.*

**D20 — Objective function corrected: Early's denominator, Risk and CritProt normalisation, conduits made numeric. Verified by exhaustive enumeration, not argued.**
Four changes, made together because all four are normalisation defects in the same function and fixing them separately would have meant three re-runs.

*(1) `Early(x)` denominator changed from |intercepted| to |P|.* As a mean over intercepted paths it is **non-monotone** — adding a late-intercepting decoy lowers it, which D19 observed empirically without recognising the structural cause. Confirmed by enumerating all 32 subsets of `L` (`scripts/structure_check.py`): 16 monotonicity and 18 submodularity violations. With a fixed |P| denominator: zero of each. Mean interception stage survives as a *reported* statistic — it is the interpretable number for the results chapter — it just stops being what the solver maximises. **Note the connection to D16:** the fixed denominator is what D16's rejected "Option 2" was approximating. Option 2 was correctly rejected *at the time*, because it did not match the then-current mean-normalised definition. Changing the definition removes the mismatch, and with it the need for D16's k-enumeration workaround — `solve_milp` is now a single exact solve.

*(2) `Risk(x)` divided by B, and its definition reworded.* §5 called it a probability while the code summed per-decoy values, unbounded above. Sum/B bounds it to [0,1] and **keeps it modular**, which is the load-bearing property: the semantically nicer union form 1 − ∏(1 − r_l) is a genuine probability but is submodular, and subtracting a submodular function would destroy the submodularity this fix exists to restore. The spec now says "normalised detectability exposure", not "probability". *[Divisor superseded by D25: Risk and Cost are now divided by the fixed constant K = 4. Dividing by B made the same decoy worth a different amount at different budgets, a side effect this entry did not record. Modularity, the load-bearing property, is unchanged.]*

*(3) `CritProt(x)` denominator changed to the criticality of path targets.* Normalising against every asset in the graph capped the term near 0.30 at full coverage, making γ=1 behave as γ≈0.3. The sensitivity sweep would have swept a distorted axis.

*(4) `ConduitSL(v)` added to `Crit(v)` (resolves A22).* The novelty claim names zone **and conduit** structure as first-class inputs; conduits were stored and diagrammed but entered no computation, so that clause was false as built. A conduit now takes the higher SL of the two zones it joins (rule from source #330), and an asset inherits the highest SL among conduits incident to its zone. Modular in x, so submodularity is unaffected — re-verified after the change. **This supersedes the option (b) recommendation made in `iteration-11-findings.md` §4:** (b) would have put conduits into the candidate filter, which shapes `L`, not `F(x)` — it would not have made the claim true. Option (a) does.

**Structural result, stated precisely.** Before: F(x) neither monotone nor submodular; **no greedy guarantee of any kind was available**, contradicting D1 as written. After: F(x) **submodular but still non-monotone** — necessarily so, since Risk and Cost are subtracted. The classical (1−1/e) bound needs monotone submodularity, so it still does not apply directly to F(x). §7 now records the two honest routes (cite the regularised g − ℓ result, or move risk from penalty to constraint) and forbids claiming a guarantee until the primary source is verified (A27). D1's wording is superseded on this point.

**Effect on results — reported because concealing it would be worse.** Under the old objective, greedy selected DMZ Jump Host alone (Coverage 0.33) while the centrality baseline reached 0.67, so the primary research question was unanswerable in the affirmative. Under the corrected objective, greedy reaches **Coverage 1.00 at B=3**, and across 20 budget/weight configurations beats centrality in 17 and ties in 3, never losing. **This is exactly the pattern a sceptical examiner is trained to distrust** — objective changed, result improved. The defence, recorded here before the evaluation campaign rather than after: every change is an independently verified structural defect, all four were found by structural testing rather than by hunting for a cause after seeing unwelcome results, and the results chapter will report under **both** objectives. The primary research question was also rephrased (§8) rather than merely being made answerable — if it is only ever answerable after an objective change, it was too narrow to begin with.

**Two honest observations from the re-run.** At B=2 under default weights, greedy, MILP and centrality all select the same pair and score identically — on a five-candidate instance a topology heuristic can coincide with the optimum, and that must be reported, not hidden behind a more favourable budget. Conversely at δ=3, B=1 greedy places **nothing** (F=0) where centrality places a decoy and scores −1.239: the proposed method knows when not to act, which a top-B ranking structurally cannot. *[Superseded by D25: that decline was produced by dividing Risk and Cost by B. With a budget-independent divisor greedy places a decoy in that cell.]* Centrality also spends spare budget on the Historian, an asset on no attack path — pure cost and risk for zero coverage, and a clean illustration of why topology-only ranking fails here.
*Status: confirmed, implemented, re-verified. Reference: `scripts/structure_check.py`, `docs/03-honest-review.md`, `formal-problem-definition.md` §2/§5/§7/§8.*

**D21 — P4 added to the attack path set, before the evaluation campaign. First attempt failed; recorded rather than tidied away.**
`|P|` goes 3 → 4. Motivated by A13: two confirmed candidates — Historian and PLC-02 — appeared on no path at all, so no method could ever select them. They contributed cost and detectability risk with zero possible coverage gain, and the four-value coverage granularity (0, ⅓, ⅔, 1) was coarse.

**Grounding.** Dragonfly / Dragonfly 2.0, an intelligence-gathering campaign against ICS operators. `T0811 Data from Information Repositories` verified directly at attack.mitre.org/techniques/T0811/: Collection tactic, Dragonfly 2.0 listed as a procedure example, and — decisively — its **Targeted Assets list names A0006 Data Historian explicitly**. *[D34: Dragonfly 2.0 is not a procedure example on the T0811 page, at v17.1 or live; Duqu is the only one. The targeted-asset claim stands (#350's update).]* `T0862 Supply Chain Compromise` verified against MITRE-authored ATT&CK for ICS material as Dragonfly's documented initial-access vector (trojanised vendor software).

**The first attempt did not work, and the sequence matters.** P4 was first drafted entering at the DMZ Jump Host, mirroring P2's perimeter entry. Re-running showed the Historian *still* unselectable: a decoy at the jump host intercepts P4 at step 1, leaving the Historian redundant. The path was redrafted to enter at the Engineering Workstation via supply-chain compromise.

**That redraft is defensible on its own terms, and the reasoning must be stated in that order rather than reversed.** Supply-chain compromise is Dragonfly's *documented* initial access; perimeter intrusion is not. So the second version is the historically accurate one and the first was the weaker reconstruction — the structural benefit is a consequence of getting the history right, not the reason for the change. Recording it this way because the alternative reading — "the path was adjusted until the desired asset became selectable" — is available to a sceptical examiner, and pre-empting it honestly is stronger than hoping it goes unnoticed. **Both versions were built and run before any evaluation campaign; nothing here was changed after seeing evaluation results.**

**Effect, measured across 20 budget/weight configurations.** The Historian is now selected in **16 of 20** — it has become a genuine competitor rather than dead weight. Coverage now moves in quarters rather than thirds. Greedy beats or ties the centrality baseline in all 20 and loses none; the ties concentrate at B=3 and B=4, where the small candidate set saturates and both methods reach the same placement. At B=1 under δ=3 greedy still places nothing while centrality scores −1.473, which remains the clearest single illustration of the operational-risk term doing work. *[Superseded by D25: the decline came from dividing Risk and Cost by B, not from the risk term alone.]*

**PLC-02 is not fixed, and is not being fixed.** It remains on no path. Documented in `testbed-architecture.md` as search-space richness — a plausible decoy site the optimiser must evaluate and correctly reject. Manufacturing a fifth path solely to make it selectable would be fitting the threat model to the search space rather than to documented adversary behaviour, which is the error this entry exists to avoid. *[D26: under §4's path rule an off-path asset scores No on Interaction, so PLC-02 cannot pass Filter 1 and leaves the candidate set. The search-space-richness position stands only as history.]*

**Freeze status.** Attack paths are now final for Phase D unless a documented defect emerges. *[D27: one did. The Backup Control Switch's stated purpose, the two-route test, was never modelled, and ATT&CK for ICS treats switches as targets. P5 was added.]* *[D28: a second, smaller one: P1 step 5 gave T0832 the wrong tactic. It is Impact (#387).]* Remaining unfrozen input: the detectability values in `candidate_locations`, still hand-assigned (A23).
*Status: confirmed, implemented, re-verified. Reference: `threat-attack-model.md` P4, `data/seed.sql`, `testbed-architecture.md` verification table.*

**D22 — Filter 2 detectability values derived by a stated rubric, not judgement. The change made the headline result worse, and it stays.**
Closes A23. `detectability_risk` in `candidate_locations` was previously assigned by judgement — plausible numbers with no procedure behind them, so unreproducible and uncheckable. Replaced with a three-factor rubric: **risk = 0.4·Exposure + 0.3·ProbingDepth + 0.3·ArtifactSurface**, each factor traceable to logged evidence. Full derivation, per-candidate scoring and limitations: `02-detectability-rubric.md`.

**The ranking reverses, which is the substantive finding.** Under judgement the DMZ Jump Host was riskiest (0.70) because it sits in the most scanned zone. Under the rubric it is the *least* risky exposed candidate (0.54) and the Historian becomes the riskiest (0.30 → 0.78). Reason: exposure alone does not determine detection. A minimal jump host is heavily scanned but easy to emulate — almost nothing for a decoy to get wrong. A historian is heavily scanned, *and* a deliberate objective for a collection-motivated adversary who will interrogate it properly, *and* hard to fake, since a process historian with no plausible history is obvious immediately. **The hand-assigned values over-weighted exposure and ignored probing depth and artifact surface entirely.**

**Effect on results — worse for the proposed method, reported rather than reverted.** Across the same 20 budget/weight configurations, greedy's record against the centrality baseline moved from **10 wins / 10 ties** to **5 wins / 15 ties**. Still zero losses. The rubric raised risk on the Historian, HMI and PLC-02 relative to the jump host, flattening the differences between candidates and making the greedy ordering coincide with the centrality ordering more often.

**Reverting was available and is exactly what the project's own rules forbid.** The old values produced a better-looking comparison. They were also unjustifiable. Changing a frozen input *back* because the grounded version scored worse would be the precise malpractice `00-workflow-and-rules.md` and the D20 entry exist to prevent. The rubric values stand. **This happened before Phase D, which is the entire reason the freeze sequence was ordered this way.**

**One illustration got stronger.** At δ=3 greedy now declines to place anything at both B=1 and B=2, and places only two decoys at B=3 and B=4, while the centrality baseline scores −0.993 and −0.360 by spending its budget regardless. The proposed method's ability to decline is more visible under better-grounded risk values, not less. *[Superseded by D25, in part. Under these (v1) risk values, the declines at B=1 and B=2 depended on dividing Risk and Cost by B. The two-decoy placements at B=3 and B=4 did not: dividing by B and by 4 coincide at B=4, and with a modular objective the same two decoys are the only positive ones at B=3. Under the current D22a values and the fixed divisor, no cell of the comparison grid declines at δ=3, but that rests on δ=3 sitting just below the first threshold, 3.025 — see D25.]*

**Honest coupling to declare.** ProbingDepth is derived from whether a path in **P** sweeps or seeks the asset, so the attack path set now influences both Coverage and Risk. Defensible — an asset adversaries deliberately seek genuinely is examined more closely — but it is a modelling decision, not a neutral measurement, and the results chapter must say so. The 0.4/0.3/0.3 factor weights are themselves a judgement and should be swept or at minimum reported as a stated choice.

**Freeze status: all four evaluation inputs are now final.** Attack paths (D21), objective function (D20), candidate set and risk values (D22), methods (D20 plus distorted greedy). Phase D may begin. Any further change to these requires a decisions-log entry stating its effect on results, per the evaluation-integrity rule.
*Status: confirmed, implemented, re-verified. Reference: `02-detectability-rubric.md`, `data/seed.sql`, `formal-problem-definition.md` §4.*

**D22a — Correction to D22. The rubric's middle factor was wrong; full text of the source was obtained and it was rebuilt.**
D22 was built from search snippets of Chaudhry et al. (#352) because the full text had not been fetched. The paper is open access under CC BY and was one request away. That was the error, and it produced a second one.

**What was wrong.** D22's middle factor, *ProbingDepth*, asked "how hard does the adversary look here", derived from the sweep/seek distinction — sweep 0.3, seek 0.8. The paper's §4.9 states the opposite for this domain: *"Low-interaction deployments (e.g., ICS/OT) are primarily identified through surface-level artifacts such as static banners (A1) and default configurations (A7), using basic active probing (P1)."* **ICS decoys fall to the simplest probing tier.** A sweeping adversary running one Nmap scan identifies a PLC decoy. D22 scored exactly that scenario as low risk.

**The fix.** The factor is now *ProbingTierRequired* — the simplest probing tier that suffices to identify a decoy at this asset type, a property of the **asset**, not of attacker intent. Lower required tier means higher risk. Re-derived values: DMZ Jump Host 0.69, Historian 0.69, Engineering WS-2 0.56, HMI 0.62, PLC-02 0.62.

**A declared limitation disappeared.** D22 had to declare that Risk was coupled to the attack path set, since sweep/seek came from **P**. P_req is an asset-type property, so Risk and Coverage no longer share an input. The corrected rubric is cleaner, not merely more accurate.

**Effect on results, and why this is uncomfortable.** D22's flawed values gave greedy 5 wins / 15 ties. The corrected values give **9 wins / 11 ties / 0 losses**. So the correction *improved* the proposed method's standing. D22 recorded the opposite situation — a grounded change that made results worse, kept anyway. This entry records a grounded change that made results better. Both are recorded in full, with their causes, precisely so that neither reads as selective.

**Two findings from the full text worth carrying into the thesis, independent of this rubric.** The same review reports measured evidence that placement changes decoy exposure: corporate-network honeypots received 91% more S7comm traffic than cloud-hosted ones, while cloud honeypots saw 45% more HTTP traffic, with the authors concluding that *"setting and placement are critical"*; and for smart grids, that *"the complexity in the deployment can help mask the suspiciousness of the honeypot's vulnerability."* **A 2026 systematic review in the fingerprinting literature independently asserting that placement materially affects decoy effectiveness is direct support for this project's premise**, and should be cited in section 14.

**Process lesson, recorded because it has now cost twice.** Iteration 13 concluded Acalvio had no placement method from marketing copy, and a granted patent proved otherwise. D22 built a scoring rubric from snippets, and the full text inverted a factor. **Both failures share a cause: treating partial access as sufficient when full access was available.** The working rule going forward: if a source is load-bearing for a decision, obtain the primary text before deciding, not after.
*Status: confirmed, corrected, re-verified. Reference: `02-detectability-rubric.md` v2, `data/seed.sql`.*

**D23 — A27 closed. The approximation guarantee is real, but it attaches to Distorted Greedy, not to plain greedy, and two of my own claims about the source were wrong.**
Closes A27, which had stood as **"Pending — blocks any guarantee claim"** while `src/optimizer/baselines.py` already implemented the method that resolves it and D22's freeze statement already counted it among the frozen methods. That contradiction is itself part of what this entry fixes.

**The source, obtained in full before anything here was written.** Chris Harshaw, Moran Feldman, Justin Ward, Amin Karbasi, *"Submodular Maximization beyond Non-negativity: Guarantees, Fast Algorithms, and Applications"*, Proceedings of the 36th International Conference on Machine Learning, PMLR vol. 97, pp. 2634–2643, 2019. Logged as `sources.md` #353. It addresses exactly our objective's form: **f = g − c**, with g monotone, non-negative and γ-weakly submodular, and c non-negative modular. Distorted Greedy returns S with **g(S) − c(S) ≥ (1 − e^−γ)·g(OPT) − c(OPT)** in O(nk) evaluations of g. Our g is genuinely submodular, not merely weakly submodular, so γ = 1 and the bound is (1 − 1/e) ≈ 0.632.

**The paper also proves a matching hardness result** — no polynomial-time algorithm accessing g through a value oracle can beat (1 − e^−γ). A value oracle is precisely our access model, so this is not merely *a* bound we happen to hold; it is the best obtainable. Worth stating in the thesis, because it converts "we have a guarantee" into "we have the best guarantee available".

**§7's route (i) is not usable, and is now recorded as such.** §7 named Sviridenko, Vondrák & Ward as the route to a guarantee. Their bound is comparable, but their algorithm requires continuous optimisation of the multilinear extension — impractical at any scale and absurd at this one. Harshaw et al.'s algorithm is combinatorial and about fifteen lines. Route (i) is superseded by a route (iii) that §7 did not previously contain.

**Two of my own claims about this source were wrong, and are corrected here rather than quietly amended.** The previous docstring in `baselines.py` asserted (a) that the guarantee is "Theorem 3" and (b) that Appendix A establishes an **O(1/k)** competitive ratio for plain greedy. Neither survived contact with the text. The full text attributes the Distorted Greedy guarantee to a theorem I could confirm only through a single retrieval route, and a second retrieval could not corroborate the number; the appendix is titled *"Greedy Performs Arbitrarily Poorly"* and establishes an **unbounded** ratio, not a specific O(1/k) rate. Both claims are removed. **The result is now cited by content rather than by number**, which is accurate and still citable. Confidence: the form, the bound, γ = 1, O(nk), the hardness result and the full citation are *verified* (abstract, full text and the published PMLR record agree); the theorem's number is *unconfirmed* and is therefore not cited.

**What plain greedy may and may not claim.** F(x) itself is submodular but **not monotone**, necessarily, since Risk and Cost are subtracted — so the classical (1−1/e) bound does not apply to F(x), and it does not apply to plain greedy on F(x) either. Plain greedy remains the **primary reported method**, justified as the standard practitioner heuristic and validated exactly by MILP at testbed scale, but it carries **no approximation guarantee** and the distorted-greedy bound must never be transferred to it. `scripts/structure_check.py`'s closing note previously said the guarantee "applies to the monotone submodular COVERAGE part", which is both the wrong part of the objective — g is all three gain terms, not Coverage alone — and an invitation to make exactly that illegitimate transfer. Rewritten.

**The preconditions are now verified rather than argued.** `structure_check.py` previously tested only the individual components and F as a whole. The theorem's preconditions are properties of the **aggregates**: g monotone submodular and non-negative, c **modular** — not merely submodular — and non-negative. A non-negative weighted sum of monotone submodular functions is monotone submodular, so the aggregate results *follow* from the component ones, but the script can test the actual preconditions directly instead of relying on that argument, so it now does, including a dedicated modularity test that checks marginal-cost invariance. On the frozen instance all five preconditions hold, which is what licenses γ = 1.

**Measured behaviour, which is unflattering and is reported anyway.** Distorted greedy is **beaten by plain greedy in 2 of the 20 cells of the comparison grid** (D24) — 34.2% below the exhaustive optimum at B=2 under default weights, and 11.4% at B=4 under δ=3 — while plain greedy attains the exact optimum in all 20. This is correct behaviour, not a defect: each of the k iterations carries its own acceptance test and a declined iteration is **not** retried, so when the early distortion factor pushes every candidate's distorted value below zero the algorithm permanently forfeits that slot. At B=2 the i=0 distortion of 0.5 halves every gain, nothing is accepted, and one decoy is placed against a budget of two. The docstring now forbids "fixing" this by looping to fill the budget or relaxing the acceptance test — the per-iteration structure is what the proof rests on, and removing it yields an algorithm that is neither plain greedy nor a guaranteed one. **The guarantee is a worst-case floor, not a promise of competitive average-case performance**, and it earns its place in the thesis through the *scalability* argument, where MILP validation is unavailable — which is what §7 already said before any of this was measured. *[Figures superseded by D25's normalisation: 3 of 20 cells, all under δ=3 — 17.1%, 25.4% and 11.4% below the optimum at B=2, 3 and 4. The algorithm and the reasoning are unchanged.]*

**Wiring completed, and an inaccuracy in D22 noted.** `distorted_greedy` is now reachable as `proposed_distorted_greedy` through `POST /optimize`, and `data/schema.sql`'s `method` CHECK constraint accepts it so its runs can be stored. D22's freeze statement declared distorted greedy one of the frozen methods while it was reachable only from Python and could not be recorded in the database — the freeze statement ran ahead of the implementation. Completing the wiring adds nothing to the frozen set; it makes the freeze statement true.
*Status: confirmed, implemented, verified. A27 closed. Reference: `docs/sources.md` #353, `src/optimizer/baselines.py`, `scripts/structure_check.py`, `src/api/main.py`, `data/schema.sql`, `formal-problem-definition.md` §7.*

**D24 — The exact MILP validator was not exact, and the comparison grid lived only in README prose. Both fixed before Phase D; the grid itself is unchanged.**
Two defects in the evaluation machinery, found during the D23 cleanup rather than sought. Neither changes an evaluation *input* — attack paths, objective, candidate set and risk values, methods — so the D20–D22a freeze holds.

**Defect 1 — an off-by-one made the exact validator inexact.** `metrics._intercepted_paths` records the interception stage **1-based** (`step_idx + 1`), and `Early(x)` uses `1 − stage/length`. `milp.py`'s objective coefficient used the raw **0-based** `step_idx`. The solver therefore over-valued every interception by exactly `1/length` and was maximising a different function from the one `metrics.score` reports, so it could return placements scoring **below** greedy on the true objective. On the comparison grid behind every quoted comparative number (defined under Defect 2), the pre-fix MILP was **suboptimal in 5 of 20 cells** — B=2 under default, α=3 and γ=3; B=3 under γ=3 and δ=3 — with shortfalls from 0.0125 to 0.1103, and at B=3, δ=3 it returned a **negative** F(x) where the true optimum is positive. **All five are cells where greedy and the centrality baseline choose different placements; the defect touched none of the 11 ties.** In four of them the pre-fix solver returned exactly the baseline's placement instead of the optimum, and in the fifth a placement that was neither. The defect concentrated exactly where the comparative evidence lies. A supplementary check over 30 δ/ε configurations found 6 suboptimal. After the fix the MILP matches exhaustive enumeration in 20 of 20 and 30 of 30.

**This is D16's failure mode in a second location, and D16's lesson was not fully applied.** D16 recorded an unnormalised Early proxy causing the same impossible symptom — an exact validator beaten by a heuristic — and corrected the formulation. It did not install a check that would catch the symptom again. `scripts/run_comparison.py` computed `gap = MILP − greedy`, printed it, and tested only `abs(gap) < 1e-9` to decide whether to print a success line. At its configured B=2 with default weights — **one of the five broken cells** — it printed `MILP F(x) - Greedy F(x) = -0.0193` and said nothing more. A negative optimality gap is logically impossible, and the script treated it as an unremarkable number for as long as the defect existed. The guard now exists in both `run_comparison.py` and `sweep.py`: a MILP result below greedy, or disagreeing with exhaustive enumeration, raises and refuses to report. **The general lesson, now paid for twice: when a decision turns on an invariant, assert the invariant in code — recording it in prose is what let this survive.**

**Precision widened at the same time.** CP-SAT needs integer coefficients, so `milp.py` rounds every term at a fixed `SCALE`. At 10,000 the solver was exact everywhere tested, but by thin margins: the gap between the optimum and the best strictly-worse placement was 34 integer units on the comparison grid and 8 on a δ-only check grid. `SCALE` is now 1,000,000, widening every margin a hundredfold. Re-solving 122 configurations changed no placement and no F-value. Recorded because it is a change to a frozen method's implementation, however inert — and because the exhaustive cross-check exists only while |L| is small, so on any larger instance rounding error would otherwise go unchecked.

**Effect on the optimality-gap claim.** Greedy's reported 0.00% gap **survives**: the defect did not bite at B=3 under default weights, the configuration the README quotes. But the reference it was measured against was wrong in a quarter of the comparison grid, so the claim was *unsupported* until now. It rests now on the corrected solver and, independently of both solver and heuristic, on exhaustive enumeration.

**Defect 2 — the comparison grid was recorded only in prose.** D20, D21, D22 and D22a quote results "across 20 budget/weight configurations" without restating them. The configurations lived in a single line of the README: **B = 1..4 across five weightings — default (α=β=γ=δ=1, ε=0.1), α=3, β=3, γ=3, δ=3.** That grid is now a constant in `scripts/sweep.py`, unchanged, and on the frozen inputs it reproduces D22a's **9 wins / 11 ties / 0 losses exactly**.

**Why that matters, recorded as a near-miss.** An earlier draft of this entry — delivered as a patch, caught in review before it was applied, never pushed — rewrote the README section containing that line without recognising it as the grid's definition. Having searched only variations of δ, the draft concluded that no grid had ever been recorded, declared the earlier results unreproducible, substituted a δ-only grid over B = 1..5 that reports a more favourable 13 / 7 / 0, deleted the README line, stated that its grid had been fixed before its result was read (also untrue), and recommended leading the results chapter with "greedy never loses" — which the paragraph after next shows is implied by optimality. Replacing the evaluation grid with a more favourable one on a false premise is exactly the failure the evaluation-integrity rule exists to prevent. Reviewing the patch before applying it stopped it, and it is the concrete reason the grid now lives in code rather than prose: a definition that can be deleted by editing prose is too fragile for an evaluation input. Any change to those constants requires an entry here stating its effect on every quoted number.

**What the 9 / 11 / 0 record is made of.** `sweep.py` reports this alongside the count, because the count alone misleads:
- **11 ties** — identical placements.
- **5 swap wins** — as many decoys as the baseline, different ones, equal coverage. Four are one decision repeated across weightings: at B=2, the Historian instead of Engineering WS-2, accepting **+0.065 Risk for +0.083 Early**. The fifth, at B=3 under γ=3, takes the HMI instead of Engineering WS-2 for marginally higher CritProt.
- **4 decline wins** — fewer decoys than the budget allows: B=1 under default weights, and B=1, 2 and 3 under δ=3.

The 9 wins rest on **5 distinct placement disagreements**.

**Two consequences for the primary research question (feeds A12).** First, greedy equals the exhaustive optimum in **20 of 20** cells, so on this instance it cannot score lower on F than any other placement: "0 losses" is implied by optimality. It measures search quality, which the 0.00% gap already reports, and says nothing about whether F is a good objective, because F is both what is maximised and the yardstick. §8's first clause — "a higher composite objective F(x)" — is therefore not a test of the contribution at testbed scale. Second, §8's second clause — equal or greater Coverage and CritProt at equal or lower Cost — **holds in 16 of 20 cells and fails in 4, and all 4 are the declines**, where lower coverage is bought with lower risk. Whether those are better placements depends on δ and on the D22a risk values: modelling choices, not measurements. Phase D needs an evaluation criterion outside F before it can speak to the objective's value; A12 lists the options, and whichever is chosen must be frozen before the campaign runs. *[D25: the first consequence is strengthened — on the frozen candidate set greedy is optimal by construction, because the gain part is modular. The second is superseded: the four declines came from dividing Risk and Cost by B, and under the fixed divisor the record is 5 wins / 15 ties / 0 losses with clause 2 holding in 20 of 20 — a fragile result, since the grid's δ=3 sits just below the first decline threshold (δ ≈ 3.03; see D25). The figures above remain the historical measurements of D24's objective.]*

**Grid sensitivity, reported as secondary.** *[Figures in this paragraph are D24's objective's. Under D25's fixed divisor the sample ranges from 5 to 9 wins. δ ∈ {1..5} gives 9 wins, 7 of them declines, with clause 2 in 13 of 20, and δ ∈ {0.1..1} gives 8 wins, all swaps. So "a higher win count mostly measures how often the method chooses to deploy less" no longer holds as stated — see D25.]* `sweep.py --sens` runs a hand-picked sample of alternative grids — a sample, not a bound. The split moves with the grid, from 8 wins / 12 ties to 15 / 5 across the sample, and the direction is informative: grids weighted toward high δ produce more wins, nearly all of them declines, while clause 2 falls. The δ-only grid over 1..5 gives 15 wins, 14 of them declines, with clause 2 holding in 6 of 20. On this instance a higher win count mostly measures how often the method chooses to deploy less.

**Also corrected.** `run_comparison.py` ran at B=2 while the README quotes B=3; its default is now 3 and it reports distorted greedy. The violation counts quoted in `metrics.py`, `README.md` and §5 (16 monotonicity / 18 submodularity) were correct for the **three-path** instance and went stale when D21 added P4; on the frozen four-path instance they are **30 and 57**, and F(x) pre-D20 shows 78 and 57. The archival records — D20's entry, `03-honest-review.md`, the iteration findings — keep their original numbers as historical measurements. F's submodularity violations equal Early's exactly on both instances (18 = 18 at three paths, 57 = 57 at four), so D20's claim that they were "driven entirely by the Early mean" is demonstrated rather than asserted.

**Stale references corrected in the same batch, none affecting a result.** `graph_model.write_computed_scores()` still defaulted to the pre-D20 two-term weights (0.5, 0.5) and silently inherited w₃ = 0.2, so running the module as a script wrote criticality with weights summing to 1.2; it now uses the optimizer's 0.4 / 0.4 / 0.2. Nothing reads the stored column — the optimizer and API compute criticality live — so no result changed, as a re-run of the comparison grid confirms. `00-project-phases.md` still called Phase C "next" and described Phase D as "Methods 1–3 against P1–P3"; `00-project-index.md` kept its own status line ("Phase B is next") despite stating that status lives only in the phase tracker; `02-system-flow.md` presented pre-D20 output as current and listed discrepancies D20 had resolved; the README listed a `references/` directory deleted on 15 September. All corrected or marked superseded in place. `00-project-timeline.md` is anchored on TA-1, which did not take place on 22 September (guide unavailable) and has not been rescheduled; it is marked stale rather than rebuilt, because rebuilding it needs A14's dates. A18 was re-inspected: see `00-action-items.md` and `sources.md` #356–357.
*Status: confirmed, implemented, verified against exhaustive enumeration. Reference: `src/optimizer/milp.py`, `scripts/sweep.py`, `scripts/run_comparison.py`, `src/graph_model/__init__.py`, `README.md`, `src/optimizer/metrics.py`, `formal-problem-definition.md` §5 and §8, `00-action-items.md` A12 and A18, `00-project-phases.md`.*

**D25 — Before Phase D, two defects in the frozen inputs. On the seeded candidate set greedy is optimal by construction, and dividing Risk and Cost by the budget made a decoy's value depend on the budget. The divisor is now a fixed K = 4; the candidate set is corrected next, in its own entry.**
Neither defect was found by looking at an evaluation result: no evaluation campaign has run. The first came from asking *why* greedy equals the exhaustive optimum in all 20 comparison-grid cells (D24). The second surfaced on 30 September while the consequences of the first were being worked through. Only the second changes an input in this entry.

**Finding 1 — greedy is optimal by construction on the seeded candidate set.** *Verified.* Each attack path meets exactly one candidate: P1 meets the HMI (step 5 of 5), P2 the DMZ Jump Host (step 1 of 4), P3 Engineering WS-2 (step 2 of 2), P4 the Historian (step 2 of 3). PLC-02 is on no path. So no candidate's gain depends on any other, and the gain part g is **modular** — zero violations in an exhaustive test of every subset. F = g − c is then modular too, and for a modular objective under a cardinality constraint, taking the best positive-value candidate at each step *is* the optimum. Three consequences:
- "Greedy equals the exhaustive optimum in 20 of 20" and the 0.00% gap show that the implementation is correct — greedy, MILP and enumeration agree. They say nothing about the quality of the search method. D24's first consequence is therefore strengthened: on this set it holds by construction, not merely by small size.
- Distorted greedy's preconditions still hold (a modular g is trivially submodular), but nothing on this set can show whether its guarantee matters.
- Held-out-path evaluation, one of A12's options, is degenerate here. A held-out path's only candidate contributes nothing on the training paths and carries risk and cost, so a path-aware method never selects it and scores 0 on that path by construction. Random and centrality can still pick it by chance or by rank.

**Finding 2 — the seeded candidate set bypasses §4's Filter 1.** *Verified from `data/seed.sql`, `data/demo_ai_suggestions.sql` and `src/api/main.py`.* Filter 2 (the D22/D22a rubric) was applied to all five seeded candidates; Filter 1 was not.
- Historian, HMI and PLC-02 are seeded with `is_candidate` = 1 but all four criterion scores NULL and `human_confirmed` = 0. The optimiser reads `is_candidate` alone, so the seed bypasses the human-confirmation gate that `02-ai-role.md` §8 and `02-system-flow.md` Flow B describe.
- Engineering WS, PLC-01 and PLC-03 (RTU) lie on attack paths and have no row at all.
- The three confirmed rows (DMZ Jump Host, Engineering WS-2, OT Firewall) come from `data/demo_ai_suggestions.sql`, headed "for Screen 3 demo purposes only". It transcribes worked examples from the design documents; no Screen 3 review is recorded.
- The DMZ Jump Host's confirmed criterion 4 is `no`, yet the seed sets `passes_plausibility` = 1. The only implemented Filter 1 rule, in `POST /candidates/{id}/confirm`, fails any `no`, so confirming that row through the API would remove the DMZ Jump Host from the candidate set. §4 never states how the four scores combine, so either the rule or the row is wrong. The DMZ Jump Host is in every greedy placement.
- The seed departs from the specification's own worked example of §4 in `testbed-architecture.md`. The example passes a decoy Engineering WS; the seed has Engineering WS-2 and no row for Engineering WS. The example's decoy PLC mimics PLC-01/02, but PLC-01 has no row.
- The documented reason for those two is search-space design ("one real, one modeled gives the optimizer an actual choice"; "so 'which PLC' is a real decision"), not a filter outcome.
- One ambiguity must be settled before the filters are applied. WS-2 is modelled as a real workstation that P3 traverses, but its stored plausibility reasoning justifies it as "a parallel decoy workstation". What x_l = 1 means physically — a decoy of l's type at l's network position, which an attacker reaching l interacts with — needs stating first, because criteria 1 and 2 depend on it.

**Finding 3 — dividing Risk and Cost by B made a placement's value depend on the budget.** *Verified.*
- The DMZ Jump Host alone scored −0.063 at B=1, +0.332 at B=2 and +0.529 at B=4.
- Under δ=3 greedy placed 0, 0, 1 and 4 decoys at B=1..4, so decoys "too risky" at a budget of two were all worth deploying at four.
- Each decoy's penalty was (δ·r + ε)/B, so budget and risk weight were confounded across the whole grid.
- It also contradicted `02-optimization-formulation.md` §2, which stops greedy early so the evaluation can report "the method found K decoys sufficient" — "sufficient" depended on B itself.
- D20 chose the divisor B for boundedness and modularity and never recorded this side effect.

**Decision — Risk and Cost are divided by a fixed K = 4.**

*Criteria.* These were fixed before any option was compared, from how a real site works:
1. **Budget-free.** The adversary sees the decoys deployed, never B. B is a procurement and change-management cap (`04-deployment-requirements.md` §1, §5, §8). One commercial method even treats the count as an *output* of asset density and attack history (#347 — from the patent's description; its granted claims have not been read, A29) *[D28: they have now been read (A29's claims half). Claim 6 also fixes a position, on or near the central node.]*. Detectability is a property of each deployed decoy (#352).
2. **Modular** (D20; a precondition of D23).
3. **On the scale of the gain terms**, which was D20's reason for normalising at all.
4. **Independent of the candidate set**, which changes next.
5. **Invariant to how finely the threat model is written.** An analyst can write the same threat as 4 paths or 40.

*Tests.* Each option was scored on the DMZ Jump Host alone under default weights:

| Divide by | B=1 / 2 / 4 | Every path written twice | One unused candidate added | Verdict |
|---|---|---|---|---|
| B (D20–D24) | −0.063 / 0.332 / 0.529 | unchanged | unchanged | fails criterion 1 |
| \|L\| | 0.569 throughout | unchanged | 0.569 → 0.595 | fails criterion 4 |
| \|P\| | 0.529 throughout | **0.529 → 0.628** | unchanged | fails criterion 5 |
| nothing (raw sum) | −0.063 throughout | unchanged | unchanged | passes, but default weights would place nothing in the default and δ=3 rows; needs a new default δ |
| **K = 4** | **0.529 throughout** | **unchanged** | **unchanged** | **passes all five, with the caveat below on criterion 1** |

*Why 4.* It is the smallest budget-independent constant that keeps Risk and Cost in [0,1] for every budget of the declared grid. That is D20's boundedness reason, with the budget taken out.
- **K is frozen from here and is not re-derived if the grid changes.** Criterion 1 holds per run: a placement's value no longer depends on its budget. K itself is not a physical quantity, though — dividing by K equals rescaling δ and ε — so a rule tying it to the grid's largest budget would move the budget confound from the run to the grid. Changing K is an objective change needing its own entry. For budgets above 4, Risk and Cost can exceed 1, which is harmless. `sweep.py` prints the divisor in its header, and `run_comparison.py` flags a budget above K.
- 3 fails the rule: Cost would reach 4/3 at B=4. It would also have left the README's B=3 headline unchanged, which is a reason tied to results and played no part.
- Another instance family, for example synthetic instances under A12, must fix its own constant before its first run, never from the budget of a run.
- Raw sum and K = 4 are the same option in different units. Dividing by 4 equals the raw sum with δ and ε divided by 4. K = 4 keeps the frozen grid's δ values meaningful.

*How the choice was made.* The user decided on 30 September, after the tests and before the grid was re-run.
- **Claude's first recommendation was \|P\|.** It was withdrawn when the user asked for the analysis to be grounded in how an industrial site actually works, which produced criterion 5 and the path-count test that \|P\| fails.
- **Two consequences were deducible from recorded numbers and were known when the choice was made:**
  - the B=4 column cannot change, because K = B there;
  - no declared cell would decline, because no weighting declined at B=4.

**Effect on results, in full — the comparison grid constants are unchanged.** *Verified by `scripts/sweep.py`, `scripts/run_comparison.py` and `scripts/structure_check.py`.*

*Headline record against centrality.*
- **9 wins (5 swap, 4 decline) / 11 ties / 0 losses → 5 wins (5 swap, 0 decline) / 15 ties / 0 losses.** Distinct placement disagreements fall from 5 to 2, and the four decline wins become ties.
- **The 5 remaining wins are two decisions.** At B=2 under default, α=3, β=3 and γ=3, greedy takes the Historian instead of Engineering WS-2 (+0.0325 Risk for +0.0833 Early). At B=3 under γ=3 it takes the HMI instead of Engineering WS-2 (+0.0150 Risk for +0.0108 CritProt).
- **§8's second clause: 16 of 20 → 20 of 20.** This is not an improvement in the method. The four failures were the four declines, and on this grid the declines existed only because dividing by a budget below 4 inflated every penalty.

*Checks that did not move.*
- Greedy equals the exhaustive optimum in 20 of 20 cells, unchanged and by construction (Finding 1).
- The MILP matches exhaustive enumeration in all 20 declared cells and in all 68 distinct configurations of the `--sens` sample, which include the declared 20. `sweep.py` now asserts this for the sample too; before D25 it only tallied it.
- The smallest rounding margins are 3,826 units on the declared grid (B=4, δ=3) and 413 across the sample (B=3, δ=0.75). `sweep.py` now computes both and raises if either falls within the rounding bound. Rounding can shift the comparison of two placements by at most 3|P| + B units, which is 16 on the declared grid.
- Structure: preconditions still hold; F is still submodular and not monotone (16 monotonicity violations, as before).

*Distorted greedy: 2 → 3 cells below plain greedy, all under δ=3.*
- It is 17.1%, 25.4% and 11.4% below the optimum at B=2, 3 and 4.
- At B=2 under default weights it now reaches the optimum; it was 34.2% below.
- The algorithm is unchanged.

*B=3 headline.* The placement is unchanged (DMZ Jump Host, Engineering WS-2, Historian), and all four methods still coincide.
- F: 1.0303 → 1.2170
- Risk: 0.65 → 0.48
- Cost: 1.00 → 0.75
- Random mean: 0.7097 → 0.8942

*`--sens` sample, secondary.*
- Wins/ties: 5/15 on the declared grid; 6/14 at one-at-a-time 2; 8/12 for δ ∈ {0.1..1}; 6/14 for {0.25..3}; 5/15 for {0.5..3}.
- **9/11 for δ ∈ {1..5},** with 7 declines and clause 2 holding in 13 of 20. Which decoys are worth deploying no longer depends on the budget; a cell declines when its budget exceeds that number. At δ=4 greedy places only the DMZ Jump Host at every budget from 2 to 4, and at δ=5 nothing at any budget, so "K decoys sufficient" is stable across budgets, which is what `02-optimization-formulation.md` §2 wanted.
- The unpushed D24 draft grid gives 8/12. Its four declines are at B=5, where greedy leaves out PLC-02; that decoy covers nothing, so leaving it out is not a risk trade-off, and clause 2 holds.

*Which way it cuts.* The proposed method's record against the baseline weakens: fewer wins, fewer distinct disagreements, and the decline illustration that D20, D21 and D22 relied on leaves the declared grid. Clause 2 looks better, but for a reason unconnected to the method. Both are reported.

*How fragile the new result is — found by an independent review of this batch, verified.* Under K = 4 each candidate's value turns negative at a δ of its own: HMI at 3.025, the Historian at 3.144, Engineering WS-2 at 3.271 and the DMZ Jump Host at 4.068. The declared grid's δ=3 sits just below the lowest threshold: the HMI is worth +0.0038 there, which is also the 3,826-unit MILP margin.
- At δ=3.05, greedy places 3 decoys at B=4 and clause 2 fails.
- At δ=3.25, it declines at B=3 and B=4.
- At δ=3.5, it places only the DMZ Jump Host at every budget.

"No declared cell declines" and "clause 2 holds in 20 of 20" therefore rest on where the grid happens to put δ, not on a robust property. They must not be quoted without this. Moving δ to 3.1 or beyond to bring the declines back would be choosing the grid by its results. The δ range of the sensitivity sweep is set under A12, on its own grounds.

**Claim rule, fixed before the candidate set changes.**
- **On the seeded set, the thesis may claim:**
  - the formulation
  - its verified structural properties
  - that the objective's placements differ from centrality's (two decisions, with the trade-offs above)
  - that the implementation is exact
- **It may not claim:**
  - search quality from greedy equalling the optimum
  - any empirical value of distorted greedy's guarantee
  - robustness from held-out paths
- **After §4 is applied:**
  - If the new set's g is still modular, which `sweep.py` and `structure_check.py` now test and report, these limits stand.
  - If it is not, the testbed supports exactly one further statement: that greedy matched the exact optimum on one non-trivial instance of this size.
  - Broader search-quality claims need a family of instances (A12).
- **Whatever the filters produce is accepted,** including a set that stays modular. The new candidates are scored before any comparison is run on them.

**Corrected in the same batch; none of these changes a result.**
- **`metrics.score` fallback removed.** It divided by |x| when no budget was passed. That is a mean, which is not modular (D20's Early defect again), and it made Cost 1.0 for any placement. No caller reached it.
- **`structure_check.py`** now asserts that its own F equals `metrics.score` on every subset, and reports whether g is modular.
- **`distorted_greedy`'s docstring** had claimed the testbed "shows this shape of behaviour at delta=3", meaning the Appendix A failure mode. Greedy's stops there matched the optimum, so the claim was wrong, and it is withdrawn.
- **`milp.py`'s module docstring** still described the k-enumeration that D20 removed. It is now marked as history.
- **`testbed-architecture.md`'s role column** still gave HMI a P3 step (rerouted to WS-2 by D19), placed PLC-01 on P2 (the seeded P2 runs through PLC-03), and named the Attacker "entry point for all three paths".
- **`04-deployment-requirements.md`** still quoted "5 candidates, 3 paths", a MILP that "solves once per coverage count" (removed by D20), and detectability scoring as "currently qualitative" (replaced by D22/D22a).
- **`src/api/main.py`, `02-ai-role.md` and `02-system-flow.md`** described the candidate set as confirmed, or described the human-confirmation gate as unbypassable. The seed bypasses it, and the wording now says so. `02-system-flow.md` §9 also said "three attack paths".
- **Screen 3 (`src/frontend/src/PlausibilityReview.jsx`) re-sent AI suggestions over confirmed values.** The card displays your edit, else the confirmed value, else the AI suggestion. "Confirm" sent your edit, else the AI suggestion, else the confirmed value. For the DMZ Jump Host, that would have silently replaced the human `no` on criterion 4 with the AI's `mostly` during A32. The independent review found this. Confirm now sends exactly what the card displays. The fixed frontend builds cleanly (checked on a scratch copy). It has not been exercised in a browser. One consequence: with the stored `no` now sent faithfully, confirming the DMZ Jump Host under the current rule removes it from the candidate set. That is why A32 settles the combination rule before anything is confirmed.

**What no modular form captures — limitations for the thesis, not decisions.**
- **The burn effect.** Once one decoy is fingerprinted, the adversary knows deception is present. A sum over decoys over-counts relative to "at least one fingerprinted".
- **Density.** Several decoys in one small segment can look anomalous to an adversary doing asset discovery.

Modelling either one needs a non-modular cost, which forfeits distorted greedy's guarantee (D23).

**Next — A32, planned before this entry's results existed.** The user proposed applying §4 on 30 September, before the normalisation defect surfaced. Finding 2 widens it from six assets to the whole of V except the Attacker node: the three confirmed rows are demo transcriptions, and one of them conflicts with the only implemented rule.
1. Two things are settled before any scoring: what `x_l = 1` means physically, and how the four criterion scores combine into pass or fail.
2. Rows are seeded for the assets that have none, so that Screen 3 lists them.
3. The first-pass route is the user's call. D12's route is the Colab notebook (A20, not yet built). The supported no-AI configuration is the user scoring directly (`04-deployment-requirements.md` §2). A Claude-drafted first pass would be a process change needing its own entry.
4. Every score counts only after the user confirms it in Screen 3. New candidates receive D22a detectability scores.
5. The set is frozen, every check is re-run, and the effect is stated against this entry's numbers, in its own entry, before Phase D.

*[D26 settles steps 1 and 3 and completes step 2.]*

*Status: confirmed, implemented, verified against exhaustive enumeration. Reference: `src/optimizer/metrics.py`, `src/optimizer/milp.py`, `src/optimizer/baselines.py`, `scripts/sweep.py`, `scripts/structure_check.py`, `scripts/run_comparison.py`, `formal-problem-definition.md` §4, §5, §7 and §8, `README.md`, `00-action-items.md` A12, A15 and A32, `testbed-architecture.md`, `04-deployment-requirements.md`, `02-optimization-formulation.md`, `00-project-phases.md`, `02-system-flow.md`, `02-detectability-rubric.md`, `05-thesis-structure.md`, `02-ai-role.md`, `src/api/main.py`, `src/frontend/src/PlausibilityReview.jsx`.*

**D26 — Filter 1 is defined before any scoring: what a candidate is, how the four scores combine, #40's four-level scale, and the scoring route. The seed no longer pre-judges the candidate set, so L is empty until the A32 review.**
A32's steps 1 and 3 were the user's calls. They were made between 1 and 3 October 2026, after #40 had been re-read in full from a printout the user supplied. No evaluation campaign has run, and no Filter 1 score existed when these rules were fixed. #40 follows the same order ("we fixed the decision rules before scoring").

**1. What a candidate means.** `x_l = 1` places a decoy imitating `type(l)` in `zone(l)`, on the same segment and behind the same conduits, so that attack paths through `l` pass where it sits. It does not change the real asset. Whether an attacker would interact with the decoy is what criterion 2 scores; the definition does not assume it. This is D25's proposed wording, tightened.

**2. Combination rule: an asset passes Filter 1 only if all four criteria are answered and none is No. Mostly No passes.** User's choice, on Claude's recommendation.
- #40 defines "admits a decoy" by Feasibility alone. None of its 80 admitted techniques scored No on a later criterion (Interaction 34/24/22/0, Intelligence Yield 71/8/1/0, Malice Fidelity 30/44/6/0, where the last zero is by arithmetic because the printout truncates that column), so the paper never had to decide what a later No means. "Exclude on any No" therefore contradicts no result in the paper.
- The objective counts every interception as a detection and has no false-positive term. Without the rule, it would credit detections that the rubric says will not happen (Interaction No) or cannot be told apart from routine activity (Malice fidelity No).
- *Alternative considered:* #40's literal rule, where only a Feasibility No excludes. Rejected: implausible and off-path sites would stay in L. The random and centrality baselines draw from L, so such sites would hand them picks that gain nothing.
- Intelligence yield gates too, for simplicity. #40 found it almost never limiting.

**3. Scale: #40's four-point forced choice (Yes / Mostly Yes / Mostly No / No) with Table 1's level definitions, reproduced unchanged.** User's choice, on Claude's recommendation.
- *Two further rules from #40:* ties between adjacent levels go to the lower level, and the first No ends the evaluation.
- *One adaptation:* each criterion is scored for "the best case a well-instrumented decoy could plausibly produce" (#40), but at the actual network position, not in principle.
- *What the old scale did:* yes / mostly / no merged #40's two middle levels. The prompt's "if you are genuinely unsure, say mostly" re-introduced the neutral default #40 removes by design.
- *Effect at the boundary:* pass or fail depends only on No under either scale. What changes is the boundary: a tie between No and Mostly No now goes to No, where "unsure, say mostly" sent it to a pass.
- *Licence:* Table 1 is reproduced with credit under CC BY-NC-SA 4.0 (#368). Licence reading, not legal advice.

**4. Interaction is judged against the paths as modelled.** Each path is named, and the encounter is called a Sweep or a Seek.
- An asset in no path's asset sequence scores No, because the model cannot credit it with an interception. Consequence known now: PLC-02 and the Backup Control Switch cannot pass, so PLC-02, a member of D25's set, leaves L unless the threat model changes. *[D27: only PLC-02 now, kept off-path as option (a). P5 runs through the switch.]*
- An asset on several paths is scored per path, and the lowest level is recorded ("weakest path decides"). A best-case score would credit paths the rubric says the attacker would not take that way. The reviewer gives each path's level in the required reason. Only Engineering WS (P1, P4) is affected.
- The path rule's No needs no written reason: the rule is the reason. The API, Screen 3, the restore script and the candidate loader all enforce it.

**5. Malice fidelity names the routine benign activity at the position before it is scored.** This is #40's own proposed refinement. The OT examples are this project's.

**6. Route A: D12's route, an AI first pass with a human reviewing every card.** The user's choice. Recorded in full because Claude recommended otherwise. Four routes were considered:
- **A**, this one;
- **B**, the user scores alone with no AI, which is the cheapest but leaves the AI assist unevaluated;
- **C**, the user scores every card blind and then compares with the AI;
- **D**, Claude scores. D was rejected outright: it would replace the expert rather than support them, which #40 advises against, and the scorer would be the system's builder.
- *Claude's recommendation was route C:* the user scores every card before seeing the AI's answer, and the two are then compared. The evidence closest to this setting found that reviewers move toward an LLM's suggestion even when they review it:
  - #362: overlap with the LLM's labels rose from about 40% to 81–87%, and evaluating the LLM against the assisted labels inflated its F1 from .47 to .79;
  - #363: requiring a corrected value reduced corrections.
- *Claude's own earlier correction went too far.* On 30 September Claude had called this anchoring argument overstated, on the strength of #359–#361. Those studies are linguistic annotation with accurate taggers, and the two closer studies point the other way.
- *The user chose A* to keep the reviewer's work low, and because the AI's value at plant scale is exactly that reduction.
- *The safeguards adopted:*
  - **Three blind cards.** They are drawn at random, before any AI output exists, from the eight assets on a modelled path. They are scored before their AI answers are shown, and give the one unanchored agreement measure. Their first answers are written once, to their own columns, and never change. *[D30: the review restarted once, on a fresh database and before any AI output existed. The first answers are those given on that database.]* The final answers may still be revised, with a reason. Draw: `random.Random(20261003).sample(population, 3)` under CPython 3.11, where the population is DMZ Jump Host, Engineering WS, Engineering WS-2, HMI, Historian, OT Firewall, PLC-01 and PLC-03 (RTU), sorted by name. Result: **DMZ Jump Host, Historian, PLC-03 (RTU)**.
  - **A written reason** on a blind card, on a card with no AI suggestion, after changing any AI answer, and for any Mostly No or No. *[D57: on a plant, a reviewer who cannot judge a card may accept the AI's answer instead, one card at a time; the AI's reasoning is kept as the reason and the card is marked as not checked by an expert. The testbed is unaffected.]*
  - **No fallback to the AI's answer.** The confirm endpoint used to fill a blank with the AI's suggestion.
  - **Each card shows the asset's attack-path steps.** The design-time rationale text, which pre-judged outcomes, is no longer shown.
- *Fallback route:* if the notebook produces no suggestions within two weekends of the blind cards being finished, the remaining cards are scored directly (route B), with reasons.
- *Model:* Qwen3-14B per D12, in 4-bit, because 16-bit weights do not fit a 16 GB T4 (#364–#366). With the embeddings and output layer left at 16-bit the total is about 10 GB (#376). Qwen3-8B is pre-declared as the fallback if 14B cannot load. Decoding is non-thinking and greedy, for reproducibility. That departs from the model card's sampling recommendation (#364), and the departure is declared.
- *What the thesis may say:* the acceptance rate on the seven pre-filled cards is reported as a limitation, not as evidence that the AI is accurate. The blind cards give the agreement measure, reported as counts.
- *At plant scale (thesis design, not built):* the AI scores everything, and humans review an exception queue: boundary answers, answers the AI flags as unsure, and a random audit sample.

**Deferred, not decided:**
- The user's idea of presenting Screen 3 as a network view, with cards in a side panel (A34).
- The K wording for further instance families (A12).
- Closing A18.

**Corrections made in this batch.**
- `02-ai-role.md` §7 said a free Colab T4 runs Qwen3 14B "at full speed with room to spare". It cannot: 14.8B parameters are about 29.6 GB at 16-bit, against 16 GB, and Colab does not guarantee any GPU (#364–#366).
- §8 said confirmation means the model "can be wrong without anything downstream trusting it by default". That overstated what review achieves (#362, #363).
- §10's evaluation by match rate would have been inflated by design. It is replaced by the blind-card measure.
- `formal-problem-definition.md` §4, D3 and #329 cited "source 53" for the rubric, which is an unrelated IEC 62443 paper. The source is #40.
- `00-glossary.md` still said "Applying it to the ICS matrix is new to this project". That claim was dropped at iteration 11.

**Implemented.**
- `src/plausibility/` holds the rubric rules: the sequence, path, combination and reason rules, and "weakest path". It also holds the AI prompt, the parser and the scoring loop. The API, both scripts and the notebook all use them, so no second copy of a rule exists.
- Schema: four-level `CHECK` constraints, plus `blind_first`, the write-once `blind_*` columns, `human_reason` and `ai_model`. `detectability_risk` is now NULL when unscored, not 0.0.
- Seed: rows for all ten non-Attacker assets, all unscored, none in L. `data/demo_ai_suggestions.sql` was removed: its values were written by Claude, so loading it would have made the first pass Claude-drafted, which is route D.
- `load_candidate_locations` refuses an unreviewed candidate and a candidate without a D22a score. It recomputes each candidate's Filter 1 result from the four recorded answers, path rule included, rather than trusting the stored flags.
- `notebooks/plausibility_scoring.ipynb` (A20).
- `scripts/import_plausibility_scores.py`, specified in `02-prototype-architecture.md` §4 since Phase B but never built.
- `scripts/review_io.py`: the committed review record. An export taken while a blind card is open leaves that card's AI fields blank.
- The import never changes or clears an AI suggestion already stored on a confirmed card.
- Screen 3 rebuilt: blind cards first, path steps, four levels, the reason box, no AI fallback.

**Independent review, and what it changed.** A separate agent reviewed the batch before handover. It had not seen the work produced, as D25's review had not. Its findings were fixed before handover:
- *High:* a confirmed blind card could be re-confirmed after its AI answer had been shown, overwriting the one unanchored measure. Fixed with the write-once `blind_*` columns.
- *Medium, in four places:*
  - the path rule was enforced only for AI suggestions, so a human could have passed PLC-02;
  - the loader trusted stored flags, so the legacy SQL loaded over a reviewed database would have been accepted;
  - a null reason in the model's output would have crashed the notebook run;
  - an export taken mid-review would have written open blind cards' AI answers.
- *Lower:*
  - error messages that could hint at a blind card's AI level;
  - a stale suggestion surviving a failed re-run;
  - gaps in the parser (duplicate path entries, "Neither", echoed path names, a dash read as a level);
  - the notebook's restart advice, dtype and version pinning;
  - the 4-bit memory figure, about 10 GB rather than 7.4 GB.
- *Stale text, corrected in place:*
  - thesis-facing text that still claimed the rubric was applied to "the ICS matrix" (`05-front-matter-pack.md`, `01-thesis-citation-shortlist.md`), a claim dropped at iteration 11;
  - PLC-02's "search-space richness" position (D21, A13, `testbed-architecture.md`), which §4's path rule overtakes;
  - D13's single-write-path rule, which needed a note on the offline setup scripts.

**Effect on results.** No evaluation result exists, and none changes.
- D25's numbers stay reproducible. With `data/legacy/d25_candidate_set.sql` loaded and `--legacy-d25` passed, `run_comparison.py`, `sweep.py --sens` and `structure_check.py` print output identical to commit `1a93af9`'s, apart from a five-line banner. Verified 3 October.
- By default L is empty, and every script and `POST /optimize` refuse to run, with the reason.
- Known in advance: PLC-02 and the Backup Control Switch cannot pass Filter 1. Everything else depends on the review. *[D27: the switch now lies on P5; only PLC-02 remains.]*

*Status: confirmed and implemented. Verified, after the review's fixes:*
- *the confirm rules through the API: sequence, path rule, reason rule, blind hiding, write-once blind answers, and refusal of unscored or unreviewed candidates, including the legacy SQL loaded over a reviewed database;*
- *an import → review → export → rebuild → restore round trip that reproduced the database exactly;*
- *the frontend build;*
- *Screen 3, driven in Chromium through the blind, import and review steps;*
- *the legacy reproduction.*

*The notebook's model-loading and generation cells are untested: neither a GPU nor Hugging Face is reachable from this environment. Its prompt, parsing and loop run locally against a stand-in model. The first Colab run is the test of the rest.*

*Reference: `formal-problem-definition.md` §4, `02-ai-role.md` §7–10, `02-data-model.md`, `02-prototype-architecture.md` §1–4, `02-system-flow.md`, `02-detectability-rubric.md`, `testbed-architecture.md`, `threat-attack-model.md`, `00-glossary.md`, `00-project-phases.md`, `00-repository-structure.md`, `00-action-items.md` A13, A18, A20, A26, A29, A32, A33 and A34, D3, D12, D13, D21 and D25 (pointer notes), `05-front-matter-pack.md`, `05-thesis-structure.md`, `01-thesis-citation-shortlist.md`, `iteration-11-findings.md`, `04-deployment-requirements.md`, `README.md`, `.gitignore`, `data/schema.sql`, `data/seed.sql`, `data/legacy/d25_candidate_set.sql`, `src/plausibility/`, `src/graph_model/__init__.py`, `src/api/main.py`, `src/optimizer/baselines.py` (docstring), `src/frontend/src/PlausibilityReview.jsx`, `src/frontend/src/Dashboard.jsx`, `src/frontend/src/App.css`, `scripts/`, `notebooks/plausibility_scoring.ipynb`, `sources.md` #40, #319, #328, #329, #357, #359–#376.*

**D27 — A fifth attack path, P5, runs through the Backup Control Switch, and PLC-02 stays off every path by the user's choice. Both decided on 4 October 2026, before any Filter 1 score existed.**
The user objected to D26's stated consequence that the Backup Control Switch "cannot pass": "we will not out a single asset … backup control switch even not connected play important part, and is subject to exploit".

**Claude's framing was wrong, and this is the correction.** D26 presented the switch's exclusion as a property of the asset. It was a gap in **P**.
- The switch is connected: DMZ Jump Host → switch → PLC-01 and PLC-02.
- `testbed-architecture.md` gives it exactly one purpose: "a second conduit tests whether your placement covers both routes to the same target". No path ever used it.
- ATT&CK for ICS lists **A0015 Switch** as an asset that 33 techniques target (#377, #378). VPNFilter is documented malware that sniffed ICS traffic from inside network devices (#379, #380).

**Why simply keeping the switch on the list would not have worked.** F credits only interceptions on modelled paths. A decoy on the switch would earn nothing, so the optimiser would never choose it. Random and centrality placement could choose it and score nothing for it, which would unfairly favour the proposed method. It would be included in name only.

**1. P5 is added (the user's choice, on Claude's recommendation).**

| Step | Asset | Tactic | Technique | Grounding |
|---|---|---|---|---|
| 1 | DMZ Jump Host | Initial Access | T0822 External Remote Services | #383; the 2015 Ukraine attack entered through the control-system VPN |
| 2 | Backup Control Switch | Lateral Movement | T0866 Exploitation of Remote Services | #382; Switch is a targeted asset |
| 3 | Backup Control Switch | Discovery | T0842 Network Sniffing | #381; VPNFilter "monitors ICS traffic" (#380) |
| 4 | PLC-01 | Impair Process Control | T0836 Modify Parameter | P1's verified step at the same PLC |

- *Route:* the testbed's existing edges.
- *Target:* PLC-01, because P1 reaches it by the primary route and the switch exists to test both routes to the same target.
- *Composition:* P5 combines documented techniques rather than replaying one campaign, as P3 does. That is stated in `threat-attack-model.md`.
- *T0855 Unauthorized Command Message* would fit step 4, but its page could not be fetched (#384), so the verified T0836 is used instead.

**Why D21 permits this.** D21 froze the paths "unless a documented defect emerges". The defect is documented twice over: the testbed's stated purpose was never modelled, and MITRE treats switches as targets.

**Why this is not D21's error in reverse.** D21 refused to add a path "solely to make [PLC-02] selectable". P5 does make the switch selectable, but as a consequence. The reasons are the documented ones above, and the choice of target follows the same stated purpose rather than any asset's selectability.

**2. PLC-02 stays off every path: option (a), the user's choice on Claude's recommendation.** PLC-02 is scored like every asset. Its Interaction is No because no modelled attack reaches it, and the thesis reports it as a plausible decoy site the modelled threats never reach: a finding about the threat model's coverage, not a silent removal.
- *(b) Include it anyway* was rejected. It would earn zero credit and unfairly favour the proposed method over the baselines.
- *(c) Give it a path* was rejected. No documented attack targets PLC-02 specifically, so a path would repeat D21's error.

**Effects, stated before any scoring.**
- |P| goes from 4 to 5.
- Three assets now lie on two paths each: the DMZ Jump Host (P2, P5), PLC-01 (P1, P5) and Engineering WS (P1, P4). D26's reason rule asks their reviewer for each path's level.
- P5 can meet up to three candidates, and two of them also sit on other paths. So the gain part of F is unlikely to stay modular, and greedy is unlikely to remain optimal by construction. That is a side effect, not the motive, and whether it holds depends on the review.
- The blind draw stands. It was made over the eight assets then on a path, before any scoring or AI output. P5 later put the switch on a path. Redrawing would create a second draw to choose between, which is worse than a recorded population that changed afterwards.
- `data/legacy/d25_candidate_set.sql` now removes P5 as well, because the pre-D26 numbers were measured on P1–P4. Those numbers still reproduce exactly.
- No evaluation result exists, and none changes.

**Implemented:**
- `data/seed.sql`: P5 and its four steps.
- `data/legacy/d25_candidate_set.sql`.
- `threat-attack-model.md`: the P5 section.
- `testbed-architecture.md`: the role and verification tables, and the PLC-02 and D26 notes.
- `formal-problem-definition.md` §3–4.
- `00-glossary.md`, `00-project-phases.md`, `02-system-flow.md`, `02-data-model.md`, `04-deployment-requirements.md`, and `00-action-items.md` A32.
- Pointer notes on D21 and D26.
- `sources.md` #377–#384.

*Status: confirmed, implemented and verified. With P5 removed, the legacy reproduction is identical to commit `1a93af9`'s output. The API lists P5's steps, and asks for per-path reasons on the three two-path assets. The prompt contexts show P5. All scratch test suites and the browser test pass.*

**D28 — Corrections from the 6 October full-text reads and from A2, other stale text, and two changes to P's step labels made before any Filter 1 score: P1 step 5's tactic and P2 step 1's technique. No number changes.**
On 6 October 2026 the user supplied full texts and printouts that had been out of reach: `sources.md` #29, #34, #250, #282 with #325, #315, #330, #347, #372 and #386–#389. Commit `bb9dd6e` logged what they say. This entry records what they overturn in the rest of the repository, and other stale text found while propagating them.
- The 6 October session planned it as "a new D28 correcting D5, plus notes on D2, D7, D10 and D18", and held it for the user's go-ahead.
- A check on 11 October found six more places that plan had missed, and building this batch found more. All are listed under item 8.
- The user started the batch on 12 October 2026, and chose T0822 for P2 step 1 on 13 October (item 7).

**1. D5's evidence is withdrawn: nothing in the repository supports weighting operational risk heavily.**
- #250 (D3O-IIoT, *Scientific Reports* 16:2389; #324) uses the reward r = 0.70·A + 0.20·D − 0.06·F − 0.04·C, where F is the paper's false-positive indicator, not this project's objective. That penalty carries the second-smallest weight, and the authors credit the low penalty weights with allowing "aggressive defense".
- The indicator is 1 when a deception action other than no-op is applied to benign traffic: a false alarm caused by the defender's own action.
- Removing the term cut mitigation, not precision. The attack-mitigation rate fell from 12.4 to 6.0, and the false-alarm rate fell too, from 2.0% to 0.9% (Table 6). So the ablation D5 quoted shows the term matters when present, not that it should weigh heavily. That alone withdraws "heavily".
- *Why the link to δ also lapsed, separately.* When D5 was written, §5 defined Risk(x) as the probability of legitimate OT traffic interacting with placed decoys, a false-positive notion, so citing #250 for δ fitted the text. The code never computed that: from the first commit it summed each placed decoy's detectability value. D20 rewrote the definition to match the code, as normalised detectability exposure, and D22 and D22a derived the values from a detectability rubric. From then on #250's term corresponded to Filter 1's malice fidelity, not to δ·Risk. No entry noticed that D5's evidence sentence had stopped applying.
- *What stands:* D5's method. The weights are justified by the parametric sensitivity sweep (#272). The default δ has been 1, equal to α, β and γ, in every commit, so no default ever implemented "heavily". The comparison grid is unchanged.
- *Where #250 still belongs:* as a precedent for a multi-term deception objective.
- *Known and unchanged: a departure from the brief.* The brief (§10) names this metric "false-positive/operational risk", so the false-positive reading is its own intent. In this project the δ term measures detectability exposure, and false positives are handled only by Filter 1's malice-fidelity gate (D26), not by a term in F. The term keeps the brief's name. The thesis should present the split as a deliberate departure from the brief's metric where the term first appears, in the abstracts; `05-front-matter-pack.md`'s drafting notes now say so.

**2. The criticality patent was misdescribed (D2).** The granted patent (#282, #325) adds its three factors, C(i) = α·l(i) + β·c(i) + γ·d(i).
- Its centrality is a degree-and-strength measure over packet-share weights. It mentions betweenness but does not use it.
- Its damage term, an asset's share of operational load, is the one §2's Damage(v) follows. That sentence stays.
- D2's "multiplied by" never matched the specification. Since the first commit Crit(v) has added SL, and multiplied only centrality by damage.
- The synthesis's "locality × centrality × damage" and §2's claim that betweenness follows "the pattern in source 282" misstate the source.
- This entry corrects descriptions only. Whether Crit(v) should take the additive form is A40, and what an edge weight means is A35. Both stay open.

**3. The Acalvio patent's claims also fix a position (D7; A29's claims half).** Independent claims 1, 19 and 20 of US 9,853,999 set the number of deception mechanisms from asset densities and from an attack probability derived from historical attacks, updated in real time. Dependent claim 6 deploys them "on or near the central node". In FIG. 13's example that is the node with the most incoming connections.
- The novelty claim holds at method level. The patent combines a count rule with one central-node rule. This project selects a set of positions by maximising a stated objective under a budget.
- The centrality baseline is the nearest analogue of the patented rule, and the thesis should say so when it presents that baseline.

**4. D10's open sub-item is closed (A4).** #315 is a Stackelberg game on decoy quality against quantity, which chooses decoy types greedily and has no network topology. It is not a placement competitor.

**5. D18's IEEE Xplore check is withdrawn.** It is recorded as made "via NFSU access". The NFSU library is not available to the user, who had said so in conversation before A2 recorded it, and IEEE Xplore is not reachable from Claude's environment (A33). The check is therefore treated as not made. Iteration findings 4 and 6 rest on the same premise and are marked.

**6. P1 step 5's tactic is Impact (A41), corrected under D21's defect clause.** MITRE lists T0832 Manipulation of View under Impact (#387). P1 step 5 had carried Inhibit Response Function since the threat model was written.
- *Why an entry:* the label is part of P, an evaluation input frozen since D21 "unless a documented defect emerges". This is such a defect, as P5's gap was in D27.
- *Effect, stated before any Filter 1 score could see it:* no number moves, because no term of F reads a tactic. Two inputs to Filter 1 change:
  - the HMI's card in Screen 3;
  - the scoring prompts of the three assets on P1, Engineering WS, PLC-01 and the HMI, because a prompt lists every step of each path through its asset.
- No blind card shows P1, and no blind asset's prompt includes it.
- *Order:* the batch must be pushed before the notebook runs, because Colab clones the repository. It also changes the seed, so the database is rebuilt before the blind cards are scored.

**7. P2 step 1 takes T0822, and P is frozen, as seeded, once the first blind card is scored.** "As seeded" means `data/seed.sql`, which is what the cards, the prompts and F read. `threat-attack-model.md`'s tables number some steps differently and include steps that were never seeded.
- *The change: the user's choice, on 13 October 2026, on Claude's recommendation.* P2 step 1 now carries **T0822 External Remote Services**, verified (#383) and already used at the same asset and tactic by P5 step 1. It had read "Network-perimeter entry", with no ID. MITRE's record for Industroyer2 maps no initial-access technique (#389), so P2's entry is now a composition grounded in Sandworm's 2015 attack, as P5's is. The threat model says so.
- *Why D21 permits it:* the threat model states that each path is "grounded in MITRE ATT&CK IDs verified directly against attack.mitre.org". A step with no ID fell short of that, and a verified ID was already in the log.
- *Effect, stated before any Filter 1 score:* no number moves. The DMZ Jump Host's card changes, and it is a blind card: its P2 step 1 now reads the same as its P5 step 1. The prompts of the two assets whose prompts show the step, the DMZ Jump Host and PLC-03 (RTU), change likewise, and PLC-03 is a blind card too. No blind card had been scored: the user confirmed on 12 October that none had, and scores them only after this batch.
- *Claude's error, corrected here:* the first draft of this entry called T1692.001 "the only candidate found" and missed T0822, and Claude's recommendation on 11 October to leave P2's steps alone rested on the same oversight. The independent review caught it.
- *Still without IDs:* P1 step 3, P2 step 2 and P3 steps 1–2. T1692.001 for P2 step 2 (#389) fails the primary-source rule, because its own page has not been read. The other three would each need a MITRE page verified. Of the four, only P2 step 2 appears on a blind card, PLC-03's.
- *Why freeze at the first blind-card score:* once scoring starts, a change would leave the reviewer and the model judging different steps.
- *The rule until the review is committed:* any change to P needs its own entry, and every card and AI suggestion showing the changed step is re-scored. A blind card cannot be re-scored blind, because its first answers are written once (D26). *[D30: the review restarted once, before any AI output existed. D30 records it and states the limitation.]* Its comparison also rests on the AI's prompt, which shows every step of P2, P4 and P5, the paths through the three blind assets. So a change to any step of those paths after the blind cards are confirmed voids the affected cards' agreement measure, and the entry must say so.
- Claude recommended freezing on 11 October 2026. The user started this batch on that basis on 12 October and chose T0822 on 13 October.

**8. Stale text corrected in the same batch.** None of it changes a number or an input. Most of it was found by the 11 October check and by an independent review of this batch, which had not seen it being written.
- *Heavy risk weighting:* `README.md`, `00-glossary.md` (False positive; Ablation study), `formal-problem-definition.md` §5, `research-synthesis-implementation.md` (its header note), `03-commercial-prior-art-analysis.md` §3, citation shortlist entry 16, `05-thesis-structure.md` §8, `sources.md` #324 and #326, iteration findings 4 and 5 (marked, not rewritten), and pointer notes on D5 (whose status now reads "confirmed in part") and D15.
- *Risk's definition:* `00-glossary.md`'s notation table still defined Risk(x) as the pre-D20 probability of legitimate traffic hitting a decoy, a false-positive term the objective no longer has. It now gives D20's normalised detectability exposure.
- *Criticality:* `formal-problem-definition.md` §2, the synthesis's header note, the prior-art analysis's criticality row, shortlist entry 35 (now with the patent's number, US 11,252,175 B2), and a pointer on D2.
- *Patent claims:* `03-commercial-prior-art-analysis.md` §2, §3, §4 and §6, the synthesis's header note, `00-action-items.md` A29, and pointers on D7 and D25.
- *Library access:* iteration findings 4 and 6, `sources.md` #266, #276 and #310, the shortlist's closing paragraph, `05-thesis-structure.md` §8, `00-workflow-and-rules.md`'s example of what the user handles, and a pointer on D18. That example now reads: papers and patents the user supplies as PDFs, asked for up front.
- *Citation details from the supplied texts:* shortlist entries 7 and 14 (the first author is A. L. Nguemkam), 15 (the GNN paper's authors, from A9) and 16 (D3O-IIoT's authors and venue), and `sources.md` #324's article number.
- *Greedy's guarantee:* shortlist entry 9 still gave plain greedy a (1−1/e) bound, the glossary's Submodularity entry still said the check was to be done, its Greedy algorithm entry implied submodularity alone gives greedy a guarantee, and D1 had no pointer to D20 and D23. All four are corrected.
- *Earliness:* the glossary still described Early(x) in its pre-D20 form, a mean over intercepted paths, as "not a bug".
- *Iteration 11's dropped claim:* shortlist entry 26 still said Filter 1 "partially addresses" the ICS-matrix gap, and the synthesis still advised adapting the rubric "to the MITRE ATT&CK *ICS* matrix specifically" (now its header note's item 6). Its item 7 marks the Jay distinctions, long since confirmed against the full text.
- *Filter 1 pre-judgements:* three glossary entries (Plausibility, Jump host, OT DMZ) stated how decoys at particular testbed asset types or zones would score. They are reworded neutrally under D26's rule that nothing written before scoring may serve as an expected answer. This entry does not repeat what they said.
- *Build descriptions:*
  - `02-prototype-architecture.md`: the module list, and the route table. No `run_metrics` table exists, the damage column is `damage_score`, and three listed routes are not built.
  - `02-ai-role.md`: `run_metrics`, and a worked example that put Engineering WS-2 on P1 and PLC-02 on P1 and P2. The example is now marked as showing shape only.
  - `02-data-model.md`: `/graph`'s Cytoscape.js, `/optimize`'s return value, two unbuilt routes, and a sentence calling every other route read-only.
  - `testbed-architecture.md`: Cytoscape.js, and the claim that every path crosses Supervisory→Control, which P2 and P5 contradict (A38). `formal-problem-definition.md` §2 makes a similar claim and now carries a pointer to A38.
  - `02-optimization-formulation.md` §2: |P| = 3.
  - `src/graph_model/__init__.py`: a docstring saying nothing in the module writes, and a comment calling the placeholder SL-by-level mapping "IEC 62443's usual convention". #330 does not support that, and argues against high SL targets for the embedded devices at the bottom of the Purdue model. Comments only; the values are unchanged and remain A37's question.
- *Thesis-facing:*
  - `05-front-matter-pack.md`: the iteration and source counts, five methods rather than four, the figure and table lists through P5, and drafting notes that its evaluation sentences describe the finished thesis and that "operational risk" departs from the brief's metric (item 1);
  - `05-thesis-structure.md`: TA-1's date, the normalisation gate that D20 closed, A15 among the gates, and §8's open items.
- *The path set and its labels:* `00-glossary.md` still gave P as {P1, P2, P3} in two places and used three paths in its Coverage example, which D27's update had missed. Its Tactic entry omitted Execution, which two seeded steps use, and its notation row for Cost(x) omitted D25's divisor.
- *The README's D15 sentence* had the order of D15's run reversed, as well as crediting D5's heavy weighting. Its next paragraph said greedy "still" chose the DMZ Jump Host alone after D19; D19 records that it "now" did.
- *Counts:* the shortlist's "322 entries" and "roughly 280".
- *Reference style:* the shortlist wrote its own entry numbers with `#` in six places, which rule 3's check reads as source citations. They now read "entry N".
- *Trackers:* `00-action-items.md` (A4, A8, A29, A32, A38, A40, A41, and a new A42 for D18's name checks) and `00-project-phases.md`.

**Effect on results.** None. No evaluation result exists, and no input to F changed. *Verified on 12 October 2026 by comparing outputs before and after the batch:*
- With the legacy set loaded and `--legacy-d25` passed, `run_comparison.py`, `sweep.py --sens` and `structure_check.py` print output identical to the output before the batch.
- On the default seed L is empty, and all three scripts still refuse to run, with identical messages.
- The scoring prompts differ in exactly five lines. P1 step 5's tactic changes in the prompts for Engineering WS, the HMI and PLC-01, and P2 step 1's technique in those for the DMZ Jump Host and PLC-03 (RTU).
- `GET /candidates` differs in exactly three fields: P1 step 5's tactic on the HMI's card, and P2 step 1's technique ID and name on the DMZ Jump Host's card, a blind card not yet scored.
- `GET /attack-paths` shows both changes too, and nothing else in it changes. No screen calls that route at present.

*Status: confirmed, implemented and verified as above. Reference: `data/seed.sql`, `threat-attack-model.md`, `02-data-model.md`, `formal-problem-definition.md` §2 and §5, `research-synthesis-implementation.md`, `03-commercial-prior-art-analysis.md`, `01-thesis-citation-shortlist.md`, `00-glossary.md`, `README.md`, `02-prototype-architecture.md`, `02-ai-role.md`, `testbed-architecture.md`, `02-optimization-formulation.md`, `src/graph_model/__init__.py`, `05-front-matter-pack.md`, `05-thesis-structure.md`, `iteration-4-findings.md`, `iteration-5-findings.md`, `iteration-6-findings.md`, `00-workflow-and-rules.md`, `00-action-items.md` A4, A8, A29, A32, A38, A40, A41 and A42, `00-project-phases.md`, D1, D2, D5, D7, D10, D15, D18, D21 and D25 (pointer notes), `sources.md` #28, #29, #34, #229, #236, #250, #266, #272, #276, #282, #310, #312, #315, #323–#326, #330, #347, #353, #383, #387 and #389 (update notes added to #266, #276, #310, #324, #326 and #383).*

**D29 — The development environment is pinned, and a setup script builds it once. One `.venv`, built by uv, holds Python 3.13, every package at an exact version with checksums, and Node.js. The user's choices, 14 October 2026. No number changes.**
*[D50, 30 November 2026: superseded in part. The pinned Python is now 3.14; the lock is unchanged.]*
While setting up a fresh clone, the user asked for two things.
- **A pinned environment:** "a venv in which we use a different python version", one that "includes all required environment dependency that includes node".
- **A static, one-time setup:** "I want static one time setup with venv creation and setting up. It would be better if it can done with any script running".

Until then the environment was whatever each machine had:
- `requirements.txt` gave only minimum versions;
- the Python version was the machine's own;
- Node.js was a separate install.

**1. Why it matters for the evaluation, not only for setup.**
- **Unpinned installs drift.** On 13 October 2026 the same `requirements.txt` installed NetworkX 3.4.2 on Python 3.10, 3.6.1 on 3.11 and 3.7 on 3.13. `compute_centrality` runs on NetworkX, and #385 was read from 3.6.1.
- **No number has moved yet.** The legacy sweep printed identical output on all five Python versions tested, 3.10 to 3.14. But nothing held it there.
- **The Python version mattered too.**
  - OR-Tools has no package for Python 3.15 (#358), so a fresh install on the newest Python fails outright.
  - Python 3.9 installs, but the API fails to start.
- **Claude's reasoning.** The project's evaluation-integrity rule freezes the methods before Phase D. The libraries the methods run on are part of them, so the environment is frozen with them.

**2. What is pinned.**
- **`.python-version`: `3.13`.** uv creates `.venv` with it, downloading it if the computer lacks it.
- **`requirements.txt`:** the direct dependencies with minimum versions. It now includes `nodejs-wheel>=22.12`, the newer of Vite 8's two Node minimums.
- **`requirements.lock`:** generated by `uv pip compile requirements.txt --universal --python-version 3.13 --generate-hashes`.
  - It pins 32 packages, including Node.js 24.19.0 through `nodejs-wheel`.
  - It records a SHA-256 checksum for every file.
  - One file covers Windows, macOS and Linux through environment markers: uvloop is skipped on Windows, and tzdata is installed only there.
- **`package-lock.json`** already pinned the JavaScript packages, and is unchanged.
- **The Colab notebook is unaffected.** It runs in Colab's own environment, with the pins D26 gave it.

**3. The setup script, `scripts/setup.py`.** It is run once per clone with `uv run scripts/setup.py`, the same command on every operating system, and works through four steps.
- **Environment.** It creates `.venv` with Python 3.13, or replaces one with another Python version. It then makes `.venv` match the lock exactly, and uv checks every checksum.
- **Database.** It builds the database only if none exists, and never changes an existing one, because that holds the user's confirmations.
  - It builds a fresh copy in memory from `schema.sql` and `seed.sql`, and compares the seeded tables with the copy on disk.
  - It ignores confirmations and the scores the code writes back into `assets`.
  - A database built before a schema or seed change, or read in the wrong encoding, gets a warning that points to the export, rebuild and restore procedure.
- **Frontend.** It runs `npm ci`, using the Node inside `.venv`.
- **Checks.** It checks the versions, the backend's imports, the database, and a frontend build. `--check` runs the checks without changing anything except the frontend's build output.
- **Static by design.** It runs only when the user runs it. Following a lock change after a pull means running it again on purpose.

**4. Options considered.** On 14 October Claude set out A to D, and the user chose A. Claude then proposed E, and the user rejected it in favour of the setup script.
- **(A) uv with the lock: chosen.** Verified on Linux. A dry run found ready-made builds for Windows and macOS.
- **(B) The same lock in a plain venv,** with a Python 3.13 the user installs. Kept as the setup guide's fallback.
- **(C) pixi or conda,** which manage Python and Node from conda-forge. Not tested. conda-forge (conda.anaconda.org and prefix.dev) was unreachable from Claude's environment on 14 October 2026, so neither option could be verified.
- **(D) Pin only the Python packages, and install Node from nodejs.org.** This avoids an unofficial Node build, but keeps Node a separate install.
- **(E) uv's project mode (`pyproject.toml` and `uv.lock`): rejected by the user.** Here every `uv run` creates and updates `.venv` from the lock.
  - *Tested on 14 October.* It created the environment on first use, and followed a lock change on the next run.
  - *Its hazard.* A plain `uv run` also rewrites the lock when the dependency list is edited.
  - *The user's decision.* The user rejected it the same day: "It creates problem for user". The setup script in item 3 replaces it.

**5. The trade-off accepted with A: Node.js comes from an unofficial build (#391).**
- `nodejs-wheel` repackages Node.js for PyPI. One maintainer publishes it, not the Node.js project. basedpyright depends on it.
- Node serves only the screens, through the Vite dev server and build, and never the evaluation.
- Switching to the official installer later means removing the `nodejs-wheel` line and regenerating the lock, under item 6.

**6. The rule from now on.**
- The lock changes only through a decisions-log entry that states the effect. The setup script, step 6 of `04-setup-guide.md` and the legacy reproduction are re-run before and after.
- It does not change between the freeze before Phase D and the end of Phase D.
- If a change is forced, for example by a security fix, the entry says which results it touches, whether the effect is favourable or not.

**Effect on results.** None. *Verified on 14 October 2026 from fresh clones with the batch applied, using uv 0.13.1 on Linux:*
- **Legacy reproduction unchanged.** With the legacy set loaded and `--legacy-d25` passed, `run_comparison.py`, `sweep.py --sens` and `structure_check.py` print output identical to the unpinned run of 13 October at commit `d490df7`. This held both in an environment built by hand and in one built by the setup script.
- **Refusals unchanged.** On the default seed, all three scripts refuse with the same message.
- **Screens unchanged.** Screen 3 shows the expected header and cards, served by the Node inside `.venv`.
- **The setup script's recovery cases.** These behaved as described:
  - re-runs, which left the database byte-for-byte unchanged;
  - `--check`;
  - a package removed by hand;
  - a `.venv` made with Python 3.12;
  - a database built from an older seed, and one read as cp1252, both warned about and left untouched;
  - a database holding a confirmation and the code's written-back scores, which raised no false warning;
  - a run with uv missing, which stops with instructions.
- *Not verified:* runs on Windows and macOS.

*Status: confirmed by the user (option A, and the setup script, 14 October 2026), implemented, and verified on Linux as above. Reference: `.python-version`, `requirements.txt`, `requirements.lock`, `scripts/setup.py`, `.gitignore`, `README.md` (Running it and the layout table), `04-setup-guide.md`, `04-deployment-requirements.md`, `02-prototype-architecture.md` §5 (a pointer note), `00-repository-structure.md`, `sources.md` #358, #391 and #392.*

**D30 — The Filter 1 review restarts on a fresh database, under route A. The testbed gets a written operating profile, which each card and its asset's AI prompt both show, and four connections are added to E. The user's choices, 17–19 October 2026. No recorded number changes.**
A32 step 2, scoring the three blind cards, began on 14 October 2026. Three things surfaced in it.

**1. The cards were filled twice before this restart, and both fillings were discarded.**
- *14 October:* placeholder entries, made while trying the screen. The database was deleted the same day.
- *17 October:* all ten cards, before any AI output existed, with levels the user chose and reasons drafted with an AI writing tool from the user's points. It was not exported or committed.
- *The user's decision, 18 October 2026:* "We are working on fresh start. No referencing to the all 10 path data provided by me earlier."
- *How it is applied:* neither filling is used anywhere, not as a record, a comparison or a fallback. This entry records only that they existed, not what they contained.
- *The safeguard:* a database built before D30 cannot carry anything over (item 7).
- *Why record them at all:* the thesis presents the blind cards' answers as first answers, given before any AI answer. They are the first answers on the fresh database, and no output from the scoring model (Qwen) existed before them. But the reviewer had chosen levels for these cards once before, and had read AI-drafted reasons for them. Item 6 states the limitation.

**2. Route A stands (D26).**
- On 17 October Claude called the all-ten scoring "a plus". That was its own earlier preference for route C coming back, against D26's recorded decision.
- The user restated route A on 18 October: "I want ai to first decide and them human to to varify." Claude withdrew the remark.
- The user chose to send the seven non-blind cards back through route A. They wait for the notebook's suggestions, and the user reviews them after the import.
- The three blind cards are scored by the user alone, in their own words, before the notebook runs.

**3. The setup the cards needed did not exist.** The user, on 18 October: "in order for to answer the or provide input in card we need to establish the set-up which is currently missing." Claude checked what the repository defined, against `data/seed.sql` and `testbed-architecture.md`:
- **Defined:**
  - each asset's name, type, zone and Purdue level;
  - 14 connections;
  - the five paths;
  - one line of software per VM.
- **Not defined:**
  - any asset's services;
  - the routine activity that reaches any asset, which §4's convention 5 asks the reviewer to name;
  - 9 of the 14 protocols;
  - anything about the four graph-only assets beyond one line each.
- **The card showed less than the prompt.** D26 gave the model each asset's connections "for criterion 4" and every step of its paths "for criterion 2" (`02-ai-role.md` §8). Screen 3's card showed neither, only the asset's own steps. Until now the reviewer would have judged from less than the model.
- **Two paths moved between assets with no recorded connection:**
  - P3, from the OT Firewall to Engineering WS-2;
  - P4, between Engineering WS and the Historian.

  §3 does not require paths to follow E, so no rule was broken, but the network and the paths disagreed.
- **Options set out by Claude on 18 October.** The user chose (a).
  - **(a) A written operating profile, held in the seed and shown to both the reviewer and the model: chosen.**
  - (b) The network view in Screen 3 (A34): deferred, since (a) puts the connections on each card.
  - (c) Building the VM testbed first (A21): not made a precondition. The rubric judges positions in the modelled network, and a written profile describes those fully.

**4. The operating profile.**
- **What it holds.**
  - Three plant-wide facts.
  - For each of the ten assets on a card: its role, what it runs, and the routine activity that reaches it.
  - The eight blank protocols, filled in. The Attacker's connection, and the firewall rule G4 adds, carry none.
- **Where it lives.** `data/seed.sql` (`plant_facts`, `asset_profiles`, `edges`) is the only copy.
- **One source for both readers.**
  - Screen 3's cards and the scoring prompt are built by the same function, `asset_context` in `src/plausibility/prompt.py`. Each card now also shows the connections and every step of each path through the asset. A card shows exactly the facts its asset's prompt receives.
  - The reviewer sees all ten cards on one screen, and designed the testbed, so can know more than one prompt shows. A fact about a connection is therefore written into the profiles of both assets it joins. This was checked for every connection: for example, the firewall rule appears on the OT Firewall's and Engineering WS-2's profiles, and the switch's failover test on the switch's, both PLCs' and the jump host's.
- **What it may not hold.** Facts only: no judgement about decoys and no rubric level. Two checks ran over the stored text:
  - a word check for evaluative terms;
  - after the independent review, a check for wording that echoes Table 1's level definitions.
- **Completeness, checked against convention 5's example list, because convention 5 now says the profile settles which of these happen in this plant:**
  - **Scans:** the plant runs none of its own, and the internet's reach the firewall.
  - **Historian data collection:** from the HMI, which polls the PLCs and the RTU.
  - **Engineering and vendor maintenance sessions:** at the Engineering WS, Engineering WS-2, the jump host, the RTU and the switch.
  - **Backups:** the weekly PLC program backups and the Historian's nightly archive.
  - **Time synchronisation:** the RTU takes IEC-104 clock commands from its master, the HMI (G3). No other time service is modelled.
- **Who wrote it.**
  - Claude drafted it from `testbed-architecture.md`, `threat-attack-model.md` and `data/seed.sql`.
  - Claude had seen the discarded 17 October answers, which were pasted into the conversation, before drafting. It did not draw on them, and every choice that bears on routine activity is listed below with its alternatives, so a reader can judge.
  - **From the repository:**
    - the firewall's role and pfSense;
    - the jump host's "Linux, minimal services" and "patch-relay stand-in";
    - the engineering workstations' software;
    - the HMI's Node-RED dashboard;
    - OpenPLC on PLC-01 and PLC-02;
    - PLC-02 as a second controller;
    - the RTU's IEC-104 and breaker operation (P2);
    - the switch as "an alternate conduit into PLC-01/02";
    - the Historian as a modelled node in the OT DMZ;
    - the five protocols already recorded.
  - **Claude's proposals:** everything else.
- **Three choices, each with its alternative:**
  - **Network scanning in normal operation:** none, the monitoring being passive, chosen; or a quarterly asset-inventory scan from the Engineering WS.
  - **The firewall rule to Engineering WS-2:** left over from an earlier setup, with no scheduled traffic, chosen; or a vendor's remote support for Engineering WS-2 in maintenance windows.
  - **The Backup Control Switch:** a standby route, carrying traffic only in a quarterly failover test from the DMZ Jump Host, chosen; or the vendors' maintenance route to the PLCs.
  - The draft also settled the Engineering WS as Windows 10/11, where `testbed-architecture.md` allowed "Windows 10/11 or Linux".
- **Confirmation.** The user confirmed the whole draft on 19 October 2026 ("ALL OK"), with no changes. After the independent review (item 7), twelve profile lines were reworded, with the facts and choices unchanged. The user confirmed them on 21 October 2026 ("ok").
- **The rules change with it,** and the prompt's rules carry the same text:
  - §4's convention 6, *this plant*, is new;
  - convention 5 now names the benign activity "as the operating profile describes it";
  - convention 4's card shows the full paths.

**5. Four connections are added to E.** The user's choices of 19 October 2026, as Claude recommended:
- **G1, HMI → Historian (OPC UA):** the Historian's data source. No control asset sent it data.
- **G2, Engineering WS → Historian (HTTPS):** engineers' trend queries, and the connection P4's moves use.
- **G3, HMI → PLC-03 (RTU) (IEC-104):** the RTU's master, which polls it. Only the DMZ Jump Host connected to it.
- **G4 (i), OT Firewall → Engineering WS-2 (no protocol):** the left-over firewall rule, which P3's move uses. Option (ii), stating instead that P3 uses a route the model does not record, was not taken.
  - In zone terms the connection crosses the existing OT DMZ→Supervisory conduit, so no conduit row changes, and ConduitSL does not move.
- **No step of P changed.** Since D30, every move between consecutive steps uses a recorded connection, in one direction or the other.

**6. Limitations, stated for the thesis.** These are facts the user stated or the record shows:
- before the fresh start, the reviewer had chosen levels for all ten cards once, the three blind cards included;
- the reviewer had read AI-drafted reasons, written from the reviewer's own points, for those cards;
- the reviewer may earlier have read AI-drafted design text about candidate sites;
- the operating profile is a declared design, not measured traffic. It was drafted by an AI (Claude) that had seen the discarded answers, and confirmed by the reviewer. Its choices about routine activity were made after the 17 October filling.

**7. Independent review, and what it changed.** A separate agent reviewed the batch on 19 October 2026, without having seen it produced. Everything functional passed its checks. It found one High, five Medium and four Low issues, and all were fixed before handover:
- **High: a pre-D30 database could be carried over.** The general rebuild procedure (export, rebuild, restore) would have written the discarded answers, the write-once blind ones included, into the fresh database. The fix:
  - a database built before D30 is now refused by the setup script, which says to delete it and not restore it;
  - the backend refuses it too, with the same message, which Screen 3 shows;
  - the export refuses it;
  - every review record and every AI suggestion now carries a hash of the facts its card showed (`context_sha256`), and the restore and the import check it. The word "fingerprint" is avoided, because in this project it means telling a decoy from a real asset (Filter 2).
- **Medium:**
  - the limitations understated the blind cards' history, and statements in D26, D28, §4 and `02-ai-role.md` needed pointer notes;
  - "identical facts" holds per card, not per screen, so connection facts are now written on both assets;
  - the profile contradicted itself and E in five places (scans, "single entry point", the failover traffic's source, the route of updates, the firewall rule's conduit);
  - the effect statement was incomplete, and the new edges' weights were unexplained;
  - the choices that feed criterion 4, their alternatives and the drafter's prior exposure were not recorded, and three lines echoed Table 1's wording.
- **Low:** stale text in six places; the prompt's label for the plant facts; error messages on a stale database; and nothing linking an AI suggestion to the facts it was made from.
- **Found while verifying the fixes:** Screen 1 drew an error reply as if it were a graph. When the backend refused a database, the whole app went blank. It now shows the backend's message.
- **A second pass,** by the same reviewer on the fixes, found two more Medium issues and five Low ones. All were fixed:
  - **Medium: the hash check was all-or-nothing.** One card whose facts changed made the restore refuse the whole record, blind answers included, although D28's rule re-scores only the cards a change affects. It also gave its refusal only after the database had been deleted.
    - The restore now checks per card, and refuses by name any card holding answers or an AI suggestion whose facts have changed.
    - `--skip-changed`, for use only when a decisions-log entry authorises the change, restores everything else and leaves those cards unscored.
    - A new `check` command runs every restore check against a database built in memory, before anything is deleted.
    - The import works the same way.
  - **Medium: Claude's weight-sensitivity statement was false.** It said the weights of G1 and G2 change no ranking between 0.5 and 2.0. Claude had varied the two together, and their effects cancel. *Effect on results* now gives the measured thresholds.
  - **Low:**
    - The rule that a connection's facts sit on both its assets failed for G1, G2 and the VPN connection. The HMI, Engineering WS, OT Firewall and DMZ Jump Host profiles now name them. Checked for every connection.
    - The completeness note wrongly said no asset serves time.
    - Stale text in three files.
    - The restore crashed, without a message, on a database built before D30.
    - "Fingerprint" was renamed to context hash.

**Freeze.** The operating profile and the connections freeze at the first blind-card score on the fresh database, under the rule D28 set for P. P itself is unchanged.

**Effect on results.** No evaluation result exists on the new candidate set, so none moves.

*Measured on 19 October 2026 with the current code, on the confirmed seed:*
- **Crit:** no asset moves by more than 0.002.
- **Betweenness:**
  - DMZ Jump Host 0.156 → 0.111;
  - Backup Control Switch 0.067 → 0.044;
  - Engineering WS 0.033 → 0.017;
  - Engineering WS-2 0.011 → 0.033;
  - HMI 0 → 0.006.
- **Ranking, in two places:**
  - Engineering WS-2 moves above Engineering WS, because of G4;
  - the HMI rises from the zero tie to above the Historian and the PLCs, because of G1.

  The centrality baseline ranks candidates by this number, so either change alters its pick whenever the budget falls between the two.
- **The weights are placeholders.** The four new edges take the seed's default weight, 1.0, as placeholders under A35, the open question of what an edge weight means. The ranking depends on them.
  - *The HMI's place:* at equal weights, two shortest routes from the DMZ Jump Host to the Historian, through the HMI and through the Engineering WS, share the credit. Any difference between G1's and G2's weights hands it all to one route.
  - G1 alone at 1.25 or more, or G2 alone at 0.75 or less, returns the HMI's betweenness to 0 and the HMI below the Historian.
  - On a grid of 0.5 to 2.0 for both, 21 of 49 pairs change the ranking.
  - *The Engineering WS / Engineering WS-2 order:* it returns to the original once G4's weight exceeds about 1.5. The flip falls between 1.5 and 1.6.
  - *Measured* on 19 October 2026 by Claude, and independently by the reviewer.
- **Legacy reproduction unchanged.** `data/legacy/d25_candidate_set.sql` now also removes the four added connections. With it loaded and `--legacy-d25` passed, `run_comparison.py`, `sweep.py --sens` and `structure_check.py` print output identical to commit `1af1333`'s.

*Status: confirmed by the user: the profile and G1–G4 on 19 October 2026 ("ALL OK"), and the post-review rewording on 21 October 2026 ("ok"). Implemented and verified.*
- *Implemented and verified on Linux after the review's fixes:*
  - the setup script on a fresh copy, and its refusal of a database built before D30;
  - the API, including its refusal of such a database;
  - the prompt's text, and the scoring loop against a stand-in model;
  - Screens 1 and 3 in Chromium, on a current database and on one built before D30;
  - the confirm, export, restore and import round trip;
  - the context hash: a record or a CSV without one is refused whole, and a changed card is named and refused, or skipped with `--skip-changed`;
  - the dry-run `check`, which changes nothing;
  - the legacy reproduction.
- *Reference:*
  - data and code: `data/schema.sql`, `data/seed.sql`, `data/legacy/d25_candidate_set.sql`, `src/plausibility/prompt.py`, `src/api/main.py`, `src/frontend/src/PlausibilityReview.jsx`, `src/frontend/src/Dashboard.jsx`, `src/frontend/src/App.css`, `scripts/setup.py`, `scripts/review_io.py`, `scripts/import_plausibility_scores.py`;
  - specification: `formal-problem-definition.md` §3–4, `02-ai-role.md` §8–10, `02-data-model.md`, `02-prototype-architecture.md` §2–3, `02-system-flow.md`, `testbed-architecture.md`, `threat-attack-model.md`;
  - guides and trackers: `00-glossary.md`, `00-action-items.md` A32 and A35, `00-project-phases.md`, `04-setup-guide.md`, `README.md`. The last also gets the frontend command split onto two lines, because Windows PowerShell 5.1 rejects `&&`;
  - pointer notes on D26 and D28.

**D31 — A32 step 4: Filter 2 scores for the five assets that passed Filter 1 for the first time, and the first run on the reviewed candidate set. The run is pre-freeze: A35–A38 and A40 are still open, by the user's choice of 26 October 2026.**

**1. Where A32 stood.** Its steps up to the export are done and committed.
- *Blind cards:* scored first, on the fresh database, before any AI output existed (commit `79830f7`).
- *AI first pass (A20):* one run of `notebooks/plausibility_scoring.ipynb` in Colab on 24 October 2026, generated at 19:29:20 UTC from commit `79830f7`.
  - Model: Qwen3-14B at revision `40c069824f42`, in 4-bit nf4, with greedy decoding, on a T4. All ten cards parsed on the first attempt.
  - A second run in the same session could not load the model, because the first copy was still in GPU memory, and produced no output. The first run is the only one. Its files are `data/review/ai_suggestions.csv` and `data/review/ai_raw_outputs.jsonl`.
- *Review:* all ten cards confirmed and exported (`cda4c98`). Engineering WS-2's Interaction answer was then set to match its written reason (`a986abd`).
- *Filter 1 result:* nine assets pass. PLC-02 fails by the path rule, as known in advance (D26, D27).

**2. What the review measured, reported as counts (D26).**
- *Blind cards, first answers against the AI's suggestions:* 7 of 12 answers agree.
  - All 5 disagreements are the AI one level higher than the reviewer: Feasibility on all three cards (Yes against Mostly Yes), and Malice fidelity on the DMZ Jump Host and the Historian (Mostly Yes against Mostly No).
  - The reviewer kept every first answer as final after seeing the AI's.
- *The seven pre-filled cards:* the reviewer kept 25 of the AI's 26 answers. The one change is Engineering WS-2's Interaction, from Mostly No to Mostly Yes. Its reason: the leftover firewall rule exposes the workstation to the outside, which the AI's reason contradicted. Per D26, this acceptance rate is reported as a limitation, not as evidence that the AI is accurate.
- *Three cards are not a sample.* The blind measure rests on three cards and twelve answers. D30's limitation stands: the reviewer had scored these cards once before the restart.

**3. A disclosure: Claude's part in three of the reviewer's reasons.** On 25 October 2026 the reviewer asked Claude for help with the three non-blind cards that required a written reason. Claude is the AI assistant used to develop this project, not the scoring model. The three are Engineering WS and PLC-01, which lie on two paths each, and Engineering WS-2, whose AI answer was Mostly No.
- Claude declined to discuss the blind cards, and did not discuss them.
- For the three cards, Claude explained each path, gave its own reading of each path's Interaction level, and drafted reason text. The reviewer adopted all three drafts unedited.
- On Engineering WS-2, Claude argued that the scoring model's reason contradicted the plant facts and leaned to Mostly Yes. The reviewer changed the answer to Mostly Yes and adopted Claude's reason for that change.
- So on those three cards the record shows the reviewer accepting a second AI's reading, not an independent human check. The levels on Engineering WS and PLC-01 equal the scoring model's. Engineering WS-2's differs from it by the one change above.
- Claude offered the alternative of rewriting the reasons in the reviewer's own words, and said that keeping them meant recording this disclosure. The reviewer kept them because of the time available before the midsem.

**4. The five Filter 2 scores (A32 step 4).** Five assets entered L for the first time and had no D22a score, so the candidate loader refused to run (D26).
- *Who decided:* Claude scored them on 26 October 2026, after re-reading #352's full text. The user accepted all five the same day, choosing the anchor for each of the two least-grounded ones.
- *How:* by the rubric's formula, risk = 0.4·E + 0.3·P_req + 0.3·A, with each asset anchored to the already-scored asset of the same or nearest type.

| Asset | Zone | E | P_req | A | risk | Basis | Confidence |
|---|---|---|---|---|---|---|---|
| Engineering WS | Supervisory | 0.5 | 0.6 | 0.6 | 0.56 | Same type and zone as Engineering WS-2 | Verified consistent with D22a |
| PLC-01 | Control | 0.2 | 0.9 | 0.9 | 0.62 | Same type (OpenPLC) and zone as PLC-02. #352 §5.2: one Modbus request, or one scan, separates PLC honeypots from real PLCs | Verified consistent with D22a |
| PLC-03 (RTU) | Control | 0.2 | 0.9 | 0.9 | 0.62 | An ICS field device, so #352 §4.9's ICS/OT finding applies. #352 names neither RTUs nor IEC-104, so this is an extension | Likely |
| OT Firewall | OT DMZ | 0.9 | 0.7 | 0.7 | 0.78 | #352 does not discuss firewalls. Anchored to the HMI: the attacker-facing surface is a web management interface, which endpoint checks and default TLS certificates expose early (§4.4, §6.1) | Unconfirmed |
| Backup Control Switch | Control | 0.2 | 0.9 | 0.7 | 0.56 | #352 does not discuss switches. Its one interface is SSH, which a single connection fingerprints (§5.2, HASSH; §6.2, default OpenSSH versions). Artifacts anchored to the HMI's one emulated interface | Unconfirmed |

- *Alternatives the user rejected:*
  - the OT Firewall scored as a real-OS decoy, like the DMZ Jump Host: P_req 0.6, A 0.5, risk 0.69;
  - the switch scored like the PLCs: risk 0.62.

  Neither alternative changes any placement on the comparison grid (item 6).
- *Arithmetic:* all ten values were recomputed in code from their factors and match the seed.

**5. Two gaps in the rubric, found while scoring and not changed (A43).**
- *Artifact exposure has no stated scale.* `02-detectability-rubric.md` §2 gives numbers for E and P_req, but A's values were set by reasoning per asset type. The five new A values are anchored to the existing ones, not derived from a formula.
- *Exposure is zone-only.* D30's leftover firewall rule (G4) exposes Engineering WS-2 to the outside, which E's zone rule does not see. Scored at the OT DMZ's exposure, WS-2's risk would be 0.72, not 0.56. *Measured:* no placement on the comparison grid changes either way.

**6. The first run on the reviewed set, pre-freeze.** *Verified by `scripts/run_comparison.py`, `scripts/sweep.py` (also with `--sens`) and `scripts/structure_check.py`, on a database rebuilt from this batch's seed with the committed review restored.*
- *What is open.* This is the first time any result on this candidate set has been seen. Five inputs are still open:
  - A35, edge weights;
  - A36, path targets: CritProt still weights P1 by the HMI, its last step;
  - A37, the placeholder criticality inputs;
  - A38, the OT DMZ–Control conduit;
  - A40, the criticality formula's form.
- *The instance is no longer trivial.* L has nine members, every path meets at least two candidates, and the gain part g is not modular (1,584 violations). D25's Finding 1, that greedy is optimal by construction, no longer holds.
- *Structure:* F is submodular and not monotone (1,168 monotonicity violations). Distorted greedy's preconditions all hold, so γ = 1.
- *B = 3, default weights:*
  - Greedy, distorted greedy, the exact MILP and exhaustive search all place the DMZ Jump Host, Engineering WS and the OT Firewall: F = 2.1108, Coverage 1.00, Early 0.69, CritProt 1.00, Risk 0.51, Cost 0.75. Every path is intercepted at its first step.
  - Centrality places the Backup Control Switch, the DMZ Jump Host and the OT Firewall: F = 1.0473, Coverage 0.60.
  - Random averages F = 1.1838 (s.d. 0.3875, 30 trials).
- *Declared grid, 20 cells:*
  - Greedy against centrality: 16 wins (10 swap, 6 decline) / 4 ties / 0 losses, resting on 6 distinct placement disagreements.
  - Greedy equals the exhaustive optimum in 20 of 20, and the MILP is exact in 20 of 20.
  - Distorted greedy is below plain greedy in 0 of 20.
  - The smallest rounding margin is 12,580 units, against a bound of 19.
- *§8's clause 2 holds in 19 of 20.* It fails at B = 1, δ = 3, which is a swap, not a decline. Greedy takes Engineering WS (risk 0.56) instead of the DMZ Jump Host (0.69), with the same coverage and lower CritProt (0.37 against 0.45).
- *Sensitivity sample (`--sens`):*
  - 15 to 18 wins, and no loss, in every sampled grid;
  - greedy equals the optimum in every sampled grid;
  - the MILP is exact in all 68 sampled configurations;
  - clause 2 holds in 17 to 20 of 20.
- *What centrality does here.* It ranks by betweenness alone, so it spends picks on positions that cover the same paths. At B = 4 it places the OT Firewall and Engineering WS-2, both only on P3, and the switch and the DMZ Jump Host, both on P5. It never reaches more than three of the five paths.

**7. What the thesis may claim from this (D25's claim rule).**
- The instance is non-trivial, so greedy matching the exact optimum in every cell is a finding, for this one instance of nine candidates only. Broader search-quality claims need a family of instances (A12).
- "0 losses" is still implied by optimality. It says nothing about whether F is a good objective; that needs A12's criterion outside F.
- Nothing here is a Phase D result, because the inputs are not frozen.

**8. Why pre-freeze, and the order from here.** With the midsem on 28 October 2026 and one evening left, the user chose on 26 October to run before settling A35–A38 and A40, and to settle them after the midsem, before the freeze.
- *Claude's recommendations, given in conversation earlier the same day, before this run:*
  - A35: unweighted betweenness;
  - A36: an explicit target per path. P1 PLC-01, P2 PLC-03 (RTU), P3 Engineering WS-2, P4 the Historian, P5 PLC-01;
  - A37: the guide's call;
  - A38: record the conduit;
  - A40: the additive form, with weights 0.4 / 0.2 / 0.2 / 0.2.

  They are recorded in `00-action-items.md` in this batch.
- *The rule for each:* each decision, whichever way it goes, gets an entry stating its effect against item 6's numbers, whether that effect is favourable or not.
- *Then:* the freeze, every check re-run, and the entry stating the effect against D25.

**9. A gap in the setup script's database check, found and fixed.** `scripts/setup.py` compares an existing database with the seed, but it left out `candidate_locations`' seeded Filter 2 score.
- *The consequence:* on a database built before this batch it reported "matches the current schema and seed", while the five new scores were missing there. Today the optimizer then refuses, with a clear message. But a later change of a score from one value to another, for example under A43, would have run on the old value without any warning.
- *The fix:* the check now includes `detectability_risk`, so it warns and points to the guide's rebuild procedure (export, check, stop the backend, delete, run the script, restore).
- *Verified* on a copy of a database built before this batch and holding the committed review:
  - the check now warns;
  - an export from it equals the committed `data/review/plausibility_review.csv` byte for byte;
  - after the rebuild and restore, the check passes and the optimizer runs;
  - Screen 1 runs both methods in Chromium. At its fixed budget of two, the proposed method places the DMZ Jump Host and Engineering WS (Coverage 0.80), and centrality the DMZ Jump Host and the OT Firewall (0.60).

**Effect on recorded numbers.** None changes: no result on the reviewed set existed before this entry. The legacy reproduction is unchanged. With the legacy set loaded and `--legacy-d25` passed, `run_comparison.py`, `sweep.py --sens` and `structure_check.py` print output identical to the output at commit `4dce7ff`.

*Status: confirmed by the user (the five scores and both anchors, 26 October 2026), implemented and verified as above. Not independently reviewed: the batch was prepared in one evening before the midsem. Reference: `data/seed.sql`, `scripts/setup.py`, `02-detectability-rubric.md` §3–4, `formal-problem-definition.md` §4, `02-data-model.md` (a pointer note), `00-action-items.md` A20, A32, A35–A38, A40 and A43, `00-project-phases.md`, `README.md` (its status lines, and two counts that were already stale: ten endpoints, not nine; twelve tables, not ten), `sources.md` #352.*

**D32 — From 30 October 2026 the user settles the open methodological questions without consulting the guide. No input, code or number changes.**

On 30 October 2026 the user decided not to consult the guide on the open methodological questions.
- *Who decides:* A12, A15, A16, A17 and A37, recorded as "the guide's call", are the user's own decisions from that date.
- *How:* with written independent reviews. Twelve single-item reviews and a combined review were written on 30 October 2026, and an advisor's review of all of them on 2 November 2026. Independent Claude agents wrote them, not people. They are working documents outside the repository, so each decision's own entry states its grounds.
- *A15:* the advance agreement with the guide, that an honestly reported negative result is acceptable, becomes a dated pre-registration entry of the user's own, committed before any Phase D run.
- *Unaffected:* the institutional items A7, A10 and A14. The guide's two post-midsem requests, a simulation and a K-fold-style validation, stand as requirements; A12 answers both.

*Status: the user's decision, 30 October 2026; recorded 2 November 2026.*

**D33 — The open inputs are settled before the freeze: A35, A36, A37, A38, A40, A43, the cost weight ε and Early's endpoint. Greedy places the same decoys as D31 in all 20 cells; §8's clause 2 falls from 19 to 18 of 20. The user's choices, 2 November 2026.**

**1. How they were decided (D32).** The reviews of 30 October proposed a slate. The advisor's review of 2 November accepted it with four changes: two belong here (Control's FR4 at 2, and the edge-level ConduitSL), and two belong to A12's and A15's entries. Claude re-ran the advisor's final set and reproduced its outputs byte for byte. The user accepted every value below, as proposed, on 2 November 2026.
- Every value is a design declaration with stated grounds, not a measurement.
- Every one was chosen after D31's numbers had been seen, so items 4 and 5 state each one's effect, favourable or not.
- This is before Phase D, and the inputs are not yet frozen: the freeze follows the A12, A15 and A17 entries.

**2. The decisions.**
- **A35, edge weights.** Betweenness is unweighted (hop count), for Crit and for the centrality baseline. `weight(e)` stays recorded; no computation uses it.
  - *Why:* the weights are unmeasured placeholders. NetworkX reads a weight as a distance, so the rare-traffic links (0.5) counted as shortcuts, which is why the Backup Control Switch ranked third. Two edges carry no legitimate traffic at all, so no consistent traffic reading exists.
  - Betweenness stays directed, while P and A12's simulation move along edges either way. That is a limitation, not a change to D4's baseline.
- **A36, path targets.** A new column, `attack_paths.target_asset_id`: P1 PLC-01, P2 PLC-03 (RTU), P3 Engineering WS-2, P4 the Historian, P5 PLC-01. The loader refuses a target that is not on its path.
  - *Why:* CritProt credited P1 to the HMI, where the attack hides its effect, and P4 to the Engineering WS, not to what each scenario attacks.
  - A written rule gives the same five: the asset of the first step whose tactic is Impair Process Control or Impact; for a path with neither, the first step of its final tactic. It stays out of code, so relabelling a tactic cannot change F.
  - PLC-01 carries 0.45 of CritProt across P1 and P5. That is two scenarios with one target, not D19's split scenario.
- **A37, SL and Damage.** Per-zone SL-T vectors over FR1–FR7, with SL = mean ÷ 4:
  - OT DMZ [3,3,3,2,3,2,1] = 0.607;
  - Supervisory [3,4,3,2,3,2,3] = 0.714;
  - Control [4,4,4,2,3,3,4] = 0.857;
  - External has none, so 0.

  Damage is 1/3 for each of PLC-01, PLC-02 and PLC-03 (RTU), and 0 for every other asset. The values live in their own columns, never in `plant_facts` or `asset_profiles`.
  - *Why:* each cell takes the SL whose attacker the zone must resist, judged from what a failure of that requirement there would do; `seed.sql` states the rule. This is consequence-led SL-T, a declared adaptation, not an IEC 62443-3-2 allocation. #330 advises against high SL-T for field devices when allocating protection, while Crit measures importance.
  - Control's FR4 is 2, not 1: P5 sniffs traffic there deliberately (T0842), and SL 1 covers only casual violation.
  - The operating profile names three controllers and states no ratio between them.
- **A38, the OT DMZ–Control conduit.** Recorded: the RTU vendor's IEC-104 maintenance sessions and the switch failover route. `load_graph` now refuses an edge between two zones that have no conduit row.
  - **ConduitSL becomes edge-level, replacing D20(4)'s zone step.** An asset's ConduitSL is the highest SL among the recorded conduits that its own connections cross, in either direction, and 0 if there are none. A conduit's SL is still the higher SL of the two zones it joins (#330).
  - *Why:* under the zone step the new row would give every internal asset the same ConduitSL (0.857), so the term would be a constant, and the Historian would inherit a boundary that none of its connections touches. §1 defines a conduit as the edges crossing a zone boundary, and §2 says the term exists to mark assets at a high-SL boundary. The edge rule does both.
  - Now the OT Firewall and the Historian get 0.714, and every other asset 0.857.
- **A40, Crit's form.** Crit = 0.25·SL + 0.25·Central + 0.25·Damage + 0.25·ConduitSL, with Central on betweenness's normalised [0, 1] scale. The weights are a declared convention and are not swept, so §2's promise of a sweep is withdrawn.
  - *Why:* Central·Damage zeroed every controller's damage, since every controller has zero betweenness. The additive form is #325's.
  - Equal weights and 0.4/0.2/0.2/0.2 give identical counts.
  - On this graph Central adds at most 0.028 to any asset's Crit, and 0.008 to any target's.
- **A43, Filter 2's two gaps.**
  - *G1-B:* A's values are declared reasoned anchors. The missing numeric scale stays a stated limitation.
  - *G2-B:* an asset to which a recorded rule of the perimeter firewall passes connections from the External zone takes the OT DMZ's exposure, E = 0.9. Exposure reached only through another asset's onward connections does not count. Only Engineering WS-2 qualifies (D30's G4): its risk goes from 0.56 to 0.72.
  - *Why:* a count-based scale for A, written now, would be written knowing the target values, and #352 gives none. The narrow rule does not re-expose the Supervisory and Control assets the Jump Host reaches.
- **ε, the cost weight.** Kept at 0.1, with its rationale now in `metrics.score`'s docstring: a declared convention that charges 0.025 per decoy at K = 4, one-eighth of the coverage value of one more path. `sweep.py --sens` gains an ε-only row, {0, 0.1, 0.3, 1, 3}.
  - *Why:* its only written reason lapsed at D20, and it had never been varied.
- **Early's endpoint.** A path caught at step s of n contributes (n − s)/(n − 1): 1 at the first step, 0 at the last. The loader refuses a path of fewer than two steps. Phase D's F-based comparisons are also reported under D24's 1 − s/n.
  - *Why:* under 1 − s/n the best possible score depended on how many steps the path was written with. P3, the early-detection test, could never score above 0.5.
- **The legacy route.** `--legacy-d25` is retired from the three scripts and the loader. `data/legacy/d25_candidate_set.sql` stays, as history, and the numbers recorded before D26 reproduce at commit `ebcaaa4` with that flag.
  - *Why:* A35, A37, A40 and Early change its output through code, so in the current tree it would no longer reproduce those numbers.

**3. What does not change.**
- The candidate set L (nine assets), the five paths and their steps, the defaults of α to δ, K = 4, the five methods and the 20-cell grid.
- No card changes: `asset_context` puts none of these inputs on a card, no edge is added or removed, and no path's name, description or step changes. All 10 committed cards pass the check and restore.

**4. Effect against D31's run.** *Verified by `run_comparison.py 3`, `sweep.py --sens` and `structure_check.py`, on a database rebuilt from this batch with the committed review restored. The outputs are byte-identical to the advisor's final set.*
- Greedy, distorted greedy and the MILP place the same decoys as D31 in all 20 cells.
- *B = 3, default weights:*
  - Greedy places the DMZ Jump Host, Engineering WS and the OT Firewall: F 2.1108 → 2.4175, and Early 0.69 → 1.00. Coverage, CritProt, Risk and Cost are unchanged (1.00, 1.00, 0.51, 0.75). The rise comes from Early's new endpoint alone, since every path is caught at its first step.
  - Centrality now places the DMZ Jump Host, Engineering WS-2 and the OT Firewall, where D31 had the Backup Control Switch in place of WS-2: F 1.0473 → 1.2060.
  - Random placements average 1.1838 → 1.3229.
- *Declared grid:*
  - Against centrality: 16 wins (10 swap, 6 decline) / 4 ties / 0 losses, unchanged.
  - Greedy equals the exhaustive optimum in 20 of 20.
  - The MILP is exact in 20 of 20, and in all 84 sampled configurations.
  - Distorted greedy is below greedy in 0 of 20.
  - The smallest rounding margins are 17,426 units on the grid and 15,074 in the sample, against bounds of 19 and 20.
- *§8's clause 2:* 19 → 18 of 20. It fails at B = 1, δ = 3, a swap, as in D31, and now also at B = 4, δ = 3, a decline.
- *Structure:* F is submodular and not monotone (1,104 monotonicity violations). Distorted greedy's preconditions hold, and g is not modular.
- *Early equals Coverage in every cell,* so on this grid Early's timing part is never exercised.
- *ε:* the optimum is the same at ε = 0 and ε = 0.1 in all 20 cells. It first changes at:
  - 1.528 under default weights (B = 3–4);
  - 3.128 under α = 3 or β = 3;
  - 2.943 under γ = 3;
  - 2.936 under δ = 3 (B = 2–4).

**5. Each decision's direction,** as measured in the reviews, each against D31 or the slate. *Likely:* those runs were not repeated here, but their combination reproduces exactly.
- *A35, unfavourable to the method.* It causes the new clause-2 failure, and greedy's lead at B = 4 with default weights falls from 1.2285 to 0.2050.
- *A43's G2-B, favourable.* Centrality picks WS-2 at B = 3–4, so its F falls in 10 cells.
- *The edge-level ConduitSL, unfavourable on leads.* Greedy's lead falls by up to 0.0375, and at B = 1, δ = 3 from 0.0342 to 0.0174. In the sample it loses one win and gains one clause-2 cell.
- *Control's FR4 cell, negligible.* Leads move by −0.0020 to +0.0041, and no count moves.
- *Early* raises F for every placement that catches a path early, and moves no placement.

**6. Disclosures.**
- *A close cell.* Greedy's lead at B = 1, δ = 3 is 0.0174. The combined review found that this cell flips only if the RTU's Damage share exceeds about 0.62–0.69, or the OT DMZ's SL falls below about 0.31–0.35. It computed these on the slate's values, before the edge-level change, so the thresholds are likely lower now. They were known when the Damage split was declared, and they are re-measured at the freeze. *[D40: re-measured on the frozen inputs, by the method D40 item 4 states: about 0.491 and 0.463. D40 item 4 compares them with these figures.]*
- *A gap in P.* No path continues the outside route through D30's leftover rule, OT Firewall → Engineering WS-2 → PLC-02, to a controller. P cannot change without voiding committed cards, so this is recorded as a limitation. A12's simulation covers the route, and its entry must disclose what was expected of it in advance.
- *Who proposed the values.* Independent Claude agents proposed every value here (D32), and Claude prepared this batch. The user accepted the values unedited.

**7. Now stale, for the next documentation pass.** Where these differ from this entry, this entry governs.
- `formal-problem-definition.md`: §2's bullets, and §5's Early and CritProt bullets, carry D33 pointer notes only. §8's question awaits A12.
- `00-glossary.md`, `02-optimization-formulation.md`, `02-system-flow.md` and `02-prototype-architecture.md`: the old Crit, Early or placeholder wording, and `02-system-flow.md`'s description of the legacy route.
- `threat-attack-model.md`: the paths do not list their targets yet.
- *T0811, separately:* D21's and #350's claims are wrong in part. The v17.1 and live pages name Duqu, not Dragonfly 2.0, as the procedure example, and list A0006 Data Historian and A0007 as targeted assets, with no engineering workstation. So P4's Historian target and step 2 stand, while step 3 (T0811 at the Engineering WS) no longer has a listed-target grounding. `sources.md` #350 carries an update line from this batch; D21's wording is corrected in the next pass.
- `testbed-architecture.md`, `04-setup-guide.md` and `00-repository-structure.md`: their mentions of the legacy route.
- `02-data-model.md`: the seed transcription, already marked stale there. Its schema copy is updated.
- `README.md`: the comparison table and the sweep subsection are marked historical, not rewritten.
- `00-action-items.md`: the rows for A35–A38, A40 and A43 are marked done, and A12 and A15–A17 carry D32's note. Their text is not rewritten.
- `02-detectability-rubric.md`: the per-asset list of artifact classes and #352 sections that G1-B asks for.

*Status: the user's choices, 2 November 2026, on the reviews that D32 describes; implemented, and verified as in item 4. Reference: `data/schema.sql`, `data/seed.sql`, `data/legacy/d25_candidate_set.sql`, `src/graph_model/__init__.py`, `src/optimizer/metrics.py`, `src/optimizer/milp.py`, `scripts/run_comparison.py`, `scripts/sweep.py`, `scripts/structure_check.py`, `README.md`, `formal-problem-definition.md` §1, §2 and §5 (pointer notes), `02-detectability-rubric.md`, `02-data-model.md`, `00-action-items.md`, `sources.md` #350.*

**D34 — A17 decided: a structured search of open indexes, with citation chasing and a patent arm, fixed in a protocol committed before any query. With it, the documentation pass for D33's stale list. No input, code or number changes. The user's choices, 2 November 2026; recorded 3 November 2026.**

**1. A17.** On 2 November 2026 the user accepted the A17 review's recommendation (D32): its option (e), a targeted protocol with citation chasing, packaged with option (d), A29's patent sweep. The protocol is `01-search-protocol.md`, fixed on 3 November 2026 and committed before any query.
- *What it fixes:*
  - five strings, built clause by clause from the novelty claim;
  - OpenAlex and Semantic Scholar as the counted indexes, arXiv as a recency check, and IEEE Xplore's public search if it is usable;
  - forward citations on eight anchor papers;
  - a patent arm;
  - screening tiers T1–T3;
  - recording that follows PRISMA-S (#394).
- *Why:* the gap was not too few indexes. No search had been recorded so that it could be re-run, and no citations had been chased. Citation chasing is the one method that has caught a paper the keyword searches missed (#326, #327). The forward-citation searches that #327 assigned, and that A17's 6 October wording dropped, are restored.
- *Not used for counts:* Google Scholar's keyword search and Crossref, whose counts cannot be re-run.
- *Route, and a correction:* the searches run from the user's browser. Claude's environment could not reach any index on 30 October 2026 (#402). A17 said "Claude can run the queries", and Claude repeated that to the user on 2 November 2026. Both were wrong.
- *Timing:* before A12 and the freeze, so that a competing method the search finds can still become a baseline.
- *What the thesis calls it:* a structured search, never a systematic review. The protocol's §13 fixes the limitation's wording and A28's opening clause.

**2. The documentation pass.** Fixed in place, from D33 item 7:
- `formal-problem-definition.md`: §2's definitions, §5's Early and CritProt, ε's rationale, the legacy note, and §7's distorted-greedy figures, which were the legacy set's.
- `00-glossary.md`, `02-optimization-formulation.md`, `02-system-flow.md` and `02-prototype-architecture.md`.
- `threat-attack-model.md`: a section listing the path targets, and the T0811 corrections at P4. D21 now carries a pointer to them.
- `testbed-architecture.md`, `04-setup-guide.md` and `00-repository-structure.md`: the legacy route.

Fixed in place, from the A17 review's own stale list:
- `sources.md`'s legend, which defined only the old meanings of 🟢 and 🔴;
- `research-synthesis-implementation.md` and `05-thesis-structure.md`;
- `00-project-timeline.md`, `05-front-matter-pack.md` and `03-honest-review.md`;
- `00-glossary.md`'s "ten iterations";
- `01-thesis-citation-shortlist.md`, which gains PRISMA-S;
- the action items A12, A17, A28, A29, A32, A33 and A42.

**3. Still open, named.**
- *`02-detectability-rubric.md`: G1-B's per-asset list* of artifact classes and #352 sections. A concern, for the user to decide: A's values were set first, so a class list written now would be written to fit them. §3's reasoning column already records each value's basis.
- *`README.md`'s comparison section* stays marked historical until Phase D's results replace it.
- *`02-data-model.md`'s seed transcription* stays marked stale in place; `seed.sql` holds the values.
- *§8's research question* awaits A12's entry.

**4. Effect.** None. The batch changes only Markdown files in `docs/`, and no code reads `docs/`, so no input, card or number changes (verified: every changed file is a `docs/` Markdown file).

*Status: A17 decided by the user on 2 November 2026; protocol fixed and committed 3 November 2026; nothing run yet. Reference: `01-search-protocol.md`, `sources.md` #393–#404, `00-action-items.md` A17.*

**D35 — A17's main search screened: no work threatens the claim and two narrow it. Full texts limited to free copies; no new baseline. The user's choices, 10–11 November 2026; recorded 11 November 2026.**

**1. What was screened.** The 375 unique records from the ten runs (#405–#416).
- *Title stage:* Claude's first pass on 5 November 2026, confirmed by the user on 8 November: 82 to the abstract stage, 5 already assessed, 133 related by title, 155 excluded.
- *Abstract stage:* 8–11 November. 77 of the 82 were judged on the abstract or more, and 5 on the title alone.
- *Full-text stage:* 13 records.
- *Already in `sources.md`:* at least 24 of the 375, not the five the first pass reported (#416).
- *Record by record:* `01-search-screening-record.md`, new.

**2. The verdicts, confirmed by the user on 11 November 2026** ("Park & Dagher T2. 269 T2. Ward T1. 368 T1. Rest confirmed.").
- *T3:* none.
- *T2, narrowing the claim:*
  - Park & Dagher 2026 (record 43; #192): optimisation-based honeypot allocation. Its version of record runs its scalability tests on synthetic Purdue-style layered graphs and sets payoffs from target values.
  - Dong et al. 2025 (record 269; #417): budgeted decoy-node placement in a power distribution grid, with a multi-term objective and criticality-weighted nodes.
  - Clause-by-clause mappings: screening record §3.
- *T1:* 202. Among them:
  - Ward 2026 (record 11; #426), the closest in topic, but designed rather than optimised;
  - Qu et al. 2026 (record 368; #432), which shares honeypots in proportion to vulnerability or risk.
- *Unresolved:* 8 records whose full text was not obtained (item 3).
- *Excluded:* 158.

**3. Full texts limited to free copies.** On 10 November 2026 the user decided to use only freely available papers: no paid access, and no waiting for author copies. No library access is available (A2) and the schedule allows no waiting. This narrows the protocol's §11.2 (an open copy, an email to the author, or a supplied PDF). It is recorded as the protocol's second amendment, in §11 and §13.
- *Effect:* 8 of the 13 full-text candidates were not read (#610):
  - six are paywalled with no free copy: records 41, 89, 151, 160, 188 and 333;
  - two have free copies the user could not reach: records 288 and 307.

  Their tiers stay unresolved. The thesis cites them from their abstracts and names them in the limitation.
- *The cost, stated openly:* record 89, Gong et al. 2027 (#419), has the closest abstract of the search.
  - What it describes: consequence-driven honeypot placement in a three-layer chemical-park ICS, along attack graphs, under a budget, validated on a water-tank rig and the Tennessee Eastman Process.
  - It could be T2 or T3, and it was not read.
  - Its abstract shows none of the claim's distinguishing clauses: no IEC 62443 zones or conduits, no ATT&CK paths, no interception-stage term. The full text could contradict that, and an examiner who has read it could find overlap this project missed.

**4. Effect on the claim (A28).** The draft survives as worded. No work found combines three things: IEC 62443 zones and conduits as numeric inputs; a scored interception stage along ATT&CK-grounded paths; and validation against random and centrality baselines.

It is narrower than the project's earlier framing:
- *Purdue-style evaluation already exists.* Optimisation-based honeypot placement has been evaluated on Purdue-style layered graphs (Park & Dagher). The earlier conclusion that their paper is "an enterprise/general-network paper, full stop" held for its preprint only (#192). It is corrected in the three files that repeated it.
- *Budgeted, criticality-weighted placement already exists.* Multi-term decoy-placement optimisation under a budget, with criticality weights, exists for power CPS (Dong et al.).
- *IEC 62443 levels already enter optimisation as numbers.* Sakata et al. 2026 (record 72; #427) use them to choose one PLC's countermeasures, not for zones, conduits or placement. The thesis may not claim the first numeric use of IEC 62443 levels, only of zones and conduits in a deception-placement objective.
- *The landscape cell is no longer "one close paper".* `research-synthesis-implementation.md`'s "nearly empty, one close paper" cell is updated.

A28's wording does not change now. Its opening clause waits for the remaining runs and A29 (protocol §13).

**5. Baselines (§11.6).** Neither T2 method becomes a baseline:
- *Park & Dagher* solve a different problem: a multi-round Bayesian Stackelberg game over attacker types, with honeypots moved every round. Their code is in a private repository (#192).
- *Dong et al.* combine a GAN, multi-agent reinforcement learning and distributionally robust optimisation across three levels, and released no data or code.
- *Cost:* re-implementing either would take about a weekend-unit or more, with no way to check the copy against the original.
- *Deferred:* adding Park & Dagher's greedy rule as an extra comparison is decided with A12, before the freeze, because its worth depends on what Phase D measures. The rule places the honeypot at the node with the highest distance-discounted target value.

No evaluation input changes.

**6. Record-keeping.**
- `sources.md`:
  - #417–#609: one entry for each of the 193 kept records not already logged (protocol §10);
  - #610: the free-copy search, a negative result;
  - #611: three backward-round candidates from Park & Dagher's references, queued;
  - #612: a patent lead for A29, US 12,335,308;
  - update lines on #192, #317, the run entries #405–#409 and #411–#415, and #416.
- `01-search-protocol.md`: amendment 2, in §11 and in §13's limitation text. The limitation text also records the two titles screened by translation.
- `01-search-screening-record.md`: new, with its registry row in `00-project-index.md`.
- *Fixed in place, with D35 notes:*
  - `iteration-2-findings.md`'s headline correction;
  - `01-thesis-citation-shortlist.md`: entry 8, plus five new entries, 45–49;
  - `research-synthesis-implementation.md`'s landscape table.
  - `05-thesis-structure.md`: section 2.4's plan and the line on the claim's strength.
- `00-action-items.md`: A17, A28 and A29.

**7. Effort.** The protocol estimated about 1 weekend-unit for the literature part, with 0–3 full texts (§12). The main search sent 13 records to full text, and the abstract stage ran from 8 to 11 November, so the estimate was exceeded. The remaining runs (item 8) are estimated at about 0.5 weekend-unit.

**8. Still open.**
- the arXiv recency check;
- IEEE Xplore's public search (S1 and S4), whose pages open in the user's browser;
- TechRxiv;
- forward citations on the eight anchors, plus one backward and one forward round for each T2 work (§7.4; three candidates queued, #611);
- the patent arm (A29);
- the update re-run within a month of submission.

**9. Effect.** None on any input, card or number. Only Markdown files in `docs/` change (verified: every changed file is a `docs/` Markdown file).

*Status: the verdicts and the free-only rule are the user's (10–11 November 2026); recorded 11 November 2026. Reference: `01-search-screening-record.md`, `sources.md` #405–#416 and #417–#612, `01-search-protocol.md` §11 and §13.*

**D36 — A17's remaining searches and A29's patent arm run and screened: nothing found threatens the claim as worded; one patent is proposed as T2 and two are borderline. Searching closes as the protocol fixed it, with one re-run recommended. The user's choices, 15 November 2026; recorded 15 November 2026.**

**1. What ran** (14–15 November 2026; protocol §3, §7 and §8; run entries `sources.md` #613–#643).
- *Paper side (A17):*
  - arXiv, S1 and S2: 5 and 7 records, none new (#613, #614).
  - IEEE Xplore's public search, S4 and S1: 9 and 85 (#615, #616). Whether IEEE's terms allow this use is still unverified (#404).
  - The papers citing the ten works, through OpenAlex: 82 (#617).
  - The term "honeypoint" in OpenAlex: 16 (#618; amendment 3).
  - Google Scholar's "Cited by" lists of the ten works: 129 rows (#619).
  - TechRxiv, covered through OpenAlex (#620).
  - One backward round for Dong et al. (#621); backward and forward rounds for BAG-HRF and Voznyi et al., and the queued round of #611 (#622).
  - *Result:* 187 new records (376–562 of the screening record): T3 0; T2 0; related (T1) 80; tier unresolved 2; excluded 105 (#623). With the main search (D35), 562 records: T3 0; T2 2; T1 282; unresolved 10; assessed earlier 5; excluded 263.
  - *The papers in run P6's tables* (below): 193 non-patent rows on 16 pages; 35 deception-titled titles, of which 8 were in the log and 27 were not (23 per cent in the log); the 27 are related (T1) on their titles and none was read (#641).
- *Patent side (A29), Google Patents only:*
  - S1 on the full text returned about 24,680, over §6's limit of 1,500, so it was narrowed once, to title, abstract and claims: about 260 (#624, #625).
  - The term "honeypoint": 574 distinct patents, with up to about 400 more reported but never seen (#626).
  - Assignees: Acalvio, Attivo and Illusive, all patents; Fortinet, Commvault, SentinelOne and Proofpoint, on deception terms only; TrapX and CounterCraft returned nothing (#627–#635).
  - Classification H04L 63/1491, a count of 11,205 (#636), and with placement and OT terms, 409 (#637); the patents citing US 9,853,999 B2 (#638); the ten known leads (#639).
  - *Run P6, the similarity route (amendment 7; #640):* the "Similar documents", "Patent citations", "Cited by" and "Families citing this family" tables on the pages of nine of the closest patents and of seven pages that those led to: 243 patent rows, 229 distinct patents. 60 carry a deception term in the title, and the earlier runs already held 27 of them (45 per cent); 38 patents are new to the data (20 opened, 18 judged on a title).
  - *Result:* 1,394 distinct publication numbers (#642).
- *Route.* The paper-side searches ran from the user's browser. The 262 patent pages that were read, Claude read through its fetch tool on the Google Patents page, which returns a small model's summary of what Claude asks for, and Chinese, Korean, Japanese and Taiwanese ones through Google's machine translation. For 24 pages the first fetch returned a server error and another address was read. **Three pages needed more than that, and all three were read in the end:** the A document of CN 119051914 A (#969) failed at both addresses at first, the page of its granted B document, which carries the same title, was read in its place, and the A document's page was read afterwards at /zh once the fetch tool was available again (its claims carry no version label, so it is not confirmed whether they are the A or the B text); CN 120498905 A (#974) failed at the plain address and at /en and was read at /zh, Google's machine translation of the Chinese; and CN 122621588 A (#981), a cut-title exclusion of run P1b (14.5 of the screening record), was refused at its /en address ("robots_disallowed") and was read afterwards at /zh.
- *Not searched:* the USPTO's own Patent Public Search (the protocol said it would be; amendment 5 corrects that); Scopus and Web of Science (already in the limitation).

**2. The verdicts.** First passes by Claude, except where the user decided on 15 November 2026 ("Tan unresolved. Rest confirmed.").
- *T3:* none, in papers or patents.
- *T2, papers:* none new. Park & Dagher (#192) and Dong et al. (#417) stay the two.
- *T2, patents:* one, **proposed**: CN 122339846 A, granted as CN 122339846 B (Guangzhou University; #727). The user confirms it (protocol §9). Item 3.
- *Borderline between T1 and T2, the user's call:* CN 117675308 A (#838) and CN 121012683 A (#886). Item 4. Both are counted T1 until he decides.
- *The user's nine calls of 15 November:* BAG-HRF (record 419; #645) and Tan et al. (record 412; #646) tier unresolved, because their full texts are not free (the thesis cites both from their abstracts and names them in the limitation); Voznyi et al. (#667) and Wang et al., "Turn the tables" (#686) T1; and T1 for the five patents closest by method, which the tiers gate on the OT domain: Cybersense GmbH's US 12,261,855 B2 (#730), Bosch's EP 4 586 550 A1 (#914), CN 122339820 A (#728), CN 120034354 A (#729) and CN 118694612 B (#731).
- *Patents, all:* T3 0; T2 1; related (T1) 712; excluded 681. Counts are by publication number, and the grant of the proposed T2, CN 122339846 B, is counted among the related (T1) on titles (record 15.1). 262 pages were opened in five rounds (91, 41, 68, 39 and 23); 1,128 patents were judged on a title alone. No patent found by run P6, or found again by it, is T2 or T3.
- *Not reviewed by the user record by record:* the other paper title-stage and abstract-stage calls and the patent title screen. They stand as Claude's first pass (D35 had its title stage confirmed three days after).

**3. The proposed T2: CN 122339846 A/B** (Guangzhou University; priority 2026-06-02; the application published 2026-07-03; granted 2026-08-11). It is of the same kind as Dong et al., which the user ruled T2 in D35. Clause by clause against A28's draft claim, from the claims of both pages and the description of the A page, read through machine translation:
- *OT/CPS setting:* yes, an electric power information physical system (servers, switches, gateways, power terminals).
- *Selects deception positions under a decoy budget:* yes. Claim 1 takes each node's state, vulnerability, asset value, type and links, picks a target defence set under a defence-resource constraint and deploys baits of matching types. Claim 3 takes the top scorers up to a preset quantity; claim 4 gives light, medium or heavy baits by asset value; claim 7 makes the scorer a reinforcement-learning Q-network.
- *A stated objective:* in the description, a reward of capture bonus minus intrusion penalty minus bait cost; not in the claims.
- *Asset criticality as a numeric input:* yes (asset value).
- *IEC 62443 zones and conduits:* no. The network is an undirected graph; no Purdue levels.
- *Interception along ATT&CK-grounded attack paths:* no. No ATT&CK, attack paths or attack graph; the modelled attacker picks targets by a Softmax over asset value, availability, degree centrality and neighbour value.
- *Validation against random and centrality baselines:* one random strategy; no network, node counts or figures in the text.
- *Same applicant:* CN 122339820 A (#728) and CN 121603304 B (#775).
- *Effect:* it narrows the claim and does not threaten it. If the user confirms T2, the thesis cites it with Dong et al. in Section 14.

**4. The two borderline patents.** The user decides; Claude's lean is stated with its confidence.
- **CN 117675308 A** (State Grid research institutes; priority 2023-11-28; application pending; #838). Claim 1 builds an attack graph from scanned host vulnerabilities (MulVAL or similar), finds a high-harm path by an adaptive depth-limited search, and "determine[s] a honeypot deployment scheme on the high-harm attack path by adopting a game theory algorithm". The three-player game has payoffs with a honeypot deployment cost, and its optimal strategy decides node by node whether a honeypot goes there. It has no explicit budget, no zones, no asset criticality (harm is a CVSS node score) and no ATT&CK. The setting is stated as large-scale power grid systems, but the method is a generic vulnerability graph.
  - *Lean: T1, likely.* The user ruled CN 118694612 B T1 on 15 November: a State Grid patent that also builds a MulVAL graph and places honeypoints by CVSS difficulty, with a power-system framing and no OT-specific input. This one is more formal but has the same setting. T2 only if a power-grid framing alone counts as an OT setting.
- **CN 121012683 A** (Anhui University of Traditional Chinese Medicine; priority 2025-09-09; application pending; #886). Claim 1 models a substation virtual LAN, builds a graph of all IEDs, splits it into observable subgraphs and deploys "detection baits" and "protection baits" in each. A bilevel mixed-integer problem (defender leader, attacker follower) decides, per subgraph, how many attack agents and how many IDS and IPS agent groups; it is solved by regret-minimisation rules. It has no deployment cost, budget, asset criticality, attack-graph or ATT&CK data, zones or conduits, and no experiments; the utility formulas are blank in the translation.
  - *Lean: T2, likely.* **This changes the first draft of this entry, which leaned T1 (unconfirmed);** a re-read of the page on the evening of 15 November, with quotations in the original Chinese, resolved the open point (whether the baits are deception assets). The Chinese title is 一种变电站TSN网络欺骗防御方法、装置、设备及介质, "a substation TSN network deception-defence method, device, equipment and medium", which Google Patents' English title renders with "spoofing"; claim 1 opens with the same words; the background says the invention lures attackers away from the real system; and attacker traffic is lured into the protection bait and interacts with it there. The detection bait reads as a sensor, no sentence says a bait imitates a device, and neither is called a honeypot or decoy. The construction is Jay (2023): observable subgraphs, two rings plus per-node subgraphs, and protection and detection decoy types (#305, #312). The page cites neither Jay nor anything else.
  - *It is T2 if Jay-type allocation counts as formal deception-placement optimisation in OT* (how many decoys of which type for each observable subgraph; a substation VLAN; a bilevel optimisation; no criticality, no zones), which is how §9's definition reads, and T1 if the user does not count that kind of allocation as placement. Jay (2023) is already the closest work named in the novelty argument (D7), with its distinctions argued from the full text (#312); a T2 ruling on this patent adds a patent that follows Jay's construction, not a new kind of work.
- *Either way the claim stands:* neither has zones, conduits, criticality, ATT&CK-grounded paths or baselines. A T2 ruling adds one more work to cite and distinguish.

**5. The closest by method, and what each lacks.** All T1, by the user's calls or as Claude's first passes. None has IEC 62443 zones or conduits as numeric inputs, an ATT&CK-grounded interception term, or the random-and-centrality validation.
- *US 12,261,855 B2* (Cybersense; #730; granted 2025-03-25): an attack graph; the type and number of lures and decoys follow from its structure; a target function rewards decoys on short paths and on many paths and near weak points (worked example A = 10, B = 2). Upper limits on counts are parameters, but there is no budget. An Active Directory example; no zones, segments or asset criticality.
- *EP 4 586 550 A1* (Bosch; #914; application): chooses which vehicles host honeypoints and scores a placement by the probability that the honeypoints would have detected reported attacks; keeps it or searches for a better one. No objective function, budget, criticality or zones. A vehicle fleet, not OT.
- *CN 122339820 A* (Guangzhou University; #728): honeypoint placement in a two-layer IoT architecture as a zero-sum Stackelberg game over a network layer and a physical layer treated as separate security domains; the defender's commitment is a k-sparse mixed-integer program that maximises expected interception over active attack paths, with exact honeypot counts per layer and node risk scores. The nearest to the claim's interception stage. No industrial wording, criticality, zones, conduits or ATT&CK, and no evaluation reported; the formulas were stripped in the translation.
- *CN 120034354 A* (BUPT; #729): a Stackelberg game places honeypots on edges under a total-honeypot budget, solved by linear programs; breach probability by logistic regression, damage weighted by node importance, attack paths from entry to target nodes; simulated against an unnamed method. Enterprise and SDN networks; distribution grids appear as motivation only.
- *CN 118694612 B* (State Grid Jiangxi; #731): a MulVAL attack graph; the top N of M attack edges by CVSS difficulty get honeypoints; a multi-objective firefly algorithm tunes position-prediction models. No budget, asset value or zones; the translation of the claims was garbled.
- *CN 121603304 B* (Guangzhou University; #775), the nearest in a power setting that names an optimisation, tier at the user's option: language-model-generated decoy web targets for power scenes, with an unspecified multi-objective optimisation whose output includes a deployment position; no formulas, solver, budget, criticality or zones.
- *CN 118842645 A* (#749) and *CN 122457351 A* (#785): formal placement outside OT. The first rebuilds attack paths from honeypoint logs, ranks nodes by centrality and places honeypoints by an objective over attacker cost, attack time and a risk index, with a cap on protected nodes; the second gives a Nash deployment probability over candidate honeypoint nodes, with a deployment cost.
- *Formal placement outside OT, found in the fourth and fifth rounds* (8 patents, all T1 on the OT gate): **CN 121356815 A** (#771; item 6), CN 120658528 A (#879; State Grid Shanghai: a decision-tree search that maximises the attacker's cost of re-planning, with a machine-capacity cap, positions and vulnerability types; no OT wording in the text), CN 118802292 B (#849; China Mobile: how many honeypots on each node by a benefit function over an attack-path graph), CN 116155542 B (#820; PLA Information Engineering University: a minimal count of breadcrumbs from a threshold on the probability of leading an attacker into a trap), CN 115580430 A (#814; where only, by a DQN on an attack tree), CN 118400169 B (#845; Internet of things: a DDPG security game with a count constraint and a centrality-based cost), CN 121664448 A (#893; China Southern Power Grid: a Stackelberg MILP, deploy-or-not per node, node value minus deployment cost; no OT wording although the applicant is a power-grid company) and CN 119383021 B (#858; which IP addresses honeypots take, not where). CN 117061224 A (#831) is a configuration game (whether a server acts as a honeypot), not a where-or-how-many method.
- *BAG-HRF* (#645; abstract only): greedy honeypoint placement by marginal risk reduction under a budget on a Bayesian attack graph with path probabilities and asset values, evaluated on an airport network. Its abstract shows none of the three distinguishing clauses; the full text could. *Voznyi et al.* (#667; abstract only): budgeted Bayesian Stackelberg placement, brute force and greedy, on synthetic networks of 10 to 40 nodes. *Tan et al.* (#646; abstract only): a time-delay evolutionary game for PLC honeypoint defence in power-IoT, with payoff from load loss on an IEEE 22-bus system; the abstract does not say whether its strategies are positions.

**6. Effect on the claim (A28).** The draft survives as worded. Nothing found is T3. *Confidence: likely, not verified* (limits below).
- *What no work combines:* the three things D35 named, now also checked against the patents and the 187 later paper records: IEC 62443 zones and conduits as numeric inputs; a scored interception stage along ATT&CK-grounded attack paths; validation against random and centrality baselines.
- *The nearest on method is an IT-side patent, CN 121356815 A* (Guangzhou University; #771; published 2026-01-16; read on three occasions, with the readings in agreement). It collects network data, builds a MulVAL attack graph, scores honeypoint placements on three coverage objectives (area; the attack-path blocking ratio, blocked paths over all paths; vulnerability-rank coverage) and outputs Pareto-optimal deployment sets by NSGA-II under a count cap, with a criticality-weighted environmental factor (business importance, asset value and zone level). Against the draft claim: *a stated composite objective*, yes (three terms); *a decoy budget*, a count cap within resource limits and no monetary budget; *asset criticality*, partly, through the environmental factor; *a path term*, yes (the blocking ratio, with no ATT&CK and no stage labels beyond "multi-stage penetration path"); *IEC 62443 zones and conduits as numeric inputs*, no: a zone level enters its vulnerability score, but nothing ties it to IEC 62443 and there are no conduits; *OT setting*, none in the text; *baselines*, none, and no experiments. It is the nearest published method to the objective and the budget of the claim, and it lacks the OT setting, the zone and conduit inputs, the ATT&CK-grounded stage term and the baselines. Its title, as Google's list cut it, no longer showed a deception word, and its text has no word from S1's OT block, so the title rule excluded it and run P1n could not have returned it (item 8).
- *What the new results narrow,* beyond D35:
  - A budget or count cap, asset value or criticality, and attack paths each appear in published placement methods, two or three at a time: in general networks (BAG-HRF's abstract, Voznyi et al., CN 120034354 A, US 12,261,855 B2, CN 118842645 A, CN 122457351 A, CN 121356815 A, CN 120658528 A, CN 121664448 A) and in power systems (Dong et al., CN 122339846 A/B, CN 117675308 A, CN 118694612 B, Tan et al.).
  - So the claim rests on its distinguishing clauses together, not on any one of the others. The thesis may not claim a first for budgeted, criticality-weighted or attack-path-based placement, for multi-objective placement, or for placement in a power system; D35 already limited the IEC 62443 clause to zones and conduits.
  - One group is very active: 61 of the 262 patents opened are Guangzhou University's or its research institute's (some filed jointly with companies), and four of its 2026 publications are game or optimisation methods (CN 122339820 A, CN 122339846 A, CN 122457351 A, CN 121356815 A). The update re-run (item 10) may find more.
- *Baselines (§11.6):* none of the new works becomes a baseline, for the reason D35 gave for Dong et al. CN 122339846 A/B is a reinforcement-learning scorer with no data or code in its text, and the formulas of the game-theoretic patents were stripped by the machine translation, so a re-implementation could not be checked against the original. D35's deferred question, Park & Dagher's greedy rule as an extra comparison, stays with A12, which D34 placed after this search. **One question for A12 (the user's, optional):** whether a coverage-style comparator, an attack-path blocking ratio under a count cap as in CN 121356815 A, is added beside the random and centrality baselines. It would need its own entry and must be fixed before Phase D; this entry adds none.
- *A gap found in the strings, and a re-run recommended (amendment 7; protocol §4).* Block O of the strings has "smart grid" and "substation" but no "power grid", "power system", "electric power", "new power system", "distribution network" or "power plant". S1, S2 and S5 use it on the paper side, and S1 (P1, P1n) and the classification run P3b on the patent side. A work that describes a power network in those words and carries no other word of the block was not returned by them. It matters in practice: CN 121356815 A, CN 120658528 A and CN 121664448 A have no OT wording at all, and two of the three are power-utility patents. S3, S4, P1b, the assignee, citation and lead runs, run P6, the thirteen earlier rounds of web searching and the forward-citation searches do not use the block, so the paper side has other routes to power-system work; how much they covered was not measured. **Recommended, before A12 and the freeze:** a widened re-run, S1 on Google Patents (narrowed as P1n was) and S1, S2 and S5 on OpenAlex and Semantic Scholar with the six words added to block O, keeping only what the first runs did not return. About 45 minutes in the user's browser and about 0.2–0.3 weekend-unit to screen what is new; both are estimates. The protocol puts the literature part before the freeze so that a competing method can still become a baseline (§12), which is why it should come now. It is a search, not an evaluation input; nothing in it changes a card or a number.
- *Limits on the confidence:* ten paper full texts not obtained (the eight of D35 and BAG-HRF and Tan et al.); 1,128 patents judged on a title alone, and the rule's exclusions proved unsafe (item 8); patent pages read through a small model's summary and, for most, machine translation; the gap in block O above; and the similarity route is a sample: the earlier runs already held 27 of the 60 deception-titled patents that its tables name (45 per cent), so the neighbourhood of the closest patents was not covered by the keyword runs, and the route stopped at depth two on Claude's choice. That figure measures the runs' reach around those patents, not recall in general, because the tables are Google's selection and not a sample.
- *A28's opening clause.* D34 fixed "open scholarly indexes and granted patents". The patent arm covered published applications too (the proposed T2 is an application and its grant; Bosch's, CN 120034354 A and CN 117675308 A are applications), so "granted patents" understates it. D36 proposes "granted patents and published patent applications", for the opening clause and for "including granted patents" in the draft claim. The wording is the user's (A28); `01-search-protocol.md` §13 carries the proposal and leaves the clause unchanged.

**7. Protocol amendments 3 to 7** (each is in the protocol in place; before and after in #643).
- *3:* the term "honeypoint", as two further runs (#618, #626), because BAG-HRF was found by it alone.
- *4, the user's choice (a):* patents are recorded compactly: an entry for each run and for each patent whose page was opened; the other patents appear in the screening record's tables only.
- *5, a correction:* the protocol said patents would be searched in "Google Patents and the USPTO's Patent Public Search". Only Google Patents was searched.
- *6, added by Claude; the user can strike it:* patents were screened on their titles by a keyword rule written during the screening, with the pages of flagged titles opened and five rounds of reading (91, 41, 68, 39 and 23 pages).
- *7, added by Claude; the user can strike it:* run P6, the similarity route, a sixth patent route that starts from the pages of the closest patents (#640), and the statement of the gap in block O (protocol §4).
- The limitation text of §13 follows: "a patent search in Google Patents", "four titles in other scripts" (records 374, 375, 490, 501), a sentence on the patent screening, a sentence on the OT words of the strings, and [n] = 10.
- *Not amendments:* S1's one narrowing (§6 applied); the four vendors searched on deception terms only; the lead US 12,335,308 joined §8 by D35.

**8. Corrections to Claude's own earlier statements.**
- *"No T2 patent."* That held for the patents screened on titles. The one T2, CN 122339846 A, has a neutral title ("A method and system for active defense of power cyber-physical systems") that the keyword rule had excluded; it came to light only because a check of run P1n's excluded titles opened some. The statement is now "one proposed T2".
- *The rule's exclusions are not safe.* In the second round 35 excluded P1n titles were opened: 30 were related, 1 was T2 and 4 stayed excluded. In the third round 29 were opened: 19 related and 10 excluded. In the fourth, 39 were opened: 26 related and 13 excluded. US 2024/0323228 A1 (#939) is the published application of US 12,425,450 B2 (#311), a deception patent that a neutral title had excluded; it is corrected to T1. Some patents had titles that Google Patents cut before or just after their deception word (CN 122386884 A, CN 117113335 A, CN 121808769 A), and the rule excluded them; they were read and are T1.
- *"The residual cut-title exclusions of run P1b are false hits"* was Claude's earlier reading of that residual, and it was wrong. Of the 21 cut-title exclusions opened in the fourth round 13 proved related (T1), and CN 121356815 A, the nearest patent by method, was one. The last 3 of those 21 (CN 115752492 A, CN 122621588 A, WO 2015/196373 A1) were the ones that showed a security-type word in the visible title; they were read at the end of the round, after the fetch tool's usage limit had lifted, and stay excluded. 13 cut-title exclusions of that run are still unopened, and none shows a security-type, industrial-control or power word in the visible part; they are a limit, not a set of false hits (screening record 14.5).
- *The lean on CN 121012683 A* changed from T1 (unconfirmed) to T2 (likely) after the re-read of its Chinese text (item 4).
- *A fetch summary overstated one patent:* CN 117560175 A (#837) was first read as having "zone and threshold rules"; a targeted re-read found only "network areas". The entry carries the corrected reading, and the example is why summaries are named as a limit.
- *The protocol's "USPTO Patent Public Search"* was never searched (amendment 5).

**9. Record-keeping.**
- `sources.md`: #613–#988. Run entries #613–#640, the papers named in P6's tables #641, the outcome #642 and the amendments #643; #644, a budgeted, zone-aware hardening paper found incidentally; #645–#726, the 82 kept papers (80 T1, 2 unresolved); #727–#988, one entry for each of the 262 patents whose page was opened (amendment 4). Update lines on #15, #285, #347, #374, #390, #401, #404, #611 and #612.
- `01-search-protocol.md`: amendments 3–7 in §3, §4, §8, §10 and §13.
- `01-search-screening-record.md`: records 376–562 (§12–§13), the patent arm (§14–§17), and §1, §10 and §11 brought up to date.
- `00-action-items.md`: A12, A17, A28, A29 and A32.
- *Fixed in place, with D36 notes:* `01-thesis-citation-shortlist.md` (entries 50–55, the count and the log size); `research-synthesis-implementation.md`; `05-thesis-structure.md`; `03-commercial-prior-art-analysis.md`; `03-honest-review.md`; `00-project-index.md`.

**10. Effort.** D35 estimated about 0.5 weekend-unit for the remaining runs. They took the weekend of 14–15 November 2026, about one weekend-unit; the user's share was the browser runs and the decisions, and the rest, the patent arm's screening and reading in five rounds, was Claude's. Still to come: the recommended widened re-run (about 0.2–0.3 weekend-unit, item 6); the update re-run within a month of submission (about 0.1–0.2); an optional re-run of the "honeypoint" patent search in date slices (about 0.1); and two optional readings by Claude with no step for the user, of the 67 patents of run P1n still related on a title only (none of the 47 of that kind already read proved T2 or T3) and of the 175 patents related on a title that Google Patents had cut (about 0.5–1 weekend-unit of elapsed time together).

**11. Waiting for the user.**
- Confirm or reject CN 122339846 A/B as T2 (item 3).
- Rule on CN 117675308 A (lean T1, likely) and CN 121012683 A (lean T2, likely) (item 4); optionally on CN 121603304 B.
- Say whether the OT gate stands for CN 121356815 A and CN 120658528 A, and whether a zone level inside a score counts toward the zone clause (item 6). Claude's first pass is that it stands and that it does not count.
- Confirm four patent exclusions that §9 asks him to confirm: CN 116318314 B (#959) and CN 115914014 B (#957), physical anti-drone navigation-spoofing transmitters; CN 117834239 A (#964), a mimic-defence firewall; CN 304151907 S, a design registration of an "industrial control honeynet" display model, judged on its title alone. And one paper row: Arunagirinathan et al. (2025), where "deception attacks" is the control-theory false-data term (Claude recommends it stand excluded).
- A28's opening clause (item 6).
- Amendments 6 and 7: keep or strike.
- The widened re-run of block O (item 6): yes or no.
- Optional: free full texts of BAG-HRF and Tan et al., if he finds any.

**12. Effect.** None on any input, card or number: no code, data, parameter, attack path, objective or candidate changes. Only Markdown files in `docs/` change. Nothing that feeds the evaluation is touched.

*Status: the nine borderline calls are the user's (15 November 2026); the tiers, the proposals, amendments 6 and 7 and the screening are Claude's first pass; searching for A17 and A29 closes with this entry as the protocol fixed it, apart from the re-run recommended in item 6; recorded 15 November 2026. Reference: `01-search-screening-record.md` §12–§17, `sources.md` #613–#988, `01-search-protocol.md` amendments 3–7.*

**D37 — Phase D's evaluation is fixed before any run on the testbed: leave-one-path-out, an attack simulation from every non-controller foothold, a coverage-only comparator, and the research question reworded (A12). D36's rulings are made, the physical testbed comes last (A16), and the explanation layer is built before TA-2 (A6). The user's choices, 16 November 2026.**

**1. Why now.** The user reported that TA-2 is on 27 November 2026, the first of A14's dates to become known, and asked that the project be ready by then: "at least project should be ready, tunning and test bad can be done after TA 2". TA-2's format, TA-3 and the final submission date are still unknown (A14). *[D45: it did not take place, and the guide says there is no TA-2 for now; there is no new date.]*

**2. D36's rulings (its item 11).** All the user's, 16 November 2026, each on Claude's lean:
- *Tiers:*
  - CN 122339846 A/B is T2.
  - CN 117675308 A is T1.
  - CN 121012683 A is T2, because §9's definition counts a Jay-type allocation as formal deception-placement optimisation in OT.
  - CN 121603304 B stays T1.
- *The OT gate:* it stands for CN 121356815 A and CN 120658528 A, and a zone level inside a score does not count toward the zone clause.
- *Exclusions:* the four patent exclusions stand (CN 116318314 B, CN 115914014 B, CN 117834239 A and CN 304151907 S), and so does the paper row Arunagirinathan et al. (2025).
- *A28's opening clause* becomes "open scholarly indexes, granted patents and published patent applications". The draft claim's "including granted patents" becomes "including granted patents and published patent applications".
- *Protocol amendments 6 and 7* are kept.
- *The widened re-run of block O* (D36 item 6) goes ahead. Its run sheet went to the user on 16 November, with the six power-network words as a separate block, so each query returns only records that carry one of them. Its results are screened in a later entry, before the freeze, as the protocol puts the literature part before it (§12). *[D38: screened, 16 November 2026.]*

The works that narrow the claim are now Park & Dagher and Dong et al. (D35), CN 122339846 A/B and CN 121012683 A. None threatens it, and A28's draft survives with the new opening clause. CN 121012683 A joins the citation shortlist as entry 56, as the shortlist said it would if ruled T2; entry 50, the synthesis table and `05-thesis-structure.md` §2.4 record the rulings.

**3. The testbed (A16): the modelled network carries the evaluation, and the physical build comes last.** The user: "test bed is least priority if everything else is done then we will go to testbed." Every Phase D number is computed on the modelled network; the VMs would demonstrate, not measure. A21 stays open.

**4. A12: the evaluation and the research question.** `03-evaluation-methodology.md`, new in this batch, fixes them before any of the new tests has run on the testbed. The user accepted Claude's three-part design ("this should be done"):
- *Leave-one-path-out* (§2), the guide's K-fold-style request (D32). Each path is held out in turn, and the placement chosen from the other four is scored on it.
- *An attack simulation* (§3), the guide's simulation request (D32). It takes every loop-free route, at most one hop longer than the shortest, from every non-controller foothold to every controller and path target, through the recorded connections in either direction. Every route is enumerated, so the result is exact and needs no seed.
- *The existing grid, weight sweep and structure check*, reported as before.

Two more things were added on 16 November:
- *A coverage-only comparator* (§4). It answers D36 item 6's question: does F's five-term objective add anything over attack-path blocking alone? Its primary form averages over every placement that reaches the highest coverage; the frozen greedy run on coverage alone is reported beside it. The user chose the averaged form once Claude raised greedy's arbitrary tie-break.
- *The research question* (§5), accepted by the user as worded:

> On the modelled testbed, does choosing decoy positions by the composite objective F — found by greedy and confirmed exact by MILP — catch attacks the optimiser was not given, at least as often and as early as betweenness-centrality placement, random placement and a coverage-only optimiser, at equal budget? The attacks are each attack path when it is held out of the optimisation, and simulated attack routes from every non-controller foothold to every objective.

The D20 wording is still reported against, with D24's caveat that its first clause follows from optimality.
- *Hypotheses and rules:* §5 fixes hypotheses H1–H3 and the rules that classify each as supported, mixed or not supported. The user's pre-registration (A15) restates them, and `scripts/evaluate.py` applies them.
- *Expectations:* §7 states what is expected before any run, including the expectation D33 asked for on the route OT Firewall → Engineering WS-2 → PLC-02.
- *Not added:* Park & Dagher's greedy rule (D35 item 5). Their rule places a honeypot at the node with the highest distance-discounted target value. That needs target values and a discount defined for their game, and this model has neither, so a copy could not be checked against theirs. The coverage-only comparator tests the composite objective directly instead. The user can still add the rule before the freeze, with its own entry.

**5. Two corrections Claude made while designing, stated rather than folded in.**
- *The footholds.* Claude's first design started the simulated attackers at P's three entry assets: the Engineering WS, the DMZ Jump Host and the OT Firewall. Greedy's published placement at B = 3 is exactly those three (D31, D33), so it would have caught every route at its first step by construction, which repeats F's Early term instead of testing it. The footholds were widened to every non-controller asset. The documented-entry population is kept as a secondary result, with that caveat.
- *The comparator.* The greedy form the user first approved breaks ties by scan order (§4 above).

*Disclosure:* Claude designed the populations and the comparator knowing D31's and D33's published placements. No leave-one-path-out or simulation output on the testbed existed when they were fixed. `scripts/evaluate.py` cannot produce one before the freeze, because it refuses to run without the freeze manifest.

**6. The explanation layer (A6) is built before TA-2.** The user's choice ("this must be done before ta 2").
- *Model:* `qwen3:4b`, Q4_K_M, 2.5 GB on the Ollama registry (#989, checked 16 November 2026). It fits the graphics memory of the user's laptop: an NVIDIA GeForce RTX 2050 with 4 GB, 16 GB RAM, from the user's screenshots of 16 November. *[D43: the tag `qwen3:4b` is Qwen3-4B-Thinking-2507, which cannot switch thinking off, and 2.5 GB is its size. The declared model is now `qwen3:4b-q4_K_M`. And the card also draws the laptop's screen, so the model may not fit entirely: D43 item 7.]*
- *Settings:* temperature 0 and thinking off, as the scoring notebook used greedy, non-thinking decoding (D26).
- *Checks:* every number and asset in an explanation is checked against the run, with a template fallback (`03-evaluation-methodology.md` §6). That section fixes now how the secondary research question is evaluated.
- *Timing:* the layer is built in a later batch. It is not an evaluation input, so it is not frozen.

**7. "Tuning".** The user listed tuning, with the testbed, as work for after TA-2.
- Under the evaluation-integrity rule no weight, K, rubric or input changes after the freeze. The weight sweep reports how the results move with the weights; that is reporting, not tuning.
- A change the user means by tuning that would alter an input is made before the freeze with its own entry, or after Phase D as a separately reported study.

**8. Verified on 16 November 2026, before this batch.**
- *Reproduction:* a fresh clone of `7c88be5` builds with `scripts/setup.py` and restores the committed review. Its three scripts reproduce D33 item 4 exactly:
  - `run_comparison.py 3`: greedy F 2.4175, centrality 1.2060, random mean 1.3229;
  - `sweep.py --sens`: 16 wins / 4 ties / 0 losses, and clause 2 in 18 of 20. The MILP is exact in all 20 cells and in all 84 sampled configurations;
  - `structure_check.py`: F is submodular and not monotone (1,104 violations), and g is not modular.
- *Self-test:* `scripts/evaluation_selftest.py` passes on its toy network. It matches every hand-computed value, runs every method unchanged end to end, and shows that the freeze check refuses a missing or changed manifest.
- *Not run:* `scripts/evaluate.py` was not run on the testbed.

**9. Effect.** No input, card, weight, method or number changes. The new code adds criteria: `src/evaluation/`, `scripts/evaluate.py`, `scripts/freeze.py` and `scripts/evaluation_selftest.py`. It calls the frozen methods unchanged.

**10. Next.**
1. The re-run's results, screened.
2. The user's pre-registration (A15).
3. The freeze: `scripts/freeze.py`, every check re-run, and the entry against D25.
4. Phase D.
5. The explanation layer.

*Status: the user's choices, 16 November 2026, on Claude's proposals; design fixed before any run on the testbed. Reference: `03-evaluation-methodology.md`, `src/evaluation/`, `scripts/evaluate.py`, `scripts/freeze.py`, `scripts/evaluation_selftest.py`, `formal-problem-definition.md` §8, `testbed-architecture.md`, `01-search-protocol.md` §13, `01-search-screening-record.md` §15, `01-thesis-citation-shortlist.md` entries 50 and 56, `research-synthesis-implementation.md`, `05-thesis-structure.md` §2.4, `00-action-items.md` A6, A12, A14, A15, A16, A17, A28, A29 and A32, `00-project-phases.md`, `00-project-index.md`, `README.md`, `sources.md` #989.*

**D38 — The widened re-run of block O is screened: one more paper narrows the claim, Zhan et al. 2026 (T2, the user's ruling); no patent does; A28 survives as worded. 16 November 2026.**

**1. What ran (protocol amendment 8).** D36 item 6's re-run, which the user approved in D37. He ran it on 16 November 2026 from the run sheet Claude sent:
- R1–R6: S1, S2 and S5 on OpenAlex and Semantic Scholar;
- R7, run P1c: S1 on Google Patents, narrowed to title, abstract and claims as P1n was.

The six missing words formed a separate block O′ in place of block O, so each query returned only records carrying one of them, and records the first runs had returned were dropped. That gives the new records of a full widened run, except works added to the indexes since the first runs that carry only block O's words; the update re-run (A17) covers those. R7's first attempt was typed into the browser's address bar, and Brave Search refused it as too long; it was re-run on Google Patents from a direct link. The classification run P3b also uses block O and was not repeated, as D36 item 6 did not include it; the thesis limitation says so (`01-search-protocol.md` §13).

**2. Papers.** R1–R6 returned 53, 28, 6, 39, 22 and 4 records: 73 distinct, 45 of them returned before. Zhan et al.'s backward round (§7.4) added 55 references new to the search; its forward round found none. The 83 new records are numbered 563–645:
- T2: 1, Zhan et al. (item 3);
- related (T1): 11. The most useful to cite is Kalinin et al. 2022 (#1010): it switches a hybrid honeypot's virtual topology in energy networks by rules, from an attack-development graph and ATT&CK techniques, with no objective function;
- excluded: 71. Of the 19 from the runs, 10 use a deception word in another sense, 6 have no deception asset and 3 are not works. The 52 references excluded carry no deception asset in their titles.

*A correction:* Claude's first pass marked Spitzner (2003), one of the references, as returned by the first runs. It was not, so it is a new record, related (T1).

**3. Zhan et al. 2026 is T2, the user's ruling** (#1000).
- *What it does:* a stochastic trilevel model, reduced to one MILP with CVaR, decides which grid components to protect and where to deploy honeypots against insider-enabled load-redistribution attacks, under a protection budget, on the IEEE 14-bus system.
- *What it lacks,* so far as its abstract shows: zones and conduits, ATT&CK-grounded paths and an interception stage, and random or centrality baselines.
- *Basis:* its full text is not free (D35), so the tier rests on the abstract, read on the page the user saved. It is now one of the [n] = 11 works the thesis cites from abstracts alone.
- *Why only now:* its abstract says "smart power grids", which block O's "smart grid" does not match.
- *Not a baseline* (§11.6): a different threat model, and only its abstract is free.

**4. Patents.** P1c returned about 145 publication numbers: 43 already in the patent arm and 102 new.
- *First round:* 7 pages read; the rest judged on titles and list snippets. The user's rulings on 16 November 2026, on Claude's leans:
  - *CN 117439810 A: T1.* It assigns honeynet trap nodes to host devices to cut the honeynet's own communication cost: where the honeynet runs, not where decoys meet attackers.
  - *CN 111756687 B: T1.* It maximises survivability under a budget by allocating six kinds of defence measure, honeypots among them, per service of a power-grid information system: general defence allocation, not decoy positions.
  - *CN 122293365 A: excluded,* confirmed under §9. It conceals grid nodes and lines from physical attackers: physical grid planning, not cyber deception.
- *Second round, Claude's, after the first draft of this entry:* the first round fell short of the first arm's standard. There, round 3 opened every excluded title of run P1n naming a cyber, industrial or power subject, and the arm's only T2 at that time had come from such a neutral title (`01-search-screening-record.md` §14.4).
  - 31 more pages were opened: 18 excluded titles of that kind, and 13 related titles suggesting a strategy, a configuration, an attack path or a power-sector honeypot.
  - All 13 related stay related. Of the 18 excluded, 5 prove related (T1): honeypots as side elements in power or nuclear systems, or as a data source. The other 13 stay excluded: decoy states, optimisers named after honeypots and similar.
  - None decides positions by an objective. The nearest, CN 118484310 A, assigns honeypots to host nodes by load, the kind ruled T1 in CN 117439810 A.
- *Result:* related (T1) 32, excluded 70, T2 0, T3 0; 38 pages read (#1012–#1049). The arm counts 1,496: T2 2, related (T1) 743, excluded 751.

**5. Effect on the claim (A28).** It survives as worded. *Confidence: likely,* resting on Zhan et al.'s abstract, page summaries read through a fetch tool, and machine translation.
- The works that narrow the claim are now Park & Dagher, Dong et al. and Zhan et al., CN 122339846 A/B and CN 121012683 A.
- Budgeted, formally optimised decoy placement in a power grid now has two papers, Dong et al. and Zhan et al. D36 already ruled out any claim to be first there.
- No work found combines IEC 62443 zones and conduits as numeric inputs, a scored interception stage along ATT&CK-grounded attack paths, and validation against random and centrality baselines.

**6. What else it shows.**
- *The gap was real:* the one work that narrows the claim was returned only through the new words.
- *The title rule's exclusions are again unsafe* (D36 item 8): 5 of the 18 opened proved related, though none proved T2.

**7. Record-keeping.**
- `01-search-protocol.md`: amendment 8 (§4, §8) and the limitation (§13), with its old wording kept;
- `01-search-screening-record.md`: §18 (new), its header and notes on the totals and limitations;
- `sources.md` #990–#1049: the amendment, the runs, the citation rounds, the outcome, the T2, the kept papers and every patent page read; update lines on #623 and #642;
- `01-thesis-citation-shortlist.md`: entry 57, Zhan et al.;
- `research-synthesis-implementation.md`'s landscape table and `05-thesis-structure.md` §2.4;
- `00-action-items.md` A17, A28 and A29;
- `00-project-phases.md` and `00-project-index.md`.

**8. Effect.** None on any input, card or number. Only Markdown files in `docs/` change.

*Status: the user's rulings, 16 November 2026; the rest of the screening is Claude's first pass, which he can question before the freeze. Searching for A17 and A29 closes here, apart from the update re-run within a month of submission (A17). Reference: `01-search-screening-record.md` §18, `01-search-protocol.md` §4, §8 and §13, `sources.md` #990–#1049.*

**D39 — The user's pre-registration for Phase D (A15), adopted before any Phase D run. Drafted by Claude on 17 November 2026 and corrected after an independent review on 18 November; adopted by the user on 18 November 2026.**

This entry is committed before any leave-one-path-out or attack-simulation result exists on the testbed. `scripts/evaluate.py` cannot produce one yet: it refuses to run until the freeze.

**1. What I accept in advance.** A negative or mixed result, reported honestly, is an acceptable outcome of this project. I will report the results as they come out, and I will not change any input, weight, rule, definition or method after seeing them. A defect is code that does not do what this entry and `03-evaluation-methodology.md` §2–§5 state. Its fix changes no rule, input or definition; it gets its own entry stating its effect on every verdict, and a new freeze. Both runs are reported, and the corrected run is the result.

**2. The question** (proposed by Claude and accepted by me as worded, 16 November 2026, D37): On the modelled testbed, does choosing decoy positions by the composite objective F — found by greedy and confirmed exact by MILP — catch attacks the optimiser was not given, at least as often and as early as betweenness-centrality placement, random placement and a coverage-only optimiser, at equal budget? The attacks are each attack path when it is held out of the optimisation, and simulated attack routes from every non-controller foothold to every objective. Results are also reported against the D20 wording (`formal-problem-definition.md` §8), with D24's caveat that its first clause follows from optimality.

**3. The test.** Default weights (1, 1, 1, 1, 0.1); budgets B = 1, 2, 3 and 4.
- *A comparison holds* at a budget when greedy is not below its comparator by more than 10⁻⁹ (absolute; `TOL` in `scripts/evaluate.py`). A smaller difference is a tie, and a tie holds.
- *H1, held-out interceptions:* each attack path is left out of the optimisation in turn, and I count how many of the five held-out paths the placement chosen from the other four still catches. Greedy against centrality, and against the mean of the 30 random placements.
- *H2, simulated detection rate and earliness, primary population:* greedy against centrality, and against the mean of the 30 random placements.
- *H3, simulated detection rate, earliness and held-out interceptions:* greedy against the coverage-only optimiser, averaged over all of its tied best placements.
- *Verdicts:* at a budget, a hypothesis holds if every one of its comparisons holds there. It is supported if it holds at all four budgets, not supported if it holds at none (even where some of its comparisons hold), and mixed otherwise. Every verdict is reported with its wins, ties and losses, and a supported verdict with no win is labelled "supported (ties only)". I report the three verdicts separately and do not combine them into one score.
- *What answers the question:* H1–H3 together. On held-out paths only interception is tested; held-out earliness and criticality-weighted protection are reported as counts.

**4. Definitions.** Terms not defined here mean what `03-evaluation-methodology.md` §2–§4 say, as committed with this entry; the frozen code computes them.
- *Primary population:* the footholds are the seven assets other than the Attacker node and the three controllers, and the objectives are every controller and every path target. Routes are loop-free, at most one hop longer than the shortest, and use the recorded connections in either direction, never through the Attacker node. Each reachable foothold–objective pair weighs the same, and its routes share that weight equally. A pair whose foothold is its objective is skipped, and an unreachable pair carries no weight.
- *Detection:* a route is detected at its first decoy, the foothold included. Earliness is (n − k)/(n − 1) for a route of n assets detected at its k-th, and 0 if it is not detected.
- *How the comparators enter:* centrality and random do not read the paths, so they place the same decoys in every fold. The coverage-only optimiser's tied best placements are recomputed on the four training paths of each fold and averaged there. Random is 30 placements drawn with seed 42, judged by their mean. The comparators always place exactly B decoys; greedy places fewer when no further decoy raises F.
- *The candidate set:* every fold keeps the reviewed set L. Filter 1 derived it with all five paths, so a fold's L can still hold assets that lie only on its held-out path: for P3, the OT Firewall and Engineering WS-2. Greedy never places such an asset, because it raises no term of F on the training paths; centrality, random and the coverage-only optimiser can.
- *Greedy and the MILP:* greedy's own placement is what H1–H3 judge, in every cell and fold. A run in which the MILP scores below greedy on the same paths is void (D24). After the run, the F of greedy's and the MILP's placements in every cell and fold, and whether any other placement reaches greedy's F, are computed from the results file with the frozen `metrics.score`. Any case where greedy is not the unique optimum is reported beside the verdicts.

**5. How Phase D runs.** On a database rebuilt from the frozen seed with the committed review restored; the results entry records that an export from it equals `data/review/plausibility_review.csv` byte for byte. The command is `uv run python scripts/evaluate.py --json data/results/phase-d.json`, and the results file is committed with the results. Wins, ties and losses, and every count the script does not print, are tallied from that file by the same 10⁻⁹ rule.

**6. Also reported, as counts:** every comparison over all 20 cells of the declared grid; the simulation at zero and two extra hops and from the documented entry points; the coverage-only greedy form; criticality-weighted protection and detection before the objective; and the F-based grid, the weight sweep and the structure check, as before. Greedy never losing on F follows from its optimality here, so I do not present it as evidence that F is a good objective.

**7. What I expect, before running** (`03-evaluation-methodology.md` §7, as corrected with this entry):
- *Documented entry points:* greedy at B = 3 holds all three, so it should catch every route there at its first step. That population is reported but not counted toward H2.
- *Primary population:* H2 is at risk. Routes that start at the HMI, the Historian, Engineering WS-2 or the Backup Control Switch do not start at any of P's entry assets, so a placement of those assets cannot catch them at their foothold. Centrality favours assets that many shortest paths of the recorded network cross, so it may detect more routes there than greedy does.
- *Leave-one-path-out:* holding out P1 or P4 leaves the Engineering WS on the other path, and holding out P2 or P5 leaves the DMZ Jump Host on the other, so those four are expected to be caught at the held-out path's first step whenever the budget lets greedy keep those assets. P3 is the only path through the OT Firewall and Engineering WS-2, so with P3 held out greedy cannot catch it at any budget (item 4, the candidate set); the comparators can.
- *The route OT Firewall → Engineering WS-2 → PLC-02:* caught only by a placement holding the OT Firewall (greedy holds it only from B = 3) or Engineering WS-2.

**8. The explanation layer (secondary question).** Greedy's placement at B = 1–4 under the default weights, explained by `qwen3:4b` (Q4_K_M) at temperature 0 with thinking off. The prompt, the model tag and both checks are committed before the four counted explanations are generated, and "first try" means the first generation after that commit. I report how many passed both automatic checks on the first try, the failures by kind, and how long each took on my laptop. I rate the four as clear, partly clear or unclear for a reader new to the project, reported as counts. This is a small check, not a user study. *[D43, 24 November 2026: the model tag is now `qwen3:4b-q4_K_M`, on my choice, before any counted explanation; the tag `qwen3:4b` is a thinking-only model.]* *[D44, 26 November 2026: made once, on 25 November. 4 of 4 passed both checks on the first try, with no failures, in 8.8 to 10.5 seconds each. I rated 3 clear, 1 partly clear and 0 unclear, with Claude's review of each text in front of me.]*

**9. Next.** The freeze (`scripts/freeze.py`) follows this entry, then Phase D. Its results get their own entry, whichever way they go.

**10. Made with this entry** (record-keeping; no rule, input or code changes):
- `03-evaluation-methodology.md`: §3's detection-rate wording states its weights; §5's verdict rule and tolerance are stated as `scripts/evaluate.py` applies them; §6 and §8 carry items 8 and 5's run rules; and §7 is corrected in two places, with the old wording kept in notes. It said such routes "pass none of P's entry assets", which is false, since the Historian connects to the OT Firewall and Engineering WS; and it said greedy would miss held-out P3 "unless spare budget or Engineering WS-2 covers it", which greedy's stopping rule rules out.
- `formal-problem-definition.md` §8: it called the research question "the user's wording"; it was proposed by Claude and accepted by the user as worded.
- `00-action-items.md`: A15 is done (its note planned the user's own wording, and he adopted this text instead); the A12 and A32 notes, stale since D38. `00-project-phases.md`.
- An independent review, by a separate agent that had not seen the draft written, checked it against the methodology and the code on 18 November 2026. Claude verified each finding against the code; all twelve are reflected above.

*Status: drafted by Claude, the project's AI assistant, on 17 November 2026, restating `03-evaluation-methodology.md` §5 and §7; corrected on 18 November 2026 after the independent review; read and adopted, unedited, by Naitik as his pre-registration on 18 November 2026, before any Phase D run. Reference: `03-evaluation-methodology.md` §2–§8, `scripts/evaluate.py`, `src/evaluation/`, D24, D32, D37, D38, `00-action-items.md` A15.*

**D40 — The evaluation inputs are frozen: `data/freeze/manifest.json` holds the SHA-256 of the 19 files that feed Phase D, at commit `bc93d85`. Every check, re-run on a fresh clone, reproduces D33 exactly. Against D25, greedy's record against centrality rises from 5 to 16 wins, §8's clause 2 falls from 20 to 18 of 20, and the instance is no longer modular. No input or code changes. 19 November 2026.**

**1. What is frozen.** `scripts/freeze.py` (D37) wrote the manifest on a fresh clone of `bc93d85`, the D39 commit, with a clean working tree. It lists the files of `03-evaluation-methodology.md` §8:
- `requirements.lock`;
- `data/schema.sql`, `data/seed.sql` and `data/review/plausibility_review.csv`;
- the eleven Python files of `src/graph_model/`, `src/optimizer/`, `src/evaluation/` and `src/plausibility/`;
- `scripts/evaluate.py`, `sweep.py`, `run_comparison.py` and `structure_check.py`.

`scripts/evaluate.py` refuses to run if any of them differs from the manifest. The manifest is committed with this entry (2,077 bytes, SHA-256 `6b0626391ccb…`). None of these files has changed since `7c88be5`, where D37 item 8 last reproduced D33, except `src/evaluation/` and `scripts/evaluate.py`, which were new in `400e17a` and are unchanged since.

**2. How it was checked** *(verified, 19 November 2026)*.
- `uv run scripts/setup.py` built the pinned environment on the fresh clone (Python 3.13.18, every package as in `requirements.lock`, Node.js v24.19.0 from `.venv`) and a database from the frozen schema and seed.
- `review_io.py check` passed, and `restore` restored the 10 confirmed cards. An export with `--require-complete` (10 of 10 confirmed, 9 pass Filter 1) equals the committed `data/review/plausibility_review.csv` byte for byte (SHA-256 `f61f51ab4cfd…`).
- `check_frozen`, imported from `scripts/evaluate.py` without running it, accepts the manifest. `scripts/evaluate.py` was not run.

**3. Every check re-run on that database.** Each output matches D33 item 4 exactly.
- *`run_comparison.py 3`:* greedy, distorted greedy and the MILP place the DMZ Jump Host, Engineering WS and the OT Firewall (F 2.4175). Centrality places the DMZ Jump Host, Engineering WS-2 and the OT Firewall (1.2060), and random placements average 1.3229.
- *`sweep.py --sens`:*
  - against centrality, 16 wins (10 swap, 6 decline) / 4 ties / 0 losses, resting on 6 distinct placement disagreements;
  - greedy equals the exhaustive optimum in 20 of 20 cells;
  - the MILP is exact in all 20, and in all 84 sampled configurations. The smallest rounding margins are 17,426 units on the grid and 15,074 in the sample, against bounds of 19 and 20;
  - distorted greedy is below greedy in 0 of 20;
  - §8's clause 2 holds in 18 of 20. It fails at B = 1, δ = 3 (a swap) and at B = 4, δ = 3 (a decline).
- *`structure_check.py`:* F is submodular and not monotone (1,104 violations). Distorted greedy's preconditions hold, and the gain part g is not modular (1,584 violations).
- *`evaluation_selftest.py`:* passes on its toy network, the only network it reads.

**4. The close cell, re-measured as D33 item 6 required.** At B = 1, δ = 3 greedy places Engineering WS (F 0.7265) and centrality the DMZ Jump Host (0.7091), a lead of 0.0174.
- *Method:* each declared input below was varied alone, in memory only, on the frozen code. Crit was recomputed by `compute_criticality`, greedy and centrality were run at B = 1 with weights (1, 1, 1, 3, 0.1), and a bisection found the value at which greedy's lead falls within 10⁻⁹.
- *The RTU's process share,* s, with PLC-01 and PLC-02 at (1 − s)/2 each: the lead reaches zero at s ≈ 0.491. The declared share is 1/3.
- *The OT DMZ's SL,* t, set as seven equal SL-T cells of 4t: the lead reaches zero at t ≈ 0.463. The declared SL is 0.607.
- Past either value greedy places the DMZ Jump Host, the cell becomes a tie, and clause 2 holds there. A scan of each range at 201 points found no other crossing.

*Against D33's figures.* D33 quoted "about 0.62–0.69" and "about 0.31–0.35". The combined review computed them on the slate's values, before the edge-level ConduitSL, and D33 expected the thresholds to be lower now.
- The share's threshold is lower, as expected.
- The SL's is higher, so a smaller fall flips the cell. Read literally, D33's expectation was wrong for it.
- Both now lie nearer the declared values, so the cell is more fragile than D33's figures said.
- The review's method is not recorded in the repository, so how much of the difference comes from method rather than inputs is *unconfirmed*.

**5. The effect against D25** (D31 item 8; `03-evaluation-methodology.md` §8). D25's numbers were recorded on 30 September 2026. Every D25 number in the table below was reproduced today at commit `ebcaaa4` with `--legacy-d25`, except the fragility row's threshold, which is quoted from D25's text.

*What changed in between.* Each change had its own entry, which stated its effect at the time.
- *L:* five seeded candidates that bypassed Filter 1 (the DMZ Jump Host, the Historian, Engineering WS-2, the HMI and PLC-02) became the nine that passed the review (D26, D30, D31), with five new Filter 2 scores (D31).
- *P and E:* P5 was added (D27), two step labels changed (D28), four connections were added (D30), and each path got an explicit target (D33, A36).
- *F's inputs, all D33:* unweighted betweenness (A35); declared SL-T vectors and process shares (A37); the edge-level ConduitSL (A38); Crit's additive form (A40); Engineering WS-2's risk, raised under A43; and Early's (n − s)/(n − 1) endpoint.
- *Unchanged:* the defaults of α to ε, K = 4, the five methods and the 20-cell grid.

| | D25 | Frozen inputs | Which way it cuts |
|---|---|---|---|
| Instance | 5 candidates, 4 paths. g is modular: no path meets two candidates | 9 candidates, 5 paths. g is not modular: all five paths meet two or more | For the method: greedy equalling the optimum is now a finding for this one instance, not a construction (D25's claim rule) |
| B = 3, default weights | All four methods place the DMZ Jump Host, Engineering WS-2 and the Historian (F 1.2170); random mean 0.8942 | Greedy: the DMZ Jump Host, Engineering WS and the OT Firewall (2.4175). Centrality: the DMZ Jump Host, Engineering WS-2 and the OT Firewall (1.2060). Random mean 1.3229 | The methods now disagree at the headline budget. F values are not comparable across the two columns, because F's inputs and Early's endpoint differ |
| Grid against centrality | 5 wins (5 swap, 0 decline) / 15 ties / 0 losses, on 2 distinct disagreements | 16 wins (10 swap, 6 decline) / 4 ties / 0 losses, on 6 | For the method on its face. But 0 losses is implied by optimality in both columns, so the count measures disagreement, not whether F is a good objective |
| §8's clause 2 | 20 of 20 | 18 of 20 | Against the method |
| Greedy = exhaustive optimum | 20 of 20, by construction | 20 of 20 | — |
| MILP exact | 20 of 20, and all 68 sampled configurations | 20 of 20, and all 84 sampled | — |
| Smallest rounding margin | 3,826 units (bound 16); 413 in the sample (bound 17) | 17,426 (bound 19); 15,074 in the sample (bound 20) | Wider: the exactness checks sit further from rounding |
| Distorted greedy below greedy | 3 of 20, all at δ = 3 | 0 of 20 | Reported, not claimed: one instance says nothing about the guarantee's value in practice |
| F's structure | Submodular, not monotone (16 violations) | Submodular, not monotone (1,104) | — |
| Fragility | δ = 3 sits just below the first decline threshold (the HMI's, at 3.025) | The close cell's lead is 0.0174 (item 4) | Both depend on where the declared values sit |

*Overall.*
- On F, the proposed method's standing against centrality is stronger than at D25: more wins, on more distinct disagreements, on an instance that is no longer trivial.
- Clause 2 is weaker, and the close cell is fragile.
- None of this is a Phase D result. On F greedy cannot lose here, because it is optimal (D24; D39 item 6). Every change since D25 was made with D25's numbers known, and D33's with D31's known too (D33 item 1).
- The research question is answered by H1–H3, on held-out paths and simulated routes. No held-out or simulation result on the testbed existed when any of these inputs was chosen.

**6. What the freeze means from now.** Each point follows from rules already recorded; none is new.
- No frozen file changes before Phase D runs. A change needs its own entry stating its effect, and a new freeze. A defect is handled as D39 item 1 states.
- A method found by the update re-run (A17) can no longer become a Phase D baseline. Neither can Park & Dagher's rule, which D37 item 4 left open until the freeze. Either would be related work, or a separately reported study after Phase D (D37 item 7), as tuning is.
- The explanation layer (A6) is not an evaluation input (D37 item 6). It is built outside the four frozen packages, so building it changes no frozen file.

**7. Made with this entry** (record-keeping; no input or code changes).
- `03-evaluation-methodology.md` §8: step 3 is marked done.
- `00-action-items.md`: A12, A16, A20, A29 and A32 are marked done. A20 had been done since D31, A12 and A16 since D37 (with A12's rules fixed by D39), and A29's searching since D38, but their IDs were not struck. A32 closes with this entry. A11's row has had one cell too many since before D37; it is repaired, and its words are kept.
- `00-project-phases.md`: a D40 update, and notes on the overview and Phase D.
- `README.md`: the data row names `data/freeze/`. The line calling D33's run pre-freeze gets a note, and so does the line saying five inputs are still open, which has been stale since D33.
- `formal-problem-definition.md` §4: the same "pre-freeze" line, stale since D33, gets a note.
- `00-repository-structure.md`: `data/freeze/` is added. The file also put Phase D's outputs in a top-level `/results`, while D39 item 5 fixed the results file at `data/results/phase-d.json`. The D39 batch missed this; a note now says D39 governs.
- D33 item 6: an inline note gives the re-measured thresholds.

*Now stale, for the next documentation pass:*
- `02-system-flow.md` §8 says "§7.3 continues as A12, which now gates Phase D"; A12 is done.
- `05-thesis-structure.md`'s priority list, item 3, says Phase D is gated on A32, A35–A38, A40, A12 and A15; all are done.
- `03-honest-review.md` says a re-run of the OT keywords is recommended before the freeze; D38 made it.

**8. Next.**
1. Phase D, on a fresh clone of the pushed commit, as D39 item 5 states. Its results get their own entry, whichever way they go.
2. The explanation layer (A6).
3. The TA-2 presentation.

*Status: Claude's work on the user's instruction of 19 November 2026 to start the freeze, which D39 item 9 put next; verified as in items 2–5. Not independently reviewed. Reference: `data/freeze/manifest.json`, `scripts/freeze.py`, `scripts/evaluate.py`, `03-evaluation-methodology.md` §8, D24, D25, D31, D33, D37, D39, `00-action-items.md` A12, A16, A20, A29 and A32, `00-project-phases.md`, `README.md`, `formal-problem-definition.md` §4, `00-repository-structure.md`.*

**D41 — Phase D, run once as pre-registered: H1, H2 and H3 are all mixed. The composite objective's placement holds every comparison at a budget of two decoys. It fails at four, where it places three decoys against the comparators' four, and on held-out paths at one. Greedy is the unique F-optimum in all 120 cells and folds. No input, code or rule changes. 19 November 2026.**

**1. The run.** On a fresh clone of `b43de49` (D40), as D39 item 5 states:
- `uv run scripts/setup.py` built the pinned environment (Python 3.13.18) and a database from the frozen schema and seed. The committed review was restored (10 cards, 9 pass Filter 1), and an export equals `data/review/plausibility_review.csv` byte for byte.
- `uv run python scripts/evaluate.py --json data/results/phase-d.json` ran once, at 17:17 UTC, in 2.3 seconds. Every frozen file matched the manifest (`bc93d85`). The results file (SHA-256 `3081026ed338…`) is committed with this entry.
- Every win, tie and loss was re-counted from the results file by the 10⁻⁹ rule, separately from the script's own tallies. The two agree exactly.

**2. The verdicts** (default weights, B = 1 to 4; the rules of D39 item 3).

| Hypothesis | Holds at | Verdict | Wins / ties / losses |
|---|---|---|---|
| H1: held-out interceptions, against centrality and random | B = 2, 3 | mixed | 4 / 0 / 4 |
| H2: simulated detection and earliness, against centrality and random | B = 1, 2 | mixed | 9 / 2 / 5 |
| H3: the same two, and held-out interceptions, against the coverage-only optimiser (ties averaged) | B = 1, 2 | mixed | 6 / 3 / 3 |

*By budget:*
- *B = 1:* H1 fails. Greedy catches 0 of the 5 held-out paths; centrality catches 2, and random 1.43 on average. In the simulation greedy ties centrality, which places the same decoy, and beats random and the coverage-only optimiser.
- *B = 2:* all three hold. Greedy catches 4 held-out paths, against 3, 2.53 and 0.75. Its detection (0.555) and earliness (0.439) equal or exceed every comparator's.
- *B = 3:* H1 holds, with 4 against 3, 3.47 and 1.67. H2 and H3 fail on detection only: 0.692, against random's 0.716 and the coverage-only optimiser's 0.710. Greedy's earliness, 0.583, is the highest.
- *B = 4:* none holds. The one comparison greedy wins there is held-out paths against the coverage-only optimiser (4 against 3.03). Centrality catches all 5 held-out paths and detects 0.779; random catches 4.10 and detects 0.826.

*The answer to the research question* comes from H1–H3 together (D39 item 3), so it is mixed. At equal budget, F's placement caught unseen attacks at least as often and as early as every comparator at a budget of two. It did not at four, and not on held-out paths at one.

**3. What drives the verdicts.** The facts here are verified from the placements in the results file.
- *B = 4:* greedy's placement is its B = 3 placement, in every weighting and every fold. At the default weights its three decoys already catch all five paths at their first step. A fourth decoy raises no gain term and adds Risk and Cost, so greedy stops. The comparators always place B (D39 item 4), and their fourth decoy catches more: centrality's includes Engineering WS-2, which catches held-out P3. *[D48: wrong. Centrality has caught P3 since B = 2, with the OT Firewall. Its fourth decoy is Engineering WS, which catches held-out P1 and P4. No number or verdict changes.]*
- *B = 1:* when P1 or P4 is held out, the single decoy goes on the DMZ Jump Host, the entry of P2 and P5. When P2 or P5 is held out, it goes on the Engineering WS, the entry of P1 and P4. When P3 is held out, it goes on the DMZ Jump Host. No held-out path is caught. That paths share entry assets was named in advance as a limit of the test (`03-evaluation-methodology.md` §2).
- *Earliness and detection:* greedy's decoys sit on P's entry assets, so routes that start there are caught at their first step. Routes from the HMI, the Historian, Engineering WS-2 or the Backup Control Switch are caught only if they pass one of those assets. F credits only the modelled paths, so once P is covered it sees no value in reaching more routes. *(That this is the main mechanism is Claude's reading, likely.)*

**4. The expectations of D39 item 7, against the outcomes.**
- *Documented entry points:* confirmed. Greedy detects every route there at its first step at B = 3 and 4 (1.00 detection and earliness).
- *Primary population:* H2 was at risk, and it is mixed. Centrality detected more routes than greedy only at B = 4. Random detected more at B = 3 and 4, which was not stated in advance.
- *Leave-one-path-out:* confirmed at B = 2 to 4. P1, P2, P4 and P5 are caught at their first step, and P3 never. At B = 1 the budget cannot hold both entry assets, so none is caught. Item 7's condition, "whenever the budget lets greedy keep those assets", covers this, but the zero itself was not stated in advance.
- *The route OT Firewall → Engineering WS-2 → PLC-02:* confirmed. Greedy catches it at its foothold from B = 3, and centrality from B = 2.

**5. The post-run checks of F (D39 item 4).** With the frozen `metrics.score`, in all 20 cells and 100 folds:
- greedy's placement has the best possible F;
- no other placement of at most B candidates reaches that F, so greedy is the unique optimum everywhere and no exception needs reporting;
- the MILP placed the same decoys as greedy in all 120 and is never below it, so no run is void (D24).

Distorted greedy differed from greedy in one fold: B = 3 under δ = 3, with P5 held out.

**6. Also reported, as counts** (D39 item 6; in full in `03-phase-d-results.md` §5 and §7).
- *All 20 cells, greedy's wins / ties / losses* on held-out interceptions, then simulated detection:
  - against centrality, 7/3/10 and 9/4/7;
  - against random, 9/0/11 and 10/0/10;
  - against the coverage-only optimiser, 14/5/1 and 5/5/10.

  On earliness: centrality 7/3/10 and 9/4/7, random 14/0/6 and 14/0/6, and the coverage-only optimiser 15/5/0 and 9/5/6.
- *Slack 0 and slack 2:* greedy's losses again fall at B = 3 and 4. *Documented population:* greedy never loses.
- *The coverage-only greedy form:* greedy never loses to it. It places the same decoys as greedy on all five paths, and greedy wins on held-out paths at B = 2 to 4.
- *Criticality-weighted protection of held-out paths:* greedy loses to centrality at B = 1 and 4, and to random at B = 1. *Detection before the objective:* it loses to centrality and to random at B = 4.
- *The F-based grid, the weight sweep and the structure check,* re-run on the Phase D database: their output equals D40's byte for byte.
- *The D20 wording:* clause 1 holds by optimality. Greedy's F is above the random mean in all 20 cells; against centrality it is higher in 16 and equal in 4, where centrality places the same decoys. Clause 2 holds against centrality in 18 of 20.

**7. No defect was found** (D39 item 1). The re-count matches the script's verdicts and tallies exactly, and every post-run check passes.

**8. What the thesis may claim** is set out in `03-phase-d-results.md` §10, for this one modelled network.
- *It may report:* the pattern by budget above, and that greedy found the unique best F everywhere, confirmed by the MILP.
- *It may not claim:*
  - that F's placements catch unseen attacks better than the baselines in general;
  - anything statistical;
  - that a larger budget improves F's placements, since greedy places at most three decoys under the default weights.

**9. Made with this entry** (record-keeping; no input, code or rule changes).
- `data/results/phase-d.json`: the results file (D39 item 5).
- `03-phase-d-results.md`, new: the results in full, written for a reader new to the project. Category Evaluation, 💾 Offline, registered in `00-project-index.md`.
- `03-evaluation-methodology.md` §8: steps 4 and 5 are marked done.
- `00-project-phases.md`: a D41 update, and notes on the overview and Phase D. Phase D's primary question is answered; its secondary question, the explanation layer's four counted explanations, remains.
- `00-action-items.md`, A28, and `research-synthesis-implementation.md`'s statement of the claim: item 10's change.
- `README.md`: a Phase D section, and the data row names `data/results/`.
- `00-repository-structure.md`: `data/results/` in the layout.

**10. The novelty claim's validation clause (A28): the user's choice, 19 November 2026.** The draft claim ended "validated against random and centrality baselines". With the verdicts mixed, "validated" could read as "shown to be better than". The user chose "evaluated against random and centrality baselines". The clause still names the baselines that the prior-art search checked (D35, D36, D38), and the rest of the draft is unchanged.
- *Disclosure:* the wording was chosen after seeing these results. It weakens the claim, and it changes no input, rule or result.
- `03-commercial-prior-art-analysis.md` and the archival `03-honest-review.md` quote older wordings of the clause ("validated against baseline placement strategies", "validated against baselines"). Their analysis does not depend on the verb, so they are left as they are.

**11. Next.**
1. The explanation layer (A6). Its prompt, model tag and checks are committed before the four counted explanations are generated (D39 item 8).
2. The TA-2 presentation.

*Status: Claude's run of Phase D on the user's instruction of 19 November 2026, after the D40 push. The verdicts are the output of the pre-registered rules; item 3's reading of the mechanism is Claude's; item 10 is the user's choice. Not independently reviewed. Reference: `data/results/phase-d.json`, `03-phase-d-results.md`, `scripts/evaluate.py`, `03-evaluation-methodology.md` §2–§8, D24, D37, D39, D40, `00-action-items.md` A28.*

**D42 — The explanation layer (A6) is built, and its rules are fixed before the four counted explanations. The prompt, the declared model (`qwen3:4b`, Q4_K_M, temperature 0, thinking off) and the two checks are in `src/explain/`, committed with this entry, as D39 item 8 requires. It was tested against a stand-in model only; the real model runs on the user's laptop. No input, frozen file or result changes. 21 November 2026.**

**1. What is built.**
- `src/explain/` (new) builds the facts and the prompt, asks the model once, checks the text, and falls back to a template. It sits outside the four frozen packages and only reads them.
- `POST /runs/{id}/explain` (the API's eleventh endpoint) explains a stored run of the proposed method. Each explanation served goes into the `explanations` table, which the schema has had since Phase B, so the frozen schema does not change.
- Screen 1 gains an *Explain this placement* button. The panel shows the model's text with a line saying it was checked, or the template with the reason.
- `scripts/explain_counted.py` has three commands: `check`, `run` (the counted run, once) and `rate`.
- `scripts/explain_selftest.py` runs 37 checks against a stand-in Ollama server.

**2. The facts the model is given,** for a placement at budget B:
- the network's counts (9 candidate positions, 5 attack paths) and the weights;
- what F rewards and penalises, in words;
- the budget, the placement and its six scores;
- each path it catches, with the step, the path's length, the catching asset and the path's target;
- the paths it misses, by label only;
- the number of baselines (2), centrality's placement, scores and caught paths, and the mean scores of the 30 random placements (seed 42).

The comparators are computed with the frozen baselines, and every score is given to two decimals. When greedy or the MILP places fewer than B decoys, one sentence says that no further decoy raises F.

**3. The prompt.** The system prompt keeps `02-ai-role.md` §4's guardrail: explain the placement, never suggest another. It adds four rules that the checks enforce:
- use only the facts;
- write every number as digits, exactly as given;
- do not calculate, convert to percentages or round differently;
- name only assets that appear in the facts.

The task asks for under 150 words on three points: the locations and the paths each catches, how early, and the comparison with the two baselines. The exact text is in `src/explain/__init__.py`.

**4. The two checks, made exact.** These implement `03-evaluation-methodology.md` §6.
- *The number check.*
  - The numbers in a text are its numerals and the number words zero to twenty and thirty. Ordinals ("first step") are not counted.
  - Digits inside asset names (PLC-01), path labels (P1–P5), ATT&CK technique IDs and "IEC 62443" are not numbers.
  - A number passes if, rounded to two decimals (half up), it equals a number of the facts rounded the same way.
- *The asset check.*
  - An asset is named when its recorded name appears as a whole word, in any case, matched longest first, so that "Engineering WS-2" is not read as "Engineering WS". For "PLC-03 (RTU)", "PLC-03" and "RTU" count too.
  - The Attacker node is not an asset.
  - A named asset passes if it is in the placement or in centrality's placement, or lies on an attack path through either. The facts name no random placement, so random adds no allowed asset.
- *What replaces a text.* A text that fails either check, is empty, or does not arrive (an error or a timeout) is replaced by the template. The template is built only from the facts' numbers and names, and the self-test confirms that it passes both checks in all 20 cells of the declared grid.
- *Thinking.* A thinking trace in a reply is recorded as a deviation from the declared settings. The text is still judged by the two checks alone. *[D43: a trace in the text closed by `</think>` alone now counts too.]*

**5. The settings.**
- *Model and decoding:* `qwen3:4b` *[D43: `qwen3:4b-q4_K_M`]* with `think: false`; temperature 0, seed 0, a 4,096-token context and at most 512 tokens out.
- *One try:* one request per explanation, never retried.
- *Sources:* the Ollama API fields come from its documentation (#1050, #1051, #1053). Its `/api/show` page could not be fetched (#1052), so `check` prints what the user's own Ollama reports.

**6. How the counted run is kept a first try (D39 item 8).**
- *`run` refuses* if `data/results/explanations.json` exists, if `src/explain/` or the script has uncommitted changes, if a frozen file differs from the freeze manifest, or if Ollama is not ready.
- *`run` records* the commit, the Ollama version and the model's digest and quantization. It writes after each explanation, so no first try can be lost.
- *`check` generates no explanation.* Its one warm-up request asks for a single word.
- *The API holds back.* Until the counted record exists, it serves the template without calling the model, so the Explain button cannot use up a first try.
- *What "first try" means:* the first generation for each of the four placements after the commit of this batch.

**7. What the user does next** (`04-setup-guide.md` §7, new).
1. Install Ollama on the Windows host and `ollama pull qwen3:4b` *[D43: `ollama pull qwen3:4b-q4_K_M`]*. Make it reachable from the Kali VM, and set `IDECOP_OLLAMA_URL` there.
2. Run `uv run python scripts/explain_counted.py check` until it says READY.
3. Run `run`, once. Then run `rate`, judging the model's own four texts as clear, partly clear or unclear.
4. Commit `data/results/explanations.json`. D43 records the counts. *[D43: D44 records them; D43 amends the model first.]* *[D44: committed as `12edc80`, and recorded.]*

**8. Verified, and not.**
- *Verified on 21 November 2026, on Linux:*
  - the 37 self-test checks;
  - `check`, `run` and `rate` end to end against the stand-in, with every refusal;
  - Screen 1 in Chromium, in three states (before the counted run, a passing text and a failing text), and for a baseline's run;
  - the frontend build;
  - `check_frozen`, which still passes.
- *Not verified:* a real model's output, Ollama on Windows, and the route through VMware's network. The user's `check` and counted run test them. *[D44: all three worked in the counted run.]*

**9. Effect.** No input, rule, result or frozen file changes, and the freeze check passes. The explanation layer is not an evaluation input (D37 item 6).

**10. Made with this entry** (record-keeping).
- `03-evaluation-methodology.md` §6 points here for the exact rules.
- `02-ai-role.md` Part A gets notes on the model, the input, the prompt, output handling and evaluation.
- `02-prototype-architecture.md` gets notes on its module list, routes and run commands.
- `04-setup-guide.md` gains §7 and troubleshooting rows, and its note on Ollama is updated.
- `02-data-model.md`'s route table and `00-glossary.md`'s Phi-4-mini entry get notes.
- `README.md`: the layout, the endpoint count and *Running it*.
- `00-action-items.md` A6 and `00-project-phases.md`.
- `sources.md` #1050–#1053, and `00-project-index.md`'s source count.

*Now stale, for the next documentation pass:*
- `02-system-flow.md` says "Not yet built: the explanation layer" and lists `POST /runs/{id}/explain` as not built.
- `05-thesis-structure.md`'s row 4.7 reads "pending build".

**11. A correction.** On 19 November Claude told the user that "D42 records the counts". The counts go to D43. *[D43: now D44, because D43 amends the model first.]* D42 fixes the prompt, the model and the checks before them, as D39 item 8 requires. *[D44: they are recorded there.]*

*Status: Claude's build, on the user's instruction of 21 November 2026 to continue after the D41 push. Not independently reviewed. Reference: `src/explain/`, `scripts/explain_counted.py`, `scripts/explain_selftest.py`, `src/api/main.py`, `src/frontend/src/Dashboard.jsx`, `03-evaluation-methodology.md` §6, `02-ai-role.md`, `04-setup-guide.md` §7, D37 item 6, D39 item 8, `00-action-items.md` A6, `sources.md` #1050–#1053.*

**D43 — Before the four counted explanations, the declared model becomes `qwen3:4b-q4_K_M`. The tag `qwen3:4b` that D37 and D39 named is a thinking-only model, so "thinking off" could not hold. A pre-run amendment of D39 item 8, on the user's choice; no explanation had been generated. 24 November 2026.**

**1. What was found.**
- *The readiness check refused.* On 24 November 2026 the user ran `scripts/explain_counted.py check` in the Kali VM, against Ollama 0.40.17 on the Windows host. It reported: "qwen3:4b cannot switch thinking off (its thinking values are [True])". On the laptop, `ollama show qwen3:4b` gave thinking levels `true` only, default `true`, a context length of 262144, quantization Q4_K_M, and a digest beginning `359d7dd4bcda`.
- *The tag.* Ollama's list of qwen3 tags (`sources.md` #1059, read 24 November) gives `qwen3:4b`, `qwen3:4b-thinking` and `qwen3:4b-thinking-2507-q4_K_M` one ID, `359d7dd4bcda`: Qwen3-4B-Thinking-2507, 2.5 GB, 256K context. `qwen3:4b-q4_K_M` has its own ID, `2bfd38a7daaf`: 2.6 GB, 40K context.
- *The warm-up.* Asked for one word with thinking off, the model wrote its reasoning into the reply text, ending in `</think>` with no opening tag, then "OK". That one-word request is the only generation so far. No explanation exists.

**2. How the error arose.** D37 item 6 chose `qwen3:4b` from its registry page (#989): parameters, quantization and download size. It assumed the tag could switch thinking off, as D26's Qwen3-14B could. The page's "thinking and non-thinking modes" describes the qwen3 family, not this tag, and the 2.5 GB that D37 recorded is the thinking-only model's size. Claude re-read the page on 21 November and did not catch it either. D42's readiness check, built to refuse such a model, caught it before any counted generation.

**3. The amendment.** The user chose on 24 November 2026, from four options Claude set out.
- *Chosen:* `qwen3:4b-q4_K_M`.
  - It has thinking and non-thinking modes, so `think: false` holds.
  - It is the model D37 described: the same generation, and the same non-thinking greedy decoding, as D26's Qwen3-14B.
  - That it is the original Qwen3-4B of April 2025 is inferred from its 40K context and its own ID; the tag list does not say so.
  - On the user's laptop on 25 November, `ollama show qwen3:4b-q4_K_M` reported thinking levels `false, true` (default `true`), a context length of 40960, 4.0B parameters and quantization Q4_K_M; it pulled as 2.6 GB. So `think: false` is available. Whether it holds in a reply is what `check`'s warm-up tests.
- *Not chosen:*
  - `qwen3:4b-instruct-2507-q4_K_M`, which never thinks but is a newer generation than D37 and D26 used;
  - keeping `qwen3:4b` with thinking on, which changes the declared setting and needs a larger output limit and code to separate the reasoning from the answer;
  - postponing the counted run until after TA-2.
- *Unchanged:* everything else that D39 item 8 and D42 fixed: Q4_K_M, `think: false`, temperature 0, seed 0, a 4,096-token context, at most 512 tokens out, one try, the prompt and the two checks.
- *"First try"* now means the first generation for each placement after the commit of this batch.

**4. Effect.** No explanation had been generated, so no result changes, and none was seen before the choice. What changes is the model that the secondary question tests. The primary result (D41) and every frozen file are untouched, and the freeze check passes.

**5. A fix to D42's code (Claude's error).** A thinking trace was looked for only in Ollama's separate thinking field and as an opening `<think>` in the text. The leak in item 1 had neither, so in an explanation it would not have been recorded as a deviation. Now `thinking_trace` (`src/explain/__init__.py`) also counts `</think>`, both in `check`'s warm-up and in each explanation. As before, a trace is recorded as a deviation, and the text is still judged by the two checks alone (D42 item 4). The self-test has 40 checks, up from 37: the leak in an explanation, the leak in the warm-up, and the trace test itself.

**6. The Windows set-up as done** (D42 item 7; `04-setup-guide.md` §7).
- *The laptop:* Windows 11, version 26H2; NVIDIA driver 566.07, where Ollama asks for 551.61 or newer (#1057).
- *Ollama:* version 0.40.17, installed in `D:\Ollama`, with its models in `D:\ollama-models` (`OLLAMA_MODELS`).
- *The address:* `OLLAMA_HOST=192.168.115.1:11434`, the VMnet8 address. Ollama then listened on that address alone. Its FAQ shows only `0.0.0.0` (#1054); this was observed on the laptop on 24 November.
- *The firewall:* the rule of §7.4. No firewall rule names an Ollama program, so no firewall prompt was answered either way.
- *The VM:* the Kali VM, at 192.168.115.128, reaches Ollama, and its self-test passed.
- *The download:* the first pull stopped at 29% ("unexpected EOF"); a second pull completed.
- *How:* with two helper scripts Claude gave in the chat, a Windows check-and-apply script and a Kali check. They are not in the repository.

**7. Corrections.**
- *D37 item 6* said the model "fits the graphics memory of the user's laptop".
  - That is true of the file. But the laptop's Ryzen 7 7435HS has no integrated graphics (#1055), so the RTX 2050 also draws the screen: 1.26 GB of its 4 GB were in use at idle on 24 November.
  - With a 4,096-token context, the model may not fit entirely, and Ollama then runs part of it on the processor.
  - That changes no declared setting. The counted run records the time as it is, and D44 records the split that `ollama ps` shows. *[D44 item 6: on a reload after the run, 36% of the model was on the processor and 64% on the graphics card. The run itself was not observed.]*
- *Chat advice, 21–22 November.* Claude told the user to click Cancel if Windows asked whether to allow Ollama. That was wrong: cancelling the prompt creates block rules, and block rules override allow rules (#1058). The user had not been asked. §7 now says Allow access.

**8. Made with this entry.**
- The model tag and the trace fix: `src/explain/__init__.py`, `src/explain/ollama.py`, `scripts/explain_counted.py` and `scripts/explain_selftest.py`.
- Inline notes in D37 item 6, D39 item 8 and D42 items 4, 5, 7 and 11, and in `03-evaluation-methodology.md` §6, `02-ai-role.md`, `02-prototype-architecture.md` and `00-glossary.md`.
- `04-setup-guide.md` §7: the tag, Ollama's minimum versions, the model folder, the listening address, the firewall prompt, `ollama ps` after the run, and two new troubleshooting rows.
- `README.md`, `00-action-items.md` A6 and `00-project-phases.md`.
- `sources.md` #1054–#1059, and notes on #989 and #1052; `00-project-index.md`'s source count.

*Still stale, as D42 item 10 named them:* `02-system-flow.md` and `05-thesis-structure.md` row 4.7.

**9. Next.**
1. The user applies and pushes this batch.
2. Then `check` until READY, `run` once, `ollama ps` on Windows, and `rate`.
3. Then the user pushes `data/results/explanations.json`.
4. D44 records the four counts, the ratings and the split between graphics card and processor. *[D44: done.]*

The counts were to go to D43 (D42 items 7 and 11); this amendment takes D43.

*Status: the user's decision of 24 November 2026 (item 3), drafted by Claude; the code fix and the record-keeping are Claude's. Not independently reviewed. Reference: D37 item 6, D39 item 8, D42, `src/explain/`, `04-setup-guide.md` §7, `sources.md` #989, #1052, #1054–#1059.*

**D44 — The four counted explanations of D39 item 8, made once on 25 November 2026. All four passed both checks on the first try, with no failures and no thinking trace, in 8.8 to 10.5 seconds each. The user rated three clear and one partly clear, with Claude's review of each text in front of him. One text makes a wrong comparison that the checks cannot catch. No input, rule, frozen file or primary result changes. 26 November 2026.**

**1. The run.**
- *When:* on 25 November 2026, from 19:11:44 to 19:12:23 UTC, the user ran `scripts/explain_counted.py run` once in the Kali VM, against Ollama on the Windows host. The record, `data/results/explanations.json`, names the commit it ran at: `dd84c7c` (D43), committed 75 seconds earlier. So these are the first generations after that commit, as D39 item 8 and D43 item 3 require.
- *The model, as the record has it:* `qwen3:4b-q4_K_M`, quantization Q4_K_M, 4.0B parameters, thinking values `false, true`. Its digest begins `2bfd38a7daaf`, the ID that Ollama's tag list gives this tag (`sources.md` #1059). The warm-up reply was "OK".
- *Ollama was 0.40.18.* D43 item 6 records 0.40.17 on 24 November, so it was updated in between; how was not observed. No declared setting names an Ollama version.
- *Then:* `rate` at 19:30 UTC, and the user committed the record as `12edc80`.

**2. The four counts (D39 item 8).**
- *Passed both checks on the first try:* 4 of 4.
- *Failures, by kind:* none. No reply was empty, late or in error, and none failed either check.
- *Seconds each, on the user's laptop:* 10.487 (B = 1), 8.815 (B = 2), 9.284 (B = 3) and 9.951 (B = 4).
- *Deviations:* none. No reply carried a thinking trace, in Ollama's thinking field or in its text (D42 item 4, D43 item 5).
- *Also in the record:*
  - every reply ended on its own (`done_reason: stop`), after 140 to 172 tokens, well under the 512-token limit;
  - the prompts were 671 to 798 tokens, inside the 4,096-token context;
  - generation ran at 17.1 to 17.9 tokens a second (Claude's arithmetic from the record's token counts and durations).

**3. Verified by Claude, on a fresh clone of `12edc80`.**
- The commit adds the record and nothing else.
- For each budget, the placement, the facts and both prompts in the record equal what the committed code builds. Re-run, both checks pass all four texts again.
- The four texts in the record are, character for character, the ones `rate` showed the user (from the terminal output he pasted).
- The 19 frozen files match the freeze manifest (`bc93d85`).

**4. The ratings (D39 item 8), and how they were made.**
- *Counts:* 3 clear (B = 2, 3 and 4), 1 partly clear (B = 1), 0 unclear.
- *A departure, stated openly.* D39 item 8 has the user rate each text as a reader new to the project would read it. Short of time before TA-2, he asked Claude to assist. Before each rating, Claude checked every statement of the text against its facts and gave its view:
  - for B = 1, the wrong comparison of item 5 and the unexplained terms;
  - for B = 2, 3 and 4, every statement correct, and the opinion "clear". For B = 4 Claude called it a closer call, because the text does not say why only three decoys were placed.
- *Whose they are:* he entered each rating himself, and they are recorded once. They are his, but not independent of Claude's reading: on B = 2, 3 and 4 they match the opinion Claude gave.

**5. Claude's accuracy review: reported, not counted.** No pre-registered measure covers it.
- *Every number and every machine* in the four texts is in the facts, which is why both checks pass them.
- *One statement is wrong.* The text for B = 1 says the placement "scores higher in F (1.05) compared to the centrality baseline (also 1.05)". At B = 1 both methods place the DMZ Jump Host, so their F is equal. The number check passes it because both numbers are in the facts. The checks catch invented numbers and machines, not a wrong comparison between correct numbers. That is a limit of the secondary question's measure, and it goes with its answer (item 7).
- *Loose, not wrong:* B = 3's "significantly higher", with no statistical test behind it; B = 1's "are all 0.40, 0.40, and 0.45 respectively".
- *Left out:* no text explains P1–P5, or F beyond "the optimiser's objective". B = 4 does not say why only three of the four allowed decoys were placed, though its facts say so.
- *The guardrail held:* no text suggests another placement or an extra decoy (`02-ai-role.md` §4).
- *How:* once, by Claude, against the facts rebuilt from the committed code. Not independently reviewed.

**6. The split between graphics card and processor (D43 item 7).**
- *Not observed during the run.* Each request asks Ollama to keep the model loaded for 10 minutes (`keep_alive`, `src/explain/ollama.py`), and `ollama ps` was not run within that time.
- *Observed on a reload:* on 26 November 2026 the user ran `check` again. It reported Ollama 0.40.18 and the run's digest, and its one-word warm-up loaded the model with the run's settings (a 4,096-token context, thinking off). About two minutes later, `ollama ps` on Windows showed:
  `qwen3:4b-q4_K_M    2bfd38a7daaf    3.7 GB    36%/64% CPU/GPU    4096    llamacpp    8 minutes from now`
- *What it shows:* with that context the model does not fit on the graphics card. Of its 3.7 GB in memory, 36% was on the processor and 64% on the graphics card, as D43 item 7 expected. The run itself was not observed, so its split is likely the same, not verified: how much graphics memory the screen and other programs used at the time could change it.
- `04-setup-guide.md` §7.6 now says to run `ollama ps` within 10 minutes of `run`.

**7. What this answers.** The secondary question (`formal-problem-definition.md` §8) asks whether a local model, given the placement, its scores and the comparison with the baselines, can explain why each position was chosen, without altering the placement.
- *Without altering it:* by construction. The placement exists before the model is asked, and the layer only reads the frozen packages (D42 item 1). None of the four texts suggests a change (item 5).
- *Whether it can explain:* for these four placements, the declared model wrote texts that passed both checks on the first try, in 8.8 to 10.5 seconds each, and three of the four were rated clear. One makes a wrong comparison that the checks cannot catch.
- *Limits:* four texts, one network and one rater, who had Claude's review in front of him. It is a small check, not a user study (D39 item 8).
- *The thesis may report* the counts, the ratings with how they were made, and the wrong comparison. *It may not claim* that the layer's explanations are accurate in general, or that passing the checks makes a text correct.

**8. Effect.** No input, rule, frozen file or primary result (D41) changes, and the freeze check passes. With the record in place, the API calls the model when the Dashboard's *Explain this placement* is clicked (D42 item 6). That has not yet been tried with the real model (`04-setup-guide.md` §7.7).

**9. Made with this entry** (record-keeping; no code changes).
- Inline notes in D39 item 8, D42 items 7, 8 and 11, and D43 items 7 and 9.
- `03-evaluation-methodology.md` §6: the result.
- `00-action-items.md` A6, and `00-project-phases.md`, with a D44 update.
- `README.md`:
  - the result, under Phase D's results, and the record in the layout table;
  - `src/explain/` and its route under *Current state*. Its *Not built yet* line still listed the explanation layer, which D42 built; D42's update of the README missed it.
- `00-repository-structure.md`: the record's place in `/data/results`.
- `04-setup-guide.md` §7.6: `ollama ps` within 10 minutes of `run`.
- `02-ai-role.md`: a note in its section on evaluating the explanation.
- *Stale since D42 (D42 item 10), corrected:* `02-system-flow.md` and `05-thesis-structure.md` row 4.7. Both also said the plausibility notebook had not been run; it ran once, on 24 October 2026 (D31).
- *Two of the three lines D40 item 7 named stale, corrected:* `02-system-flow.md`'s line on A12 and `05-thesis-structure.md`'s priority item 3.
- No new sources.
- *Outside the repository:* the TA-2 deck's explanation slide shows the counts, the ratings and the wrong comparison.

*Still stale, as D40 item 7 named it:* `03-honest-review.md`, an archived review, says a re-run of the OT keywords is recommended before the freeze; D38 made it.

**10. Next.**
1. The user applies and pushes this batch.
2. TA-2, on 27 November 2026. *[D45: it did not take place, and the guide says there is no TA-2 for now.]*
3. After it: the Explain button with the real model (§7.7), then the open action items.

*Status: the run, the ratings and the commit are the user's (25 November 2026). The verification, the accuracy review and the record-keeping are Claude's, and Claude's review was in front of the user as he rated. Not independently reviewed. Reference: D39 item 8, D42, D43, `data/results/explanations.json`, `03-evaluation-methodology.md` §6, `formal-problem-definition.md` §8, `04-setup-guide.md` §7.*

**D45 — Phase D is complete: its primary question was answered in D41 and its secondary question in D44, each as pre-registered. TA-2 will not take place as scheduled: the guide says there is no TA-2 for now, and there is no new date. The timeline is rebuilt as the remaining work in weekend-units, without dates. No input, rule, code or result changes. 26 November 2026.**

**1. TA-2 is off, for now.**
- On 26 November 2026 the user reported that his guide had told him there is no TA-2 for now. No new date was given.
- D37 item 1 recorded TA-2 for 27 November 2026, from the user on 16 November. On 26 November the user gave the date as 26 November. Either way, it has not taken place.
- *What changes:* nothing that TA-2 gated. The project was to be ready for it (D37 item 1), and the explanation layer was built and counted before it (D37 item 6, D42–D44). The TA-2 deck, outside the repository, stays as it is for whenever a review is held.
- All of A14's dates are unknown again: TA-1, TA-2, TA-3, the final submission, the viva and the template.

**2. Phase D is complete.**
- *Its two questions are answered,* each run once as the user's pre-registration fixed it (D39):
  - the primary question, H1–H3, all mixed (D41, `03-phase-d-results.md`);
  - the secondary question, the four counted explanations (D44).
- `00-project-phases.md`'s exit criterion for Phase D is met: the results speak to the primary research question, honestly.
- *What stays:*
  - D41 and D44 are the pre-registered results, and no later work changes them.
  - The freeze manifest (`data/freeze/manifest.json`, D40) stays as the record of the inputs they used.
  - The defect rule stands (`03-evaluation-methodology.md` §8, D39 item 1). A defect found later in the frozen code gets its own entry stating its effect, is fixed and frozen again, and both runs are reported.
- *What it opens:* as D37 item 7 set out, a change that alters an input, such as the tuning the user plans, is now a separately reported study.
  - How each study is fixed before it runs is decided when it is designed.
  - `scripts/evaluate.py` still refuses to run while a frozen file differs from the manifest. So a study that changes one needs its own freeze, or a change to that check, decided with the study.

**3. The remaining work, in weekend-units** (`00-project-timeline.md` §2, rebuilt with this entry).
- *Before testing and tuning, about 2 WU:*
  - the Explain button with the real model (`04-setup-guide.md` §7.7);
  - Screen 2 with `GET /runs/compare`;
  - a decision on `PUT /assets/{id}/damage-score`, which the API's spec lists and which was never built;
  - small documentation items: A18, A19, A24, A28 and A33. *[D46: A18 and A33 are closed, Screen 2 is built and the damage-score route is dropped.]*

  The analysis chat of item 4 comes on top, not estimated.
- *Testing and tuning, about 2.5 to 6.5 WU:*
  - the tuning study, defined and run (1–2);
  - optionally, a third explanation check for wrong comparisons (0.5, D44 item 5);
  - the physical testbed (A21): 3–4 WU for seven VMs, or 1.5–2 for one zone boundary.
- *After that, up to 15.5 WU:*
  - the thesis (the September plan's 11.5 WU, less what the thesis chat has drafted);
  - review and submission (3.5);
  - A17's update re-run within a month of submission (0.5).
- *In total,* 24–29 WU with the September plan's 20% contingency. At its realistic three weekend-units a month, that is eight to ten months if the thesis is still mostly unwritten, and less by whatever is drafted.
- *Confidence:* the September plan's estimates are kept where it had one; the rest are Claude's. Likely, not verified.

**4. The next sessions** (the user's plan, 26 November 2026).
- A new chat for a thorough analysis of the project, then one for testing and tuning.
- Claude recommended opening both inside this claude.ai Project, so that each starts from its instructions, its Project Knowledge and this repository. Those trust the repository over any chat, which is why this entry records items 1 and 2 first.
- Claude gives a starter message for each when asked: the session's scope and limits, the latest commit and entry, and what to read first.

**5. Made with this entry** (record-keeping; no code changes).
- `00-project-timeline.md`, rebuilt: the current breakdown first, without dates; the September plan kept below it as history, marked superseded. `00-project-index.md`: its row.
- `00-action-items.md` A14.
- `00-project-phases.md`: a D45 update, and notes on the overview, Phase D and the D37–D38 update.
- Inline notes in D37 item 1 and D44 item 10.
- `03-evaluation-methodology.md` §9: "after TA-2" now reads "after Phase D".
- No new sources.

**6. Next.**
1. The user applies and pushes this batch.
2. The analysis chat, with Claude's starter message.
3. Then the testing-and-tuning chat. The first group of item 3 can go before or after the analysis, but Screen 2 comes before the tuning study runs.

*Status: the facts of item 1 are the user's (26 November 2026). Recording Phase D as complete and rebuilding the timeline were Claude's proposals, which the user accepted ("do it"). Not independently reviewed. Reference: D37, D39, D40, D41, D44, `00-project-timeline.md`, `00-project-phases.md`, `00-action-items.md` A14, `03-evaluation-methodology.md` §8.*

**D46 — Screen 2, the sensitivity sweep, is built, with `GET /runs/compare`. The never-built `PUT /assets/{id}/damage-score` is dropped, and A18 and A33 are closed. A6 is closed: the Explain button's route works with the real model. The user's choices of 26 November 2026. No input, rule, frozen file or result changes. 26 November 2026.**

**1. Screen 2** (`02-prototype-architecture.md` §3).
- *What it shows:* for one budget (B = 1–4) and the five declared weightings of `scripts/sweep.py`, six charts: F, coverage, early detection, critical-asset protection, detectability risk and cost. Each draws the proposed method (greedy), centrality and random side by side. A table below gives every value of all five methods, with their placements.
- *Where the numbers come from:*
  - for greedy, distorted greedy, the MILP and centrality, the latest stored run per weighting, read by the new `GET /runs/compare`. A button makes the 20 runs through `POST /optimize`, as the Dashboard does, so what is shown for those methods comes from a stored row (`02-prototype-architecture.md` §2);
  - for random, the mean of 30 placements (seed 42), computed on request. A stored random run is the best of its 30 trials, illustrative only (D17), and Phase D compared the same mean.
  - The grid is read from `scripts/sweep.py` through `scripts/evaluate.py`'s `declared_grid()`, so Screen 2 and Phase D cannot disagree about it.
- *Two departures from §3's sketch:*
  - grouped columns, not line charts. The weightings are five separate settings, not points on a scale, and a line between two of them would suggest values in between;
  - the charts draw three methods, not five. The MILP placed the same decoys as greedy in every cell and fold of Phase D, and distorted greedy differed once (D41 item 5), so their columns would hide one another; the table carries all five.
- *Its look:* light only, like the rest of the interface. The three colours are a categorical set that passed the colour-vision checks of Claude's charting guidance as a set. Every value is also in a tooltip and in the table, and keyboard focus shows what hovering shows.
- *Effect:* none on any input. It reads the frozen methods and the stored runs, and it is not an evaluation input.

**2. Verified, on 26 November 2026, in Claude's environment** (a database built from the frozen seed with the committed review restored).
- `scripts/screen2_selftest.py`, new, 41 checks. Among them:
  - every stored row equals the frozen method called directly, for every weighting and method at B = 3;
  - random equals the mean of its 30 trials, and a stored random run is never read;
  - the published numbers at B = 3 come back: greedy 2.4175, centrality 1.2060 and random 1.3229 (D33, D40);
  - the MILP's F equals greedy's in all 20 cells of the grid.
- `explain_selftest.py` (40 checks) and `evaluation_selftest.py` still pass, and the 19 frozen files match the freeze manifest.
- The frontend builds, and its linter reports nothing.
- Screen 2 was drawn in Chromium against the backend: before and after the sweep at B = 2, with its tooltip on hover and on keyboard focus, and at 420 pixels wide without sideways scrolling. At B = 2 it shows the counted explanation's facts (D44): greedy F 2.0606, centrality 1.4110, random 1.0278.
- *Not verified:* on the user's machine.

**3. `PUT /assets/{id}/damage-score` is dropped** (the user's choice). `02-prototype-architecture.md` §2 and `02-data-model.md` listed it, and it was never built. Damage has been a declared design input since D33, read from the database. Editing it from the interface would change an input, which belongs inside a separately reported study (D37 item 7, D45 item 2). A study that needs it adds it.

**4. A18 is closed** (the user's choice). The publisher PDF stays in the history of the first commit. Its licence, CC BY-NC-ND 4.0 (`sources.md` #357, #367), permits that, and rewriting the history would change every commit hash and break existing clones. The rule stands: no publisher PDF of a paper that is not open access is committed.

**5. A33 is closed** (the user's choice). CATCH (#373) is known at title level only and was not assessed, and the thesis says so. Four searches found no free copy (#390, #403), and the user uses free papers only.

**6. A6 is closed.** On 26 November 2026 the user ran a check Claude gave in the chat (`idecop-explain-api-check.sh`, outside the repository). It started the backend, made one greedy run at B = 3 and asked for its explanation through `POST /runs/{id}/explain`, the route the Dashboard's button calls.
- *Run twice:* both times the model's own text was shown, it passed both checks, and there was no failure and no thinking trace. The model took 14.6 seconds the first time, which likely included loading it, and 9.4 seconds the second.
- *The same text each time:* both texts equal, character for character, the counted run's text for B = 3 (D44). Three generations from the same facts, at temperature 0 and seed 0, gave one text. That was observed, not guaranteed: another Ollama version or machine could differ.
- *What it closes:* the last part of A6 (`04-setup-guide.md` §7.7). The check used the button's route without the browser; the panel that shows the text was checked against the stand-in model in D42 item 8.

**7. Made with this entry.**
- *Code:* `src/api/main.py` (`GET /runs/compare`, declared before `/runs/{run_id}`); `src/frontend/src/SensitivitySweep.jsx` and `SensitivitySweep.css`, new; `App.jsx`, with the third screen in its menu; `scripts/screen2_selftest.py`, new.
- *Documents:*
  - `02-prototype-architecture.md`: the route table, *Built so far* and Screen 2;
  - `02-data-model.md`: the API table;
  - `02-system-flow.md`: what is built, the build order and the evaluation flow. *Claude's miss in D44:* D44 corrected two lines of this file and left its build order, where items 7 and 8 still called the explanation layer and the notebook unbuilt; they are corrected here;
  - `04-setup-guide.md` §8, new: how to use Screen 2, and its self-test;
  - `README.md`: the layout, *Current state* and *Running it*;
  - `00-action-items.md` A18, A33, A6;
  - `00-project-phases.md`, with a D46 update; `00-project-timeline.md` §2.1; `05-thesis-structure.md` row 4.6;
  - an inline note in D45 item 3.
- No new sources.

**8. Next.**
1. The user applies and pushes this batch, then opens Screen 2 and runs the sweep at one budget.
2. The analysis chat, with Claude's starter message.
3. Still open before testing and tuning: A19, A24 and A28 (`00-project-timeline.md` §2.1). *[D47: A19 and A24 are closed; A28's wording is adopted, open until the update search.]*

*Status: the four choices are the user's (26 November 2026); the build, the checks and the record-keeping are Claude's. Not independently reviewed. Reference: `02-prototype-architecture.md` §2–3, D17, D33, D37 item 7, D45, `src/api/main.py`, `src/frontend/src/SensitivitySweep.jsx`, `scripts/screen2_selftest.py`, `00-action-items.md` A6, A18, A33.*

**D47 — A19 and A24 are closed, and A28's wording is adopted as the working novelty claim, final after A17's update re-run. A24's assumption enters the threat model; its derived Sweep-and-Seek principle is dropped, and two citation errors are corrected. The user's choices of 29 November 2026. No input, rule, code or result changes. 29 November 2026.**

**1. How it was decided.** On 26 November 2026 Claude reviewed the three items against the repository and the primary texts, with a verdict for each. On 29 November it reviewed them again, re-reading #352 §4.9, and the user accepted all three ("accept all").

**2. A19 is closed.**
- *The evidence:* 41 commits by 26 November 2026. From D20 (18 September) on, each batch is one commit named after its decision, checked on a fresh clone before the next.
- *Its limit:* everything up to D19, among it the graph model, the optimiser, the API and Screens 1 and 3, arrived in one 58-file first commit on 10 September (`66d4f14`). So the history shows incremental work only from D20 on, and for D1–D19 the thesis cites the decisions log, not the history.

**3. A24: the assumption enters the threat model, and the derived principle is dropped.**
- *The citation was wrong.* A24 cited "#20 §6.3". In `sources.md`, #20 is OMICRON StationGuard: the number was the citation shortlist's, where ICSLure is now entry 21. The paper is ICSLure, `sources.md` #3.
- *The result is second-hand.* ICSLure §6.3, read on 26 November 2026, reports identification results from HoneyJudge (its reference [45], `sources.md` #334), not tests of its own:
  - Nmap and PLCScan identify Conpot;
  - TIA Portal, Siemens' engineering software, identifies Conpot, HoneyPLC, ICSpot and ICSpot+LSTM;
  - an idling real PLC passes as real.

  No free copy of HoneyJudge was found on 26 November, so it is cited as reported in ICSLure, under the user's rule of free papers only (D35 item 3).
- *The review's summary, re-read.* #352 §4.9, read again on 29 November: "Low-interaction deployments (e.g., ICS/OT) are primarily identified through surface-level artifacts … static banners (A1) and default configurations (A7) … using basic active probing (P1)." It says nothing of high-interaction or real-hardware decoys, so the assumption covers emulated ones only.
- *Added:* `threat-attack-model.md` gains a section, *Assumptions*, worded as the user accepted it:
  - an adversary who examines an emulated ICS decoy can recognise it;
  - so the project does not assume that a decoy goes unrecognised, and it treats an attacker's interaction with a decoy as the detection event, even when the attacker then recognises it;
  - this is consistent with the objective, which rewards early interception and penalises detectability through Risk rather than excluding detectable positions (D22a).
- *Dropped: "Sweep candidates are more robust to detectability than Seek candidates"* (`iteration-12-findings.md` §2, point 4).
  - Claude stated it as a synthesis that neither source makes.
  - Its premise, that decoys survive broad, low-scrutiny movement, is contradicted by #352 §4.9 and by Nmap identifying Conpot. D22a took sweep and seek out of the Risk factor for the same reason.
  - Sweep and Seek remain Filter 1's terms for the Interaction criterion (#40), which this does not touch.
- *A second error, Claude's:* ICSLure's first author is Pironti, not Furfaro (arXiv:2509.04080, v1 of 4 September 2025). `sources.md` #3 and the shortlist's entry 21 are corrected.

**4. A28: the working claim.**
- *The wording the user accepted:* *[D49: the user qualified one phrase. "along ATT&CK-grounded attack paths" now reads "along attack paths built from ATT&CK tactics and techniques".]*

  > To the best of a documented search of open scholarly indexes, granted patents and published patent applications, no published work selects deception positions across a multi-zone OT/ICS architecture by maximising a stated composite objective under a decoy budget, with IEC 62443 zones and conduits and asset criticality as numeric inputs and the interception stage along ATT&CK-grounded attack paths as a scored term, evaluated against random and centrality baselines.
- *How it was assembled:*
  - the opening is the one D34 scheduled for after the searches and D37 worded (`01-search-protocol.md` §13);
  - the body is A28's draft as D37 and D41 left it;
  - "published" is restored before "work", the user's one new choice, so that the claim stays about published work.
- *Every clause holds against the build.* IEC 62443 zones and conduits enter the objective numerically through Crit(v), as the zone's SL and ConduitSL (D20, D33), which weights CritProt, and structurally through the paths. The interception stage is Early(x) along P1–P5. "Evaluated against" claims no win (D41). The nearest works found so far each lack some of these clauses (D35, D36, D38).
- *Still open:* A28 closes after A17's update re-run, within a month of submission, which could narrow the claim.
- *For the thesis:* the four commercial distinctions (`iteration-13-findings.md`) belong in §2.4 and §2.10, and the thesis should say how zones and conduits enter the objective.

**5. Citing what was not read in full** (the user's question of 29 November). The rule is already recorded, and nothing changes.
- The rule of free papers only decides what is read and relied on, not what is mentioned.
- Works that bear on the claim are cited from their abstracts and named in the limitation (D35 item 3, D36, D38).
- CATCH is named as known at title level only (D46), and HoneyJudge is cited as reported in ICSLure.
- Nothing is said of a work's content beyond what was read.

**6. Effect.** None on any input, rule, frozen file or result. The threat model's new section states an assumption the objective already carried.

**7. Made with this entry.**
- `threat-attack-model.md`: *Assumptions*, new, and a note on a bullet that still counted three paths. *[D48: that note was redundant, since D26's note already marked the bullet overtaken. D48 removes it.]*
- `00-action-items.md`: A19 and A24 closed; A28's working wording.
- `research-synthesis-implementation.md`: a note pointing to A28's working wording.
- `01-search-protocol.md` §13: a note that the opening is applied.
- `iteration-12-findings.md`: point 4 marked superseded, and a note on §2's attribution.
- `sources.md`: notes on #3 (the first author; what §6.3 reports), #334 (its full record; the search for a free copy) and #352 (§4.9 re-read). `01-thesis-citation-shortlist.md` entry 21: the first author.
- `00-project-phases.md`, with a D47 update; `00-project-timeline.md` §2.1 and §2.3; `05-thesis-structure.md` rows 2.4, 2.6 and 2.10.
- Inline notes in D7 and D46 item 8.
- No new sources.

**8. Next.**
1. The user applies and pushes this batch.
2. The analysis chat, with Claude's starter message. Before testing and tuning, nothing else remains (`00-project-timeline.md` §2.1).

*Status: the three choices are the user's (29 November 2026); the reviews, the corrections and the record-keeping are Claude's. Not independently reviewed. Reference: A19, A24, A28, D7, D20, D22a, D33–D38, D41, D46, `threat-attack-model.md`, `01-search-protocol.md` §13, `sources.md` #3, #334, #352.*

**D48 — An independent analysis of the whole project, before testing and tuning. No defect in the frozen code, and Phase D reproduces byte for byte on a fresh clone. The verdicts survive every variation tried, but three of the pre-registered design choices move individual comparisons, and the candidate set is the input the results depend on most. One misreading in the results is corrected and stale text is marked. No input, rule, frozen file or result changes. 29 November 2026.**

**1. What was done.** The user asked for an adversarial review of the code, data, documents and claims, assuming no earlier session was right (D45 item 4). It ran on 29 November 2026 on a fresh clone of `fb40849` (D47). It covered:
- the code against `formal-problem-definition.md` §5, `03-evaluation-methodology.md` §2–§5 and D39;
- the claims against the evidence, every number included;
- the threats to validity the user listed;
- internal consistency;
- reproducibility.

The full report is `03-independent-analysis.md`, new: category Evaluation, 💾 Offline.

**2. No defect (D39 item 1).** The frozen code does what the specification and the pre-registration say. *Verified.* Two departures have no effect on any result:
- a label that `evaluate.py` never emits, "supported (ties only)": no hypothesis was supported;
- `solve_milp`'s status label: the MILP is exact everywhere here.

**3. Reproduced** *(verified, on a fresh clone)*.
- `setup.py`, the review's restore and a byte-identical export.
- The freeze check, and all three self-tests.
- `evaluate.py` to a temporary path. Its JSON equals the committed `data/results/phase-d.json`, with the same SHA-256 (`3081026ed338…`). The committed file was not touched.
- `run_comparison.py`, `sweep.py --sens` and `structure_check.py` reproduce D40.

**4. What the analysis found, in brief** (in full, with evidence, confidence and effort, in `03-independent-analysis.md` §2).
- *Overclaims:*
  - the front-matter pack's abstract and contributions (O1);
  - "ATT&CK-grounded": 4 of the 18 seeded steps carry no technique, both of P3's among them (O2);
  - an old prior-art sentence in `formal-problem-definition.md` §1 (O3);
  - what the explanation layer shows (O4).
- *Inconsistencies:*
  - a misreading in the results (item 5);
  - stale figures in the README and the specification;
  - wall-clock time promised and never measured;
  - the Results chapter's plan;
  - stale comments in five frozen files;
  - one paper logged under two source numbers.
- *Threats to validity, measured after the run, labelled post hoc:*
  - The random comparator's mean of 30 draws is compared at 10⁻⁹. Three of its twelve default-weight comparisons would go the other way under many other seeds (T1).
  - Leave-one-path-out keeps L fixed, so comparators can place decoys that only the hidden path justifies. With each fold's L limited to assets on a training path, H1 holds at B = 2–4 (T2).
  - The B = 1 zero and the B = 4 stop follow from the path set's structure (T3).
  - Removing one candidate from L moves the verdicts most, and most of L came from a review with the AI's answers in view (T4).
  - Filter 2, the criticality weights and Damage leave every verdict class unchanged (T5).
  - Centrality runs on the directed graph with the Attacker node, and the simulation on the undirected graph without it (T6). No decision governs either; the log was searched. *[D49: this understated the effect. On the undirected graph centrality beats greedy on both simulation measures at B = 2–4, so H2's success at B = 2 depends on this definition. See D49 item 1.]*
  - Greedy's first decoy is rated Mostly No on malice fidelity, yet a touch counts as a detection (T7).
  - The explanation layer's asset check allowed all nine candidates at B = 2–4 (T8).
- *Effect on the results:* none. All three hypotheses stay mixed under every variation tried. D41 and D44 stay the pre-registered results. Whether the thesis reports the post-hoc numbers is the user's decision (item 7).

**5. A correction: centrality's fifth hidden path at B = 4.** D41 item 3 and `03-phase-d-results.md` §4 credited it to Engineering WS-2 catching P3. In `phase-d.json`, centrality has caught P3 since B = 2, with the OT Firewall. Its fourth decoy at B = 4 is Engineering WS, which catches P1 and P4. No number or verdict changes. Inline notes in both places.

**6. Made with this entry** (record-keeping; no input, rule, code or result changes).
- `03-independent-analysis.md`, new, with its row in `00-project-index.md` and the file count there (45).
- `03-phase-d-results.md`: §4's correction, and a note after §11 naming the post-hoc limitations.
- `threat-attack-model.md`:
  - D47's redundant note on the three-paths bullet is removed, the known nit the user named (D47 item 7, with an inline note);
  - a note under the opening says which steps carry no technique (O2).
- `README.md`: a note under the Phase D results, and one on the guarantee subsection's legacy figures.
- `formal-problem-definition.md`: notes on §1's prior-art sentence, §5's and §7's violation counts, §7's wall-clock metric and §8's D25 figure.
- `03-evaluation-methodology.md` §5: a note on the "supported (ties only)" label.
- `00-glossary.md`: a note on wall-clock time.
- `05-front-matter-pack.md` and `05-thesis-structure.md` (Chapter 5; §8 item 3): marked stale for the thesis chat.
- `02-system-flow.md` §9: a note on the steps without a technique.
- `sources.md`: #231 and #330 cross-referenced as one paper, and #330's heading's wrong authors flagged. No new sources.
- `00-project-phases.md`, with a D48 update and a note on its opening, and `00-project-timeline.md` §2.1: N5 done.
- `00-action-items.md`: a note on A28 pointing to O2 and item 7(b).
- *Outside the repository:* `idecop-analysis-check.py`, a read-only script. It recomputes the report's post-hoc numbers, except T5's verdicts under changed criticality. On the user's Kali VM every figure it prints matched (29 November 2026).

*Left as they are:*
- *The stale comments in frozen files* (`sweep.py`, `baselines.py`, `metrics.py`, `milp.py`, `seed.sql`; `03-independent-analysis.md` I7). Editing one would change its hash, which needs its own entry and a new freeze (D45 item 2).
- *`03-honest-review.md`'s stale line,* archival, as D40 item 7 named it.

**7. Decisions for the user** (`03-independent-analysis.md` §6, batch 2). None is made here. *[D49: all five made, as revised after a challenge round.]*
- (a) Whether the thesis reports T1–T6's post-hoc numbers, and where.
- (b) A qualifier for "ATT&CK-grounded" in A28's working claim.
- (c) The frozen files' stale comments: leave them, or correct them at the tuning study's freeze.
- (d) The yardsticks for the tuning study: random's exact expectation, one centrality definition, and the per-fold candidate set as a variant.
- (e) `setup.py`'s closing message, which does not mention restoring the review.

**8. Next.**
1. The user reviews the report, and applies and pushes this batch.
2. The decisions of item 7.
3. The testing-and-tuning session, starting from `03-independent-analysis.md` §5.

*Status: the analysis, the corrections and the record-keeping are Claude's, on the user's instruction of 29 November 2026. The post-hoc numbers were computed in memory on the frozen code, after the results were known. They are exploratory and change no result. Not independently reviewed. Reference: `03-independent-analysis.md`, `data/results/phase-d.json`, `data/results/explanations.json`, `data/review/plausibility_review.csv`, D24, D25, D31, D33, D37, D39–D47.*

**D49 — The five decisions D48 left open, made by the user as recommended after a challenge round. The challenge found T6 understated: on the network the attacks move on, centrality beats greedy on both simulation measures at B = 2–4, so H2's success at B = 2 depends on Phase D's centrality definition. No input, rule, frozen file or result changes. 29 November 2026.**

**1. The challenge round, and what it found.** Before deciding, the user asked Claude to re-analyse and challenge its five recommendations. Two changed, one was narrowed and two stood. Three findings came out of it. All are post hoc, computed in memory on the frozen code, and `03-independent-analysis.md` is corrected in place for each.
- *T6 was understated* (verified). Detection and earliness in the simulation, default weights:

  | B | Greedy | Centrality, Phase D's (directed, with the Attacker node) | Centrality, undirected, no Attacker node |
  |---|---|---|---|
  | 2 | 0.555 / 0.439 | 0.480 / 0.401 | 0.609 / 0.452 |
  | 3 | 0.692 / 0.583 | 0.669 / 0.515 | 0.786 / 0.623 |
  | 4 | 0.692 / 0.583 | 0.779 / 0.674 | 0.909 / 0.727 |

  - The undirected definition matches or beats Phase D's on every measure at every budget. It beats greedy on both simulation measures at B = 2–4.
  - Under it, H2 holds only at B = 1, by ties against centrality. H1 still holds at B = 2–3.
  - It is not a defect: §2 says betweenness "on G", and the code does that.
  - T6 is now the report's most consequential threat.
- *O2 overstated the gap* (verified). Every one of the 18 seeded steps carries an ATT&CK tactic, and four lack only a technique ID. Technique labels enter neither F nor the evaluation.
- *T1 is extended* (verified): greedy's rank among every random placement.
  - On simulated detection, 13 of 36 placements score above greedy's at B = 2, and 36 of 84 at B = 3: it sits in the middle. At B = 4, 124 of 126 score above it.
  - On earliness it is near the top at B = 2–3.

**2. The decisions** (the user's: "accept all" to the revised sheet).
- **(a)** The thesis reports every post-hoc number in `03-independent-analysis.md` in its threats-to-validity section, each labelled post hoc, and none as a corrected result. `03-phase-d-results.md` is unchanged, except that its D48 note now also names T6.
- **(b)** In A28's working claim, "along ATT&CK-grounded attack paths" becomes "along attack paths built from ATT&CK tactics and techniques", which holds for all 18 steps. The thesis states the gap.
  - Claude's first alternative named "ATT&CK for ICS" and is withdrawn, because P1's first two steps carry Enterprise techniques.
  - A28 stays open until A17's update re-run.
- **(c)** The stale comments in frozen files stay (I7). They are corrected only inside a later study's own freeze, if that study changes those files for its own reasons. Any code appendix annotates or omits them.
- **(d)** The tuning study's yardsticks:
  - *Random:* its exact expectation where enumeration is practical, with greedy's rank among all placements. Where it is not practical, a declared large sample with its standard error, and differences inside that error count as ties.
  - *Centrality:* the undirected, no-Attacker definition is primary, with Phase D's reported beside it. It matches how attacks move in P and in the simulation, and it is the strongest of the three definitions tried, so the choice cannot flatter F.
  - *The hidden-path test:* deferred to the study's design. If the study uses it, it reports both forms, the fixed candidate set and the per-fold one, each labelled by what it answers.
  - *Open for the study's design:* whether exact measures need a margin before a difference counts as a loss. If a margin is used at all, it is declared before the study runs.
  - The study's own entry fixes everything else before it runs (D45 item 2).
- **(e)** When no card is confirmed and the committed review exists, `scripts/setup.py` now prints the restore command. Tested on a fresh clone: it is printed on a fresh database, and not after a restore, in both normal and `--check` runs.

**3. What stays.**
- D41 and D44 stay the pre-registered results, and the D40 freeze manifest stays as their record.
- No frozen file changes; `setup.py` is not frozen.
- Phase D's centrality is the definition its results used, and it stays as recorded.

**4. Made with this entry** (the decisions above, Claude's corrections, and record-keeping).
- `03-independent-analysis.md`: its header; §1; the summary rows for O2, T1 and T6; the O2, T1 and T6 sections; §3's claim row and qualifiers; §5 item 1; and §6's batch 2. Each change is marked D49.
- `03-phase-d-results.md`: its D48 note names T6 and records decision (a).
- `00-action-items.md`: A28's new wording.
- `threat-attack-model.md`: its D48 note adds the tactic fact and the claim's new wording.
- `05-thesis-structure.md`: Chapter 5's note (decision (a), T6 first) and notes under the appendix plan (decisions (b) and (c)).
- `05-front-matter-pack.md`: one line on the claim and on B = 2.
- `README.md` (its Phase D note) and `formal-problem-definition.md` §7 (Method 2): notes on T6.
- `scripts/setup.py`, and `04-setup-guide.md` §3 and §6: decision (e).
- `00-project-phases.md`, `00-project-index.md` and `00-project-timeline.md`: status.
- Inline notes in D47 (the claim's wording) and in D48 items 4 and 7.
- No new sources.

**5. Next.**
1. The user applies and pushes this batch, and Claude syncs Project Knowledge from the pushed commit.
2. The testing-and-tuning session, starting from `03-independent-analysis.md` §5.

*Status: the five decisions are the user's (29 November 2026). The challenge round, the corrections and the record-keeping are Claude's. The post-hoc numbers are exploratory and change no result. Not independently reviewed. Reference: `03-independent-analysis.md`, `data/results/phase-d.json`, `data/seed.sql`, `scripts/setup.py`, A28, D37, D39, D41, D45, D47, D48.*

**D50 — Python 3.14 replaces 3.13 as the pinned version (D29, in part). Python 3.13 has been security-only since October 2026 and no longer gets Windows or macOS installers. The frozen `requirements.lock` installs unchanged on 3.14, every checksum verified, and Phase D reproduces byte for byte. No frozen file, input or result changes. 30 November 2026.**

**1. Why.**
- *3.13's status* (verified on python.org, 30 November 2026):
  - 3.13.16 (1 October 2026) was the last regular bugfix release with binary installers, and 3.13.17 (21 October) had installers only exceptionally.
  - 3.13.18 (25 October) is source-only. Security fixes continue, source-only, until October 2029.
  - The release manager advised anyone with critical uses of 3.13 on Windows or macOS to build it themselves, get binaries elsewhere, or upgrade to 3.14 or 3.15.
- *The user's Windows machine:* Smart App Control blocks the Python builds that uv downloads, so a signed python.org installer is needed. For 3.13, the last such installer would miss later security fixes.
- *An oversight, stated plainly.* D29 (14 October) chose 3.13 without weighing its support dates, and the installer window closed a week later. Claude repeated the oversight on 30 November by advising the user to install 3.13 before checking. The user caught it.

**2. Why 3.14 and not 3.15.** The pinned OR-Tools (9.15.6755) has no Windows package for Python 3.15 (checked on PyPI today; D29 found the same, #358). 3.14 has bugfix releases with installers until about October 2027, since 3.13 and later get two years of full support.

**3. What was verified** (30 November 2026, Linux). The run used a fresh clone of `c8a402a`, uv's CPython 3.14.6, and only `.python-version` changed.
- `scripts/setup.py` completes, and `requirements.lock` installs unchanged, with uv checking every checksum.
- All three self-tests pass: the evaluation checks, the 40 explanation checks and the 41 Screen 2 checks.
- `scripts/evaluate.py` runs, since its freeze check is unaffected (`.python-version` is not a frozen file). Its `phase-d.json` is byte-identical to the committed one (SHA-256 `3081026e…`).
- PyPI: every compiled package in the lock has a Windows build for 3.14.
- *Windows, the same day* (verified). The run used the user's laptop, python.org's CPython 3.14.10, and a clone made with `core.autocrlf=false`.
  - `setup.py` built the environment, the database and the frontend packages.
  - The evaluation self-test passed.
  - `evaluate.py` ran, so the freeze check passed. Its `phase-d.json` matches the committed file byte for byte once Windows line endings are set aside (SHA-256 `3081026e…`).
  - Smart App Control blocked OR-Tools' compiled module (`cp_model_helper`) once, at the setup's import check. The self-test and Phase D then ran the MILP, which uses that module, with no block.
  - The setup's last checks stopped at that block and are confirmed by a re-run (`uv run scripts/setup.py --check`).
  - *[Correction, 30 November 2026: the line above came from an earlier draft of this entry and was committed in `c9860c7` by mistake. The re-run did not confirm every check. Corrected here by addition, not rewritten:]*
    - The re-run passed the environment, database, frontend-package and import checks.
    - Smart App Control then blocked the environment's Node.js launcher (`.venv\Scripts\node.exe`), a small program uv writes at install time, so the frontend build check did not run.
    - Node.js serves only the frontend. The tuning study's threads run in the cloud, and its one step on the laptop, the Ollama first pass, does not use Node.js.
    - *Left for a later batch:* running Node through the environment's Python (`python -m nodejs_wheel`), which reaches the real Node.js binary without the launcher, is the likely fix for the setup on Windows. It is to be tested on the user's laptop before it is made. Until then, the setup reports the block on Windows with Smart App Control on, and the frontend runs from the Kali VM.
    - The setup guide's Windows note came from the same earlier draft. The sentence it lacked, on the launcher, is added in the same commit as this correction.

**4. What changes** (on branch `tuning-study`): `.python-version` becomes `3.14`. The current instructions that named 3.13 are updated: `scripts/setup.py`'s description, `README.md`, `docs/04-setup-guide.md` (with a Windows note on line endings and Smart App Control) and `docs/04-deployment-requirements.md`. D29 carries a superseded-in-part note.

**5. What stays.**
- `requirements.lock`, a frozen file, stays. Its header still records that it was resolved with `--python-version 3.13`, which is true.
- Phase D's results and manifest stay.
- The records that Phase D and the analysis ran on Python 3.13.18 (`03-phase-d-results.md`, `03-independent-analysis.md`) stay, because they describe those runs. The thesis states both facts: Phase D ran on 3.13.18 and reproduces on 3.14.

**6. Numbering.** The tuning study's design entry becomes D51. Its drafts, titled D50, are superseded by D51. The build becomes D52, the run D53, and Stage 2 D54.

*Stale until batch B1:* `docs/sources.md` has no entries yet for the python.org pages cited here: the 3.13.18 and 3.13.16 release pages, PEP 719, the developer guide's version status and the release discussion. B1 logs them as verified.
*[B1, 30 November 2026: logged in `sources.md` §FFF (#1100–#1105), read in full. Corrections by addition: the release manager's advice in item 1 is not on any page read and is unconfirmed (#1105); the 3.13.18 page gives security fixes until October 2028, against PEP 719's and the developer guide's October 2029 (#1100, #1103, #1104); the 3.13.16 page is dated 30 September, PEP 719 says 1 October. No decision changes: 3.13 has no more installers either way.]*


*[Addition, 2 December 2026, the user's choice (20:57 UTC), plan §6's WN row: the line-ending item is done. A `.gitattributes` with `* -text` tells Git never to convert line endings in any file, whatever `core.autocrlf` is set to, so every clone keeps the exact committed bytes the freeze checks hash. It changes no committed file's bytes: `git ls-files --eol` shows the same index contents (600 LF, 2 CRLF, 1 mixed, 3 with no line ending), and nothing is renormalised. Verified on Linux by simulating Git for Windows' default: a clone with `core.autocrlf=true` of the commit before had 600 files differing from their committed bytes; a clone of this commit has none and passes `tuning_freeze.py check`. The setup guide's Windows note is updated. The Node launcher item stays open until after 4 January, by the user's choice.]*
*Status: the user's request to recheck, 30 November 2026; checked and verified by Claude the same day; adopted with the handover to the Claude Code project. Reference: D29, `requirements.lock`, `data/freeze/manifest.json`, `data/results/phase-d.json`.*


**D51 — The tuning study's design, written before any study code (plan §2 (i)). It tunes the five weights on 40 generated networks and tests the chosen weights on 40 others. The networks are built from the testbed's machine types, with one new connection rule that lets the firewall pass outside connections straight to an HMI or a PLC (an extension of (a)). Attack paths come from the documented-incident catalogue's 12 routes; P5's route is dropped, by the user's decision. Candidates per network come from the laptop model's plausibility scoring, validated by Claude, with the path-rule set beside them. Items marked "proposed" are decided by the user at stop S1. No measure has been computed on any study network. 30 November 2026.**

**0. Status of this entry.** It replaces the two drafts titled D50 (`data/tuning/design-drafts/`). Where they and this entry differ, this entry governs; where this entry and plan §2 differ, §2 governs. Each item below carries its status from §2:
- *Decided or confirmed by the user* (30 November): (j), (j1), (j2), (o), (p), (q), (s), (u), (w), (x), (v), and the R06 drop.
- *Proposed, decided at stop S1* (plan §6): (a)–(i), (k), (r), and the new details this entry adds, each marked "proposed" where it appears. Nothing is built on a proposed item before the user decides it.

The full rules are in `docs/03-tuning-study.md`; the machine-readable values in `data/tuning/plan.json`.

**1. Why, and what it asks.** D37 item 7 and D45 item 2 make tuning a separately reported study, fixed in its own entry before it runs. D49 item 2(d) fixed two yardsticks and left the rest to this entry.
*The question:* on networks the tuning never saw, do re-tuned weights, or a declared variant that uses the whole budget, make greedy's placements catch more held-out attack paths and simulated attacks, and earlier, than the default weights (α, β, γ, δ, ε) = (1, 1, 1, 1, 0.1) at K = 4? H1–H3's measures judge it, with D49's yardsticks.

**2. What has run before this entry.** No measure on any study network; no study network exists.
- Phase D reproduces byte for byte on Python 3.14 (D50).
- The coordinator's check of batch R on 30 November ran the four existing self-tests on the testbed (evaluation, 40 explanation checks, 41 Screen 2 checks, the structure check); all pass.
- The drafts' run-time figure (about 0.6 s per network for 125 weightings and four budgets) came from throwaway random graphs, not from the generator, and printed no measure.
- *Disclosure:* this design was written knowing Phase D's results and D48–D49's post-hoc numbers (T1, T2, T6, T9).

**3. (a) Data — proposed.** Generated networks, not the testbed split by foothold. The foothold split is rejected because the testbed's results under five weightings are published (D41) and the split would have seven footholds. Networks 1–40 tune; networks 41–80 test (r).
- *Machines per network* (counts drawn uniformly): one firewall (OT DMZ); 1–2 jump hosts and 1–2 historians (OT DMZ); 1–3 engineering workstations and 1–2 HMIs (Supervisory); 1–3 PLCs, 0–2 RTUs and 0–2 backup switches (Control); plus the Attacker node (External). That gives 6–17 machines, 11.5 on average.
- *Connections:* the fourteen kinds the testbed records, as in the v1 draft (item 4): the firewall reaches every jump host and historian; with probability ½ a leftover firewall rule reaches one workstation; jump hosts reach workstations (each pair with probability ½, at least one each), every HMI, RTU and switch; workstations share files along a chain; each PLC is programmed by one workstation; each controller is polled by one HMI; every switch reaches every PLC; each HMI forwards to one historian; each historian is queried by at least one workstation.
- *Declared inputs, unchanged from Phase D:* SL-T vectors by zone; Damage in equal shares over the controllers (D33); ConduitSL by the edge rule (D33, A38); Crit with weights 0.25 each, its centrality part the frozen directed betweenness F reads; detectability from the frozen rubric's factors by zone and type, with D33's exposure exception.
- *Seeds:* network k is drawn with `random.Random(50000 + k)` under the pinned CPython 3.14 (x). Self-tests use seeds from 90001.
- *The testbed is one possible output* of these rules, including the new rule in item 4 (both its draws "no").

**4. The new connection rule, an extension of (a) — the user's C0 answer on (o).** Routes R10–R12 of the catalogue start at an internet-exposed HMI or PLC. The testbed has no connection for that, so (a) gains one rule, built the same way as D30's leftover firewall rule to a workstation:
- *The rule (proposed values):* with probability ½, a firewall rule passes outside connections to one HMI, drawn uniformly; independently, with probability ½, to one PLC, drawn uniformly. Each is recorded as an edge firewall → device, as D30 records firewall → Engineering WS-2.
- *What it stands for:* a device reachable from the internet through the perimeter, as in the catalogue's incidents (Unitronics 2023, FrostyGoop 2024, the 2023–2024 HMI intrusions, BlackEnergy2, Bowman Avenue Dam). Only HMIs and PLCs are exposed, because those are the device types the catalogue's sources name (R handoff, note 2). RTUs are not exposed: no incident in the catalogue reaches an RTU from the internet. R04, firewall → workstation, already runs on the existing workstation rule.
- *Conduits:* firewall → HMI crosses OT DMZ–Supervisory and firewall → PLC crosses OT DMZ–Control. Both conduits are already recorded (seed; D33, A38), so no conduit is added and the conduit check in `src/graph_model/` accepts the edges. *Verified* against `data/seed.sql`.
- *Detectability, by the existing rubric, with no new choice:* D33's exception gives an asset that a recorded firewall rule passes outside connections to the OT DMZ's exposure, E = 0.9. So an exposed HMI scores 0.4·0.9 + 0.3·0.7 + 0.3·0.7 = **0.78** (0.62 unexposed), and an exposed PLC 0.4·0.9 + 0.3·0.9 + 0.3·0.9 = **0.90** (0.62 unexposed). The exposure term in the cap (item 8) therefore sees exposed devices as riskier decoy sites, as it sees Engineering WS-2.
- *Why ½:* it matches the workstation rule, so about half the networks hold each exposed-device route. A higher value would tilt the paths toward internet-exposed routes. The alternative is to set each probability from the catalogue's share of exposed-device incidents (10 of 22); that ties the generator to a count of incidents that are reported, not to how common the setups are, so it is not recommended.
- *What it does not change:* the testbed, Phase D's inputs and its frozen files.

**5. The R06 drop — decided by the user, 30 November 2026.** Batch R found no incident with a readable free primary source for jump host → switch → PLC, P5's route, and the user chose to drop it from the catalogue (R handoff, decision 1; plan §8). The testbed keeps P5 (plan §1). What follows:
- *Generated networks keep their 0–2 backup switches,* with the switch connections of (a), because they are part of the testbed's topology and the simulation's routes run through them. No catalogue route passes a switch, so no written path does, and under D26 item 4 (Interaction is No off every path) no switch is ever a candidate on a generated network. Stage 2's route rule (item 11) can still pass through a switch. *Proposed:* the alternative, dropping switches from the generator, would make the testbed impossible as an output and change every network's centrality and simulation; not recommended.
- *The testbed self-test (B2a):* the generator, given the testbed's counts and draws, must rebuild its 18 connections, and P1–P4 from routes R01, R03, R04 and R05. P5 is supplied as the testbed's own path, not drawn from the catalogue, and with it the self-test must give the testbed's nine path-rule candidates, risk values and Crit. Plan §6's "rebuilds the testbed from the five original routes" is read this way (plan v0.4).
- *The testbed check in B3* uses Phase D's frozen inputs, P1–P5 included, as before.

**6. (o) The routes — decided by the user (A); (q) paths per network — decided by the user.** The catalogue (`03-attack-catalogue.md`, frozen in the study's manifest) gives 12 routes: R01–R05 and R07–R13. Each route has a machine-type sequence, a step template and a declared target (`03-tuning-study.md` §3).
- *Step templates (proposed):* R01, R03, R04 and R05 keep P1, P2, P3 and P4's step templates exactly (so the testbed self-test holds). The other eight routes take one step per machine, in route order. The target is the route's last machine, except R01 (the PLC, as P1), R05 (the historian, as P4).
- *A route fits a network* if its machine types exist joined by recorded connections, in either direction (D30). R03 and R08 need an RTU; R04 needs the leftover workstation rule; R10 needs an exposed PLC; R11 and R12 an exposed HMI (R11 also a PLC that HMI polls). The others fit every network by construction, except R09, which needs a jump-host-reached workstation that programs a PLC.
- *Count (q):* 7 paths per network, or 8 for networks of 15 or more machines (the Attacker not counted). Paths are spread evenly over the routes the network can hold: a fixed-seed shuffle orders the fitting routes, each route takes one path in turn, and the turns repeat (a repeat placed on other machines where possible) until the count is reached. Where more routes fit than the count, the shuffle decides which are left out. A placement is never repeated on one network; if a network runs out of distinct placements it keeps fewer paths, and the shortfall is reported.
- *Placement:* each path's machines are drawn uniformly among the placements that fit, with the network's own generator.
- *Paths are never tuned.* They are the threat model, not a setting (rev2 item 4).

**7. (j) Candidates per network — confirmed by the user; (j1) and (j2) decided by the user (A).**
- *Scoring:* the laptop model (`qwen3:4b-q4_K_M`, through Ollama) scores every machine of every network on Filter 1's four criteria, D26's scale and rules, from a packet per network. Plant profiles come from templates of the testbed's own profile texts by machine type (j1).
- *Validation (j2):* Claude validates every card the laptop rejects, plus a fixed-seed 20% sample of the rest (`random.Random(51020)`, drawn after the laptop run). Claude's answer replaces the laptop's where they differ, with a reason. The sample's disagreement rate with the laptop is reported with the results; at G1, VT's overturn rate is weighed with its cost when the validation scope is fixed.
- *The candidate set L* of a network is every machine that passes Filter 1 on the final answers, the Attacker excluded. *The path-rule set* (every machine on a path) is reported beside it, and every primary result is repeated on it.
- *An agent's check is not a human check* (rev2 item 3; D26 item 6): the thesis may not present these candidate sets as human-reviewed.
- *Proposed detail:* a machine on no path fails Interaction by D26 item 4 whatever the model answers, and needs no written reason. Its card is still exported and scored, as (j) says, but it is left out of the validation sample, since no answer could change it.

**8. (b) Weights and (c) the exposure cap — proposed.**
- *Grid (b):* α ∈ {0, 1}; β, γ, δ ∈ {0, 0.5, 1, 2, 3}; ε ∈ {0, 0.1, 0.5}; K = 4. That is 750 weightings, 716 of which can give distinct placements. Scaling all weights together, or K, changes no placement except through α = 0, which switches coverage off (rev2 item 5). Budgets B = 1–4. Criticality weights fixed.
- *Score of a weighting on a network:* for each budget, the mean of three measures of greedy's placement (held-out paths caught as a share; simulated detection; simulated earliness), then the mean over the four budgets, so 0 to 1.
- *Exposure:* F's Risk term, the placed decoys' summed detectability over K, averaged over the budgets.
- *The cap (c):* the chosen weighting has the highest mean score on the tuning networks among those whose mean exposure there is no higher than the defaults'. The defaults always qualify. Ties within 10⁻⁹ go to the weighting nearest (1, 1, 1, 1, 0.1) by the sum of absolute differences, then to the smallest (α, β, γ, δ, ε) in that order. The best weighting without the cap, "the risk-blind choice", is reported beside it. The grid is not refined.

**9. (d) The budget-filling variant — proposed.** Greedy, with any unused budget filled by the remaining candidates of highest betweenness (undirected, no Attacker node; D49), ties at the cut-off averaged over every completion. Run at the default and chosen weights. By construction it scores at least as well as greedy on every measure, so it is never presented as beating greedy; the question is how much more it catches, against which comparators, and at what added exposure (v1 item 6).

**10. Measures, comparators and (e) the hidden-path test — (e) proposed.**
- *Measures:* H1–H3's, as Phase D's code computes them: held-out interceptions (leave-one-path-out), and simulated detection and earliness on the primary population (footholds every machine except the Attacker and the controllers; objectives every controller and path target; slack 1; routes on the undirected graph without the Attacker; every pair weighs the same).
- *Comparators:* centrality, undirected with no Attacker node (primary), Phase D's directed form beside it; random's exact expectation by enumeration (at most C(17, 4) = 2,380 placements per budget), with greedy's rank; coverage-only, ties averaged (D37).
- *(e) The hidden-path test:* both forms, as D49 requires. *Per-fold, primary:* a fold's candidates are L restricted to machines on at least one training path, since a machine on the hidden path alone fails Interaction once that path is hidden (D26 item 4). A machine that failed only on its hidden-path score is not re-scored, so it stays out; this is a declared simplification. *Fixed, beside it:* Phase D's form.

**11. (k) Path stages — proposed; (p) Stage 2's candidates — decided by the user (A).**
- *Stage 2, route-rule paths:* for each test network, as many paths as it has, each drawn uniformly from the loop-free routes, at most one hop longer than the shortest, from an entry machine (the firewall, a jump host or a workstation) to a controller or historian, with no repeated step (rev2 item 4). Seeds `random.Random(52000 + k)`. Generated and frozen in B2b, before any scoring; run in B4, after the main test, by the same verdict rule, labelled a robustness stage. Its candidate set is the path rule on its own paths (p). About 285 paths.
- *Stage 3, AI-written paths:* dropped.

**12. (f) Margin and (g) verdict — proposed.**
- *(f):* no margin beyond Phase D's 10⁻⁹. Losses smaller than 0.01 are counted and reported (D49 item 2(d) asked that a margin, if any, be declared now).
- *(g) Primary verdict,* the chosen weights against the defaults on the 40 test networks. For each network D = score(chosen) − score(default). A two-sided exact sign test at 0.05 over the networks where |D| > 10⁻⁹:
  - *improves:* p < 0.05, more improve than worsen, and the test networks' mean exposure is no higher than under the defaults;
  - *improves, with more exposure:* the same, with higher mean exposure;
  - *worsens:* p < 0.05 and more worsen;
  - *no difference detected:* otherwise, including when the tuning chooses the defaults.

  With 40 untied networks the test needs 27 or more one way (p = 0.038); with 30 (the G1 cut), 21 (p = 0.043). Reported with the counts better, equal and worse, mean and median D with a seed-free 95% interval for the median, exposure and decoy counts, and per-measure, per-budget counts without tests.
- *Secondary verdict:* the risk-blind choice against the defaults, same rule. *H1–H3 per network,* reported, no verdict, as in v1 item 8. *Also reported:* greedy against the exhaustive F-optimum on every test network; how often greedy stops early; the networks' own statistics; the testbed check, labelled as seen data (v1 item 9).

**13. (r) Networks — proposed, in line with the user's direction.** 80: networks 1–40 tune, 41–80 test. G1 may cut to 60 from measured cost, and then keeps networks 1–30 and 41–70, so the cut is fixed now and cannot follow a result. Paths about 570 in all; laptop cards about 920.

**14. (h) Freeze and (i) order — proposed.**
- *(h):* the study's own manifest, `data/freeze/tuning-manifest.json`, holding the SHA-256 of the study's code, `plan.json`, the catalogue, the networks, Stage 2's paths, `candidates.csv`, and every frozen Phase D file the study imports or reads. The study refuses to run if any differs. `scripts/evaluate.py` and `data/freeze/manifest.json` stay Phase D's.
- *(i):* this entry before any study code. Then B2a (generator, packets, scoring script; self-tests only), LT and VT (5 trial networks, seeds 90001–90005 kept apart from the study's), G1, B2b (measures, runner, freeze tool, D52; then the 80 networks, Stage 2's paths and the packets), L and V (scoring and validation), G2 (`candidates.csv`), B3 (freeze; tune; the choice saved and hashed; test; testbed check; D53), B4 (Stage 2; D54).
- *Changed from v1:* the test networks are generated before the tuning runs, because their candidates need the laptop and Claude first. Integrity holds by item 15: no measure is computed on any network before B3, and the test stage records the tuning choice's hash.

**15. Integrity (plan §9).** No measure on any study network before B3; everything the run reads is frozen and hashed first; the tuning choice is hashed before any test network is scored; every run records its commit, manifest, plan hash and input hashes; nothing is re-run because of a result; a defect is handled as D39 item 1.

**16. Expectations, stated before any run** (from v1 item 10, kept): the risk-blind choice sets δ at or near 0 (likely); the cap binds (likely); greedy stops early at B = 3–4 on many networks (likely, T3); at B = 1 greedy often catches no held-out path (likely); under the per-fold form, centrality and random catch no more held-out paths than under the fixed form (certain in direction). *New:* exposed devices, at 0.78 and 0.90, are the riskiest candidates, so the cap makes them costly to place (likely). The primary verdict is open.

**17. What the thesis may claim** (v1 item 11, kept): only about networks from this rule; never that the weights suit a real plant or improve the testbed; the variant is never "better than greedy" as a finding; Phase D's results (D41, D44) stay the pre-registered answer.

**18. Limits.** The generator is the main assumption (T9). Routes come from reported incidents, which over-represent what gets reported, and three exposed-device routes rest on hacktivist incidents. The step templates of eight routes are declared, not taken from the incidents. Candidates come from a 4B laptop model and Claude, not a human. The score weighs three measures equally. One study, one run.

**19. Made with this entry.** `docs/03-tuning-study.md` (new) and `data/tuning/plan.json` (new); the drafts are superseded; `docs/sources.md` §FFF (#1100–#1105) for D50's python.org pages, with a correction to D50 by addition; `00-project-index.md`, `00-project-phases.md`, `00-project-timeline.md`; the plan to v0.4. No new source is load-bearing for the design itself, which rests on the project's own rules and the catalogue.

*Status: written by Claude (batch B1 thread) on 30 November 2026 from plan §2, the two drafts and the catalogue. The user's decisions are recorded as theirs; every item marked "proposed" waits for the user at stop S1. No study code exists and nothing has run on any generated network. Reference: D26, D30, D33, D37, D39, D41, D45, D49, D50, plan §2, `03-attack-catalogue.md`, `03-tuning-study.md`, `data/tuning/plan.json`.*
*[Stop S1, 30 November 2026, 18:00 UTC: the user accepted every item marked "proposed" in this entry as recommended (the decision card "Accept D51's proposed items as recommended?"). Every item is now decided by the user; the text above is unchanged. Plan v1.0.]*
*[Addition, 1 December 2026 (plan v1.1, from the design chat's handover, `data/tuning/handoffs/M0-close.md` item 3): the user's opening brief requires every command to finish within 10 minutes, which this entry did not state. B2b's acceptance (plan §6) now times each command on generated networks, and any that would take longer is split into resumable parts. The text above is unchanged.]*
*[G1, 30 November 2026, 20:21 UTC (1 December, 01:51 IST): the user approved the G1 package as recommended (the decision card "Approve the G1 package for the rest of the tuning study?"; analysis in `data/tuning/tasks/G1.md`, values in `data/tuning/plan.json`'s `g1` block). (r): 80 networks, with the declared 60-network subset (tuning 1–30, test 41–70) allowed for cost alone, and only before the first V thread starts. (j2): A unchanged; a V thread whose sample disagreement on the Filter 1 outcome is above a quarter stops and reports. (q) unchanged; B4 (Stage 2) kept. Item 6's step templates, by addition: each step of R02 and R07–R13 also carries a technique ID and name that `03-attack-catalogue.md` §2 records for that movement in one of the route's backing incidents, chosen to match the step's tactic label; where none matches, B2b stops and asks. The reason: technique labels enter neither F nor the evaluation, but they reach the laptop's scoring through the packets, and the rubric is written for techniques (VT's observation). B2b builds it and records it in D52; LT and VT used packets with these IDs empty, and the trial networks are not re-scored. Item 18's limit on declared templates still holds for the step structure and the tactic labels; the technique names are taken from the incidents. The text above is unchanged.]*
*[Addition, 1 December 2026 (thread "Verify B2b and record decisions"): for batch L only, the user departs from the 10-minute rule of the addition above; see D52's addition of this date. The text above is unchanged.]*
*[RP, 1 December 2026, 15:29 UTC (20:59 IST): the user approved the re-plan as recommended (decision card "Approve the re-plan to finish testing and tuning by 19 December?"; analysis in `data/tuning/tasks/RP.md`). By addition, these values of `plan.json`'s frozen `g1` block are replaced; the block itself is unchanged, as the record of G1's time. `g1.weeks` (working to 9 December, buffer 10–14 December) gives way to the user's deadline: all testing and tuning finished by 19 December 2026 (plan §8). `g1.weekly_rate_rule` gives way to RP §9's rule, which is its "scaled to the work left after it" form with the user's order of cuts: w, the weekly points that one typical 9 M thread uses, is measured on the first thread on the Pro limit (the L check). w ≤ 15: (a) a fresh coordinator conversation only; 16–22: also (b) the V threads on Sonnet 5.5; 23–25: also (c) the declared 60-network subset (tuning 1–30, test 41–70); 26–30: also (d) B4 and its check dropped; above 30: stop and ask the user about (e), the laptop's answers alone, which would change item 7. (b) and (c) can be taken only before V1; (d) only before B3 starts, or by the date rule below. The rule runs again at the weekly resets of 3 and 10 December. If (b) is taken, `g1.lighter_model` ("none") gives way too, with a safeguard: V1 first re-decides VT's 10 decided trial cards without reading VT's decisions, and stops and asks if it differs on more than 1 of the 10 Filter 1 outcomes; the disagreement rate reported with the results (j2) is the one measured in V, with the model named. Checkpoints: if V (with G2 verified) is not done by the end of 12 December, the coordinator stops and asks; if B3, its independent check and D53 are not committed by the end of 16 December, B4 is dropped, a date rule fixed before any result exists; nothing runs after 19 December, 23:59 IST. (a) is taken now. Which further cuts the rule takes is recorded when it is applied, before V1. The text above is unchanged.]*
*[RP's rule applied, 2 December 2026 (thread "Apply re-plan rule and write V task", after the coordinator's check of L at `b6dcaae`): the first thread on the Pro limit was L's check on the user's computer (`data/tuning/handoffs/L.md`). The usage card read weekly 53% → 54% and five-hour 3% → 6% over 1.33 M tokens counted from that session's transcript, cache reads included. The card shows whole points, so the weekly change is under 2 points: r is under 1.5 weekly points per million, and w (9 M) is under 14. That is an upper bound from a short thread, not a measurement of w, and it falls in the band w ≤ 15: (a) only. (b) and (c) are not taken, and cannot be taken once V1 starts: the V threads run on Opus 5.5, so `g1.lighter_model` ("none") stands and no 10-card safeguard applies, and all 80 networks stay, so (r) and (j2) are unchanged. (d) stays open to the rule at the resets of 3 and 10 December, on the actual readings, and to the 16 December date rule. *Unconfirmed*, as L's handoff says: that the card counts tokens as the transcript does, cache reads included. Which row of RP §3 cloud threads follow is confirmed from the user's readings around this thread, before V1 (`data/tuning/tasks/V.md` §1). The text above is unchanged.]*
*[Usage readings dropped and cut (d) narrowed, 2 December 2026 (the user's message of 14:57 UTC, 20:27 IST, and their approval of the executive report of the whole plan, "Approve and start V1", 15:06 UTC, 20:36 IST; recorded in the commit that opens V1, thread "Validate laptop answers, networks 1–40 (V1)"). (1) No usage readings from now on. The user's words: "forget the current reading from now on … just run and when you are outof token pause the task or conitnue from the safe checkpoints … if i found the usage is about to over then i will pre inform you - only if i check". The two-reading rule (plan §8) ends. Threads record their tokens as "not measured" with no readings, and a thread that runs out of tokens pauses and resumes from its last commit, never re-deciding committed work. With it go: RP §9's rule at the weekly resets of 3 and 10 December (there are no readings to run it on), the check of RP §3's row before V1 (`data/tuning/tasks/V.md` §1) and V's stop "no before readings: wait" (`tasks/V.md` §8). The user warns the coordinator if they see the usage nearly out. (2) Cut (d), dropping B4 and its check, is taken only by the 16 December date rule (RP §10), or earlier if the user warns that the usage is nearly out and chooses to drop B4 before B3 starts. (a) stays the only cut taken; (b) and (c) lapse as V1 starts, so V runs on Opus 5.5 over all 80 networks. The checkpoints of 12, 16 and 19 December stand. No measure has been computed on any study network. The text above is unchanged.]*
*[Addition, 2 December 2026 (thread "Check V2 and write B3 task"; the user's decision card of 16:49 UTC, 22:19 IST): item 7's path-rule repeat is met by identity and is not run, because L and the path-rule set are the same machines on all 80 networks; see D52's addition of this date. The text above is unchanged.]*


**D52 — The tuning study's build (batch B2b): measures, runner, freeze tool, Stage 2's generator and their self-tests; G1's technique names on the eight catalogue routes, with five tactic labels following the incidents by the user's decision; every command timed under 10 minutes; the code frozen and hashed before the 80 networks, their packets and Stage 2's paths were generated. No measure has been computed on any study network. 1 December 2026.**

**0. Status.** Written by Claude (thread "Freeze study code (batch B2b)") under `data/tuning/tasks/B2b.md`, plan v1.1 and D51. One item was the user's decision, at B2b's stop (item 2). Everything else is a reading of D51 and `03-tuning-study.md` made in code, declared here so the user can change it before B3 runs; none changes which networks, paths or candidates are drawn.

**1. What was built** (`src/tuning/`, `scripts/`; the B2a code is kept and extended):
- `measures.py`: the measures of `03-tuning-study.md` §6, §8 and §9 (D51 items 8–12), by calling Phase D's frozen functions unchanged: greedy and the centrality baseline, `score`, `leave_one_path_out`, the simulation's population and `evaluate_placement`, the coverage-only comparator, and `graph_model`'s loaders and centrality. It decides only which candidates and paths each call receives, and averages.
- `scripts/tuning_run.py` with `runio.py`: the stages tune, choose, test, verdict, testbed (seen data) and Stage 2, with run folders (`runs/<run-id>/run.json`, `log.txt`, `networks/<k>.json`, `results.json`) and `runs/index.csv`.
- `scripts/tuning_freeze.py` with `freeze.py`: `data/freeze/tuning-manifest.json`, written once and only ever added to.
- `stage2.py` and `scripts/tuning_stage2.py`: Stage 2's route-rule paths (§10).
- `scripts/tuning_study_selftest.py`: 65 checks (item 9).
- Changed from B2a: `routes.py` (the technique table, item 2); `scripts/tuning_packets.py` (the study's packets go to `review/packets/`, plan §4); `scripts/tuning_score.py` (`--max-minutes`, item 7). The trial's outputs are unchanged and the B2a self-test still passes with its log byte-identical. Regenerating the trial packets with this code would differ on the eight routes' labels; they are not regenerated.

**2. G1's technique names — the user's decision at B2b's stop (1 December 2026, 02:23 UTC, the card "Choose how to label the 5 catalogue route steps with no matching technique": option A).**
- *The rule applied* (`plan.json` `g1.technique_labels`): a technique counts for a step when `03-attack-catalogue.md` §2 records it, in one of the route's backing incidents, for what happened on that step's machine or the hop into it, and its tactics in ATT&CK v20.1 (`sources.md` #1097, the STIX bundles read again on 30 November 2026) include the step's declared label. First backing incident in §1's order, then first technique listed. Oldsmar (I11) is not used, since the catalogue marks it unconfirmed.
- *Found:* 15 of the 20 steps have such a technique. Five have none: R07's HMI (Lateral Movement) and PLC (Impair Process Control), R09's PLC (Impair Process Control), R12's HMI (Impact) and R13's HMI (Impact). The rule says stop and ask, and B2b stopped (`data/tuning/tasks/B2b-techniques.md`, commit `900e5ef`).
- *Decided (A):* all 20 steps carry the incident's technique; on the five, the tactic label becomes the one ATT&CK gives the technique the incident records: R07 Execution — T0823 Graphical User Interface and Impact — T0831 Manipulation of Control (I10); R09 Lateral Movement — T0843 Program Download (I07); R12 Collection — T0801 Monitor Process State (I03); R13 Inhibit Response Function — T0809 Data Destruction (I05). The full table is in `03-tuning-study.md` §3 and `src/tuning/routes.py`.
- *Effect:* labels enter neither F nor any measure; they reach only the laptop's scoring. D51 item 18's limit "the step templates of eight routes are declared, not taken from the incidents" now holds for the step structure only. LT's and VT's figures stay as measured on packets with these steps blank.

**3. B2a's note on `compute_criticality`.** The frozen function reads conduits from the testbed database's path, not the network's own. The study keeps calling it unchanged, and `network_context` refuses any network on which ConduitSL from the network's own database differs from the testbed's (self-tested with a doctored copy of the testbed database). The runner needs the testbed database present.

**4. Readings made in code** (none changes a drawn network, path or candidate; each can be changed before B3 by a dated addition here):
- *Score's hold-out form:* the choice (§7) uses Score with the per-fold form, the primary one (D51 item 10 (e)); Score with the fixed form is computed beside it, and the choice it would give is reported, not used.
- *The path-rule repeat* (D51 item 7, "every primary result is repeated on it"): read as a full repeat (tune, choose, test, verdict) with the path-rule set in place of L, `--set path_rule`, reported beside the primary. The testbed check and Stage 2 use the primary (L) choice.
- *Comparators:* centrality is Phase D's function (the top B, ties in candidate order, which is asset id), in both definitions, undirected primary (D49 (d)); random is the exact expectation over every placement of min(B, |L|) candidates, in each fold for the per-fold form; coverage-only is ties averaged (D37). Greedy's rank (D49 (d), T1) is counted on simulated detection and earliness at the default and chosen weights.
- *The variant's fill* (§8): undirected betweenness without the Attacker, Phase D's centrality function on that graph; values within 10⁻¹² count as tied, and every completion over a tied cut-off is equally weighted.
- *The exhaustive F check:* every placement of at most B candidates, at the default, chosen and risk-blind weights.
- *H1–H3 per network* (reported, no verdict): Phase D's rules with the primary forms (per-fold held-out catches, undirected centrality, exact random, coverage-only ties averaged).
- *Reported counts:* better, equal and worse per measure and budget (held-out catches in both forms, detection, earliness, exposure, decoys) for chosen against default, risk-blind against default and the variant against greedy; the variant's comparisons use the same sign-test function, labelled descriptive, since by construction it cannot lose (D51 item 9).
- *The median's 95% interval:* distribution-free, from order statistics with binomial coverage (no seed).
- *Stage 2* (§10): routes pooled over every entry-to-target pair (each pair's own shortest + 1), drawn without replacement with `random.Random(52000 + k)` from the pool in sorted order, as many as the network's written paths; a shortfall is reported. No tactic or technique: no packet is made from them.
- *`candidates.csv`'s format* (G2 writes it): one row per machine, the Attacker excluded, with columns network, asset_id, name, L, path_rule (1 or 0).
- *Where files go:* the networks in `data/tuning/networks/`, the packets in `data/tuning/review/packets/`, Stage 2 in `data/tuning/paths/stage2.jsonl` (plan §4).

**5. Integrity, as enforced by the runner** (plan §9; D51 items 14–15): it refuses to start unless every file in the study's manifest and in Phase D's matches and its inputs are frozen; study networks are read only with `--batch B3` (B4 for Stage 2); every network is regenerated by the frozen code and must equal its frozen line byte for byte; `test` refuses unless `choice.json` is committed, unchanged and carries the hash `choose` recorded; a stage that has written its results is never run again; every session records its commit, whether the tree was dirty, the manifest's and plan's hashes and its inputs' hashes; every network's result records its own inputs, and a resumed command refuses a saved result computed from other inputs.

**6. The 10-minute rule** (D51 by addition). Every command the later batches run was timed in the cloud on generated networks of the study's size, self-test seeds from 90101 with the path-rule set as candidates (never smaller than L, D26 item 4):

| Command | Measured | Within 10 minutes |
|---|---|---|
| `tuning_run.py tune` (one arm, 40 networks) | 80 networks in 417 s, at most 9.0 s per network; so about 3.5 minutes | yes; it stops cleanly before `--max-minutes` (9) and resumes |
| `tuning_run.py choose` | 0.6 s (40 networks) | yes |
| `tuning_run.py test` (40 networks) | 7 s, at most 0.5 s per network | yes |
| `tuning_run.py verdict` | under 0.1 s | yes |
| `tuning_run.py testbed` | 0.1 s | yes |
| `tuning_run.py stage2` (40 networks) | 2.2 s | yes |
| `tuning_packets.py study` (80 networks and packets) | 2.2 s on 80 self-test networks; timed again on the study run (item 8) | yes |
| `tuning_stage2.py` | 0.07 s for 40 networks | yes |
| `tuning_score.py run --dry-run` | 0.04 s for 80 packets | yes |
| `tuning_score.py run` (L, on your computer) | not timeable in the cloud (no Ollama); at LT's 25.9 s per card, the largest network (at most 17 cards; 15 on the 80 self-test networks) takes about 7.3 minutes | yes, run as `--max-minutes 9`: it starts a network only if its cards fit before the limit at the slowest per-card time seen (40 s before any), then stops with exit code 3 and resumes |
| self-tests | 2–6 s each | yes |

The full tune is about 7 minutes for both arms and is split by arm and, if needed, by the time limit. *Confidence: measured, in one cloud container; the user's computer was not used.*

**7. The freeze** (D51 item 14 (h)). Order, each step its own commit: the code, self-tests, this entry and the spec's update; then `scripts/tuning_freeze.py write` records 37 files in `data/freeze/tuning-manifest.json` (the study's code and scripts, `plan.json`, the catalogue, 16 of Phase D's frozen files the study or its self-test reads, Phase D's manifest, and D42's Ollama client); then the networks, packets and Stage 2's paths are generated with that frozen code and added. `candidates.csv` is added at G2 or B3. `scripts/evaluate.py` and `data/freeze/manifest.json` stay Phase D's.

**8. What was generated** is recorded in the addition below, after the generation.

**9. Checks.** `tuning_study_selftest.py`, 65 of 65: the technique table against the catalogue's text and ATT&CK v20.1's tactics; the measures against Phase D's own code on the testbed at every budget (greedy's and centrality's placements, the fixed hold-out form and the simulation, and coverage-only); on 20 self-test networks, the per-fold form never gives centrality or random more held-out catches than the fixed form (D51 item 16), the variant never scores below greedy, random's enumeration is the exact expectation; the variant's tie rule; the conduit check; the sign test (27 of 40, p = 0.038; 21 of 30, p = 0.043, as D51 states), the interval and the four outcomes; the choice's cap and tie-breaks; the freeze tool's refusals; the runner's refusals, stop and resume, and a run end to end on self-test networks; Stage 2's paths; the scorer's time limit. The five existing self-tests pass; Phase D's 19 frozen files match their manifest.

*Status: built and checked by Claude on 1 December 2026; item 2 is the user's decision; items 4's readings wait for the user to see, and stand unless changed by a dated addition before B3. No measure has been computed on any study network. Reference: D26, D37, D39, D49, D51, plan §2 and §9, `03-tuning-study.md`, `data/tuning/tasks/B2b.md`, `data/tuning/tasks/B2b-techniques.md`.*
*[Addition, 1 December 2026 (B2b, after the generation; item 8): with the code frozen at `843a1f0` (manifest committed in `f8c98f9`), `tuning_packets.py study --batch B2b` (1.7 s) and `tuning_stage2.py --batch B2b` (0.3 s) generated, in commit `5d7914c`: 80 networks of 7–15 machines (mean 11.48), 565 written paths (283 on the tuning networks, 282 on the test networks), no shortfall; every route drawn (R01 64, R02 61, R03 33, R04 29, R05 63, R07 62, R08 45, R09 55, R10 33, R11 27, R12 34, R13 59); 80 packets with 918 cards, the longest prompt 8,876 characters; Stage 2, 282 paths on the 40 test networks, no shortfall. An exposed workstation, HMI and PLC each occur on exactly 40 of the 80 networks; that is chance (each is a ½ coin; self-test seeds 90101–90180 give 44, 28 and 41). SHA-256: `networks.jsonl` 690cb6c1…4846, `stage2.jsonl` e9b3c7fa…6c56, the packets' `SHA256SUMS` 97cb151b…9b71; all 84 files are in `tuning-manifest.json` (121 in all). The runner refuses every study stage now: in B2b by batch, and with `--batch B3` because `candidates.csv` is not yet frozen. No measure has been computed on any study network.]*
*[Addition, 1 December 2026, 14:39 UTC (the user's message; recorded by the thread "Verify B2b and record decisions"). (1) **Item 4.** The user has read item 4's three main calls, as B2b's handoff names them, and accepts them: Score's choice uses the per-fold hold-out form, with the fixed form's choice reported beside it; the path-rule set gets a full repeat of tune, choose, test and verdict, reported beside the primary; Stage 2 draws routes without replacement. These three are now the user's decision. Item 4's other readings stand under its own rule (unchanged unless a dated addition changes them before B3); the user was not asked about them one by one. (2) **Item 6, L.** From network 3, the user runs L on their computer, in a terminal, as one command, `tuning_score.py run data/tuning/review/packets data/tuning/review/laptop --max-minutes 720`, in place of about 80 commands run by Claude with `--max-minutes 9`. This departs from the 10-minute rule (D51's addition) for L only. The user's reason: after the credit expires (22:18 IST), each Claude-run part would draw on their Pro limits. *Effect:* none on the answers. The model, its options (temperature 0, seed 0), the prompt, the packets and their hash checks are unchanged, and the time limit decides only whether the next network is started; networks 1 and 2, scored in nine-minute parts (`c1bafbb`), are skipped on resume because their packet hashes match. What changes: no Claude session watches the run, and a crash or sleep loses only the network in progress, which the same command scores again. The next local session verifies the hashes (the laptop's `SHA256SUMS`, `tuning_freeze.py check`), writes L's handoff, commits and pushes. The text above is unchanged.]*
*[Addition, 2 December 2026, 16:49 UTC (22:19 IST): the user's decision card "Skip B3's second run on the path-rule set, since it would duplicate the first?", answered "Skip it and record why"; recorded by the thread "Check V2 and write B3 task" after the coordinator's verification of V2 and G2, before any measure on a study network. **Item 4, the path-rule repeat.** The full repeat with `--set path_rule` (tune, choose, test, verdict), accepted by the user in the addition of 1 December, item (1), is not run. The reason is a fact about the frozen inputs, found before any measure: in `candidates.csv` (frozen at G2 in `6d0b802`; SHA-256 `48a18978…41d3`), L and the path-rule set are the same 680 of 918 machines, network by network, on all 80 networks. After V, every machine on a written path passes Filter 1 (the laptop passed 666 and V overturned the other 14), and every machine on no path fails by D26 item 4 (`handoffs/V2.md`, G2). The coordinator recomputed both columns from `decisions.csv`, the laptop's answers, `networks.jsonl` and Filter 1's `passes`, without G2's script, and got the same 918 rows. `--set` changes only which column of `candidates.csv` the runner reads (`scripts/tuning_run.py`, `cmd_study`), so every network's inputs, and so every number, would be the same as the primary run's. *Effect:* D51 item 7's "every primary result is repeated on it" is met by that identity: every primary result of B3 is also the path-rule result, and D53 and the results say so, with this evidence. B3 never passes `--set path_rule` (`data/tuning/tasks/B3.md` §3). It saves about 4 minutes of computing and a second, identical table that a reader could take for independent support. The testbed check and Stage 2 are unaffected (they use the primary choice). Item 4's other readings stand. The text above is unchanged.]*

**D53 — The tuning study's run (batch B3): the freeze confirmed and the candidates' builder added; the 750 weightings tuned on networks 1–40 at budgets 1–4; the choice (1, 2, 1, 1, 0.5) committed before any test network was scored; the test run once on networks 41–80; the primary verdict "no difference detected" (20 better, 9 equal, 11 worse, p = 0.150); the testbed check, as seen data. No path-rule repeat, by the user's decision. 2 December 2026. Independently checked: passed (2 December 2026).**

**0. Status.** Written by Claude (thread "Run B3 tuning and test") under `data/tuning/tasks/B3.md`, plan v1.1, D51 and D52, on 2 December 2026. The numbers below are copied from the run's files (`choice.json` and the three `results.json`), except where an item says it was counted by this thread from the per-network files; nothing here is a finding until the independent check (plan §5; `tasks/B3.md` §7) passes. These are the first measures computed on any study network.

**1. What ran.** On branch `tuning-study`, Python 3.14.6 from `requirements.lock`, the testbed database built by `scripts/setup.py` with the 10 confirmed cards restored.
- *Start checks* (`tasks/B3.md` §2), all passed before anything ran: `tuning_freeze.py check` (122 files, and Phase D's manifest); `tuning_run.py check`; `tuning_candidates.py check` (byte for byte; L 680, path-rule set 680, L 5–12 per network); `tuning_validate.py check` (385 decisions); the `SHA256SUMS` of `review/validation/` (5), `review/laptop/` (160), `review/packets/` (80) and `networks/` (1); `tuning_study_selftest.py` 65 of 65 and `tuning_selftest.py` 61 of 61, their logs unchanged; no `runs/` folder; `main` at `c8a402a`.
- *The freeze addition:* `tuning_freeze.py add "B3 opening" scripts/tuning_candidates.py`, the tool that wrote the frozen `candidates.csv` at G2; its SHA-256 `30d3fe2e…a86a` equals `ledger.csv`'s row at `603ea77`. The runner does not read it, so no input of the run changed. 123 files; both checks pass after it. Committed in `f1084b0` ("B3 opened"). Manifest SHA-256 from then on `f16bc89f…1564`; `plan.json` `853e04f5…b58a`.
- *Inputs, recorded in every session:* `networks.jsonl` `690cb6c1…4846`, `candidates.csv` `48a18978…41d3`, `stage2.jsonl` `e9b3c7fa…6c56` (hashed in the session header only; no B3 stage loads Stage 2's paths).
- *Stages, each run once, each by one command that exited 0* (`runs/index.csv`):

  | Stage | Command | Session (UTC) | At commit | Dirty | Output committed in |
  |---|---|---|---|---|---|
  | tune | `tuning_run.py tune --batch B3 --set L` | 16:55:39–17:00:32, 40 of 40 networks | `f1084b0` | false | `63bc55d` |
  | choose | `tuning_run.py choose --batch B3 --set L` | after 17:00:32, before its commit at 17:00:52 (no session record; it reads the tune files) | — | — | `63bc55d`, alone with `tune-L/` and `index.csv` |
  | test | `tuning_run.py test --batch B3 --set L` | 17:01:09–17:01:17, 40 of 40 networks | `63bc55d` | false | `068fbca` |
  | verdict | `tuning_run.py verdict --batch B3 --set L` | after 17:01:17, before its commit at 17:01:37 (no session record) | — | — | `068fbca` |
  | testbed | `tuning_run.py testbed --batch B3` | 17:01:44 | `068fbca` | false | `fe78f4b` |

- *Order:* `choice.json` (SHA-256 `4330dd61…cd48`) was committed and pushed in `63bc55d` before the test stage started; the test's session ran at that commit and records `choice_sha256` `4330dd61…cd48`, as does every test network's file and the testbed run. The runner refused nothing.
- *Output hashes:* `runs/tune-L/results.json` `823a1a44…adb8`; `runs/tune-L/choice.json` `4330dd61…cd48`; `runs/test-L/results.json` `260fe69d…c743`; `runs/testbed/results.json` `27318d83…c161`; `runs/index.csv` `0610af66…1f20`. Every row is in `ledger.csv`.
- *The path-rule repeat: not run,* by the user's decision (D52's addition of 2 December, 16:49 UTC). L and the path-rule set are the same 680 of 918 machines on all 80 networks (`candidates.csv` `48a18978…41d3`; G2's check; the coordinator's recomputation without G2's script), and `--set` changes only which of the two identical columns the runner reads. So every primary result below is also the path-rule result, by construction, and D51 item 7's "every primary result is repeated on it" is met by that identity. No run with `--set path_rule` exists.

**2. The choice** (`03-tuning-study.md` §7; `runs/tune-L/choice.json`). On the 40 tuning networks:
- *Default* (1, 1, 1, 1, 0.1): mean score 0.5476, mean exposure 0.3878.
- *Chosen* (α, β, γ, δ, ε) = **(1, 2, 1, 1, 0.5)**: mean score 0.5529, mean exposure 0.3867; alone at the top of the 416 weightings whose mean exposure is no higher than the default's (no tie-break needed).
- *Risk-blind* **(1, 1, 1, 0, 0.1)**: mean score 0.5624, mean exposure 0.4046; tied at the top with (1, 1, 1, 0, 0), and the tie went to (1, 1, 1, 0, 0.1) by the least Σ|w − default| (1.0 against 1.1).
- *The cap binds:* the best weighting overall is more exposed than the default, so the chosen and risk-blind weightings differ.
- *The fixed hold-out form's choice* (D52 item 4; reported, not used): the same, with the same scores. The two forms' mean scores are equal for all 750 weightings. That follows from greedy's rule: it adds a machine only for a strictly positive gain in F, and F's positive terms (coverage, earliness, protected criticality) count only paths a decoy intercepts, so greedy never places a decoy on a machine that is on no training path, and the per-fold restriction of the candidates never changes its placement. The two forms differ only for methods that fill the budget (the variant, centrality, random).

**3. The primary verdict** (D51 item 12; `runs/test-L/results.json`, `primary`). The chosen against the default weights on the 40 test networks, D = score(chosen) − score(default):
- **No difference detected.** Better 20, equal 9 (|D| ≤ 10⁻⁹), worse 11; 31 untied networks, of which 22 one way were needed for p < 0.05; two-sided exact sign test p = 0.1496.
- Mean D 0.0009; median D 0.0005, with the seed-free 95% interval [0, 0.0238] (order statistics 14 and 27, coverage 0.962). Losses under 0.01: 0.
- Mean exposure on the test networks: chosen 0.3991, default 0.3943 (the cap held on the tuning networks; on the test networks the chosen weights are slightly more exposed; the exposure condition does not enter an outcome of "no difference detected").
- Decoys, mean per network at B = 1–4 (counted by this thread from the per-network files' `placed`): default 1, 2, 2.90, 3.25; chosen 1, 2, 2.95, 3.40. Placed more decoys than the default: B = 3 on 2 networks, B = 4 on 5 (`per_measure_per_budget`).
- The fixed form beside it gives the same verdict and numbers (item 2).

**4. Also reported** (`runs/test-L/results.json`).
- *Secondary verdict,* risk-blind against default: **improves, with more exposure**; better 32, equal 4, worse 4, p = 1.9 × 10⁻⁶; mean D 0.0203, median 0.0187, interval [0.0119, 0.0250]; 2 losses under 0.01; mean exposure 0.4225 against 0.3943.
- *The variant against greedy* (descriptive: by construction it cannot lose, D51 item 9; never presented as beating greedy, item 17): at the default weights 35 better, 5 equal, 0 worse, mean D 0.0245, exposure 0.4311 against 0.3943; at the chosen weights 31, 9, 0, mean D 0.0204, exposure 0.4278 against 0.3991. It differs from greedy only at B = 3 and 4, where greedy stops early.
- *Per measure and budget* (chosen against default, better/equal/worse; full table in `per_measure_per_budget`): held-out paths caught (per-fold) B1 7/28/5, B2 14/20/6, B3 18/18/4, B4 9/28/3; simulated detection B1 2/31/7, B2 2/29/9, B3 4/27/9, B4 6/24/10; earliness B1 7/31/2, B2 11/29/0, B3 9/27/4, B4 13/24/3. The chosen weights catch more held-out paths more often than fewer, and detect less often than more.
- *H1–H3 per network* (no verdict): H1 supported 3, mixed 28, not supported 9; H2 1, 21, 18; H3 0, 28, 12.
- *Greedy against the exhaustive F-optimum:* greedy is F-optimal in 391 of 480 cells (40 networks × 4 budgets × 3 weightings); the largest gap is 0.601.
- *Greedy stops early* (default weights): B = 1 on 0 networks, B = 2 on 0, B = 3 on 4, B = 4 on 26 of 40.
- *Mean score and exposure of every method on the test networks* (counted by this thread from the per-network files' `scores`; descriptive, no test): greedy at the default 0.549 / 0.394, chosen 0.550 / 0.399, risk-blind 0.570 / 0.423; the variant at the default 0.574 / 0.431, at the chosen 0.571 / 0.428; centrality undirected 0.630 / 0.433, directed 0.591 / 0.445; random's expectation 0.485 / 0.426; coverage-only 0.544 / 0.438. Centrality always places B decoys; greedy stops early (above).
- *The test networks:* 7–15 machines (mean 11.2), 13–38 connections (22.8), 7–8 paths (7.05), 5–11 candidates (8.4), 0–3 exposed devices (1.5).
- *The testbed check, seen data* (`runs/testbed/results.json`; Phase D's frozen inputs, P1–P5; it is not a test): the chosen weights give exactly the default's scores and placements at every budget (score 0.5446, exposure 0.375, decoys 1, 2, 3, 3); risk-blind 0.5279; the variant 0.5757; centrality undirected 0.6081, directed 0.5091; random 0.4315; coverage-only 0.4205. Greedy is F-optimal in all 12 cells. H1 mixed (holds at B = 2–4), H2 mixed (B = 1), H3 mixed (B = 1–2).

**5. Expectations stated before any run** (D51 item 16), against what happened:
- The risk-blind choice sets δ at or near 0 (likely): **as expected**, δ = 0.
- The cap binds (likely): **as expected.**
- Greedy stops early at B = 3–4 on many networks (likely, T3): **as expected at B = 4** (26 of 40 test networks); **not at B = 3** (4 of 40).
- At B = 1 greedy often catches no held-out path (likely): **as expected**; at the default weights it catches none on 16 of 40 test networks, at the chosen on 14 (counted by this thread from the cells' per-fold catches).
- Under the per-fold form, centrality and random catch no more held-out paths than under the fixed form (certain in direction): **as expected**; no cell of 480 (40 networks × 4 budgets × three methods) has more, and 237 have fewer (counted by this thread).
- Exposed devices are the riskiest candidates, so the cap makes them costly to place (likely): **in that direction**, descriptive only. Of greedy's decoys with every path known, over the 40 test networks and B = 1–4 (counted by this thread from the cells' `placement` and `networks.jsonl`'s `exposed`), 92 of 366 sit on exposed devices at the default weights, 65 of 374 at the chosen and 100 of 387 at the risk-blind. Not every exposed device is among the riskiest: an exposed workstation keeps detectability 0.72; the exposed HMI and PLC are at 0.78 and 0.90.
- The primary verdict was open: it is "no difference detected".

**6. The candidates' disclosures.** j2's figure: the sample's disagreement with the laptop model on the Filter 1 outcome was 0 of 133 over all 80 networks (`review/validation/summary.json`), the validating model being the one named in D51's addition of 2 December (RP's rule applied); 14 of 14 cards the laptop rejected on a path were overturned. The candidate sets were scored by a 4B laptop model and validated by an AI agent; by D51 item 7 they may not be presented as human-reviewed.

**7. What the thesis may claim** (D51 item 17, unchanged): only about networks from this generator's rule; never that the weights suit a real plant or improve the testbed (on the testbed the chosen weights change nothing, item 4); the variant is never "better than greedy" as a finding; Phase D's results (D41, D44) stay the pre-registered answer. For this run in particular: the primary question, whether the re-tuned weights under the exposure cap beat the defaults on unseen networks, was answered "no difference detected"; the risk-blind weights improve the score only by placing more exposed decoys; and the comparators' mean scores are descriptive, without a test.

**8. Limits** (D51 item 18, unchanged): the generator is the main assumption (T9); the routes come from reported incidents; eight routes' step templates are declared; the candidates come from a laptop model and Claude, not a human; the score weighs three measures equally; one study, one run, and nothing re-run because of a result.

*[Addition, 2 December 2026, the user's yes (21:01 UTC), after every study result existed: the Colab side check joins `tuning-study` as a reproducibility check outside the study, not study input. It re-scored the 80 packets on a free Colab T4 with the frozen scorer at `745c5ee`, the laptop's Ollama 0.40.19 and model digest, temperature 0, seed 0, thinking off. The Filter 1 outcome is the same on 912 of 918 cards (99.3%), all four answers on 838 (91.3%); Colab took 5.7 s a card against the laptop's 22.8 s. The laptop's answers stay the study's (D51; plan §2 (j)). Files: `tools/colab/` (brought in by a merge of `claude/project-thread-upjybj`, touching `tools/colab/` only, so that the helper commit `0bcf7c6` the notebooks fetch stays reachable) and `data/tuning/side-checks/colab/` (note, `comparison.json`, `compare.py`, Colab's zip `cb12a193…f8bf9`, whose own SHA256SUMS passes). `comparison.json` was re-made from the zip and `review/laptop/` when added and is identical. No study script reads these files, none is in the freeze manifest, and no frozen file, input or result changes.]*

*Status: written by the B3 thread on 2 December 2026; independently checked the same day by the thread "Independently check B3 results", which did not produce B3: all ten items of `tasks/B3.md` §7 pass (`data/tuning/handoffs/B3-check.md`, `6b94758`; ledger `f120bb9`), so the numbers above may be reported. The user approved the B3 report at 19:03 UTC. Reference: D26, D37, D39, D49, D51, D52, plan §2, §6, §8 and §9, `03-tuning-study.md` §6–§9, `data/tuning/tasks/B3.md`, `data/tuning/handoffs/B3.md`, `data/tuning/runs/`.*
*[Addition, 2 December 2026 (thread "Run B4 robustness test", recording the independent check's observation; `handoffs/B3-check.md`): item 7's phrase "the risk-blind weights improve the score only by placing more exposed decoys" is read as D51 item 12's label "improves, with more exposure": the data show the improvement together with more exposure, and do not show that one causes the other. The results document uses the label. No number changes. The heading's and the status line's "awaiting the independent check" were updated when the check passed; the rest of the text above is unchanged.]*
*[Addition, 2 December 2026 (thread "Challenge and re-verify all tuning results", which produced none of B3; `data/tuning/handoffs/X-challenge.md`): every number in items 1–6 was recomputed with separate code, and every saved per-network file of the tuning, the test and the testbed check was reproduced exactly by the frozen code in a scratch folder (nothing written into `runs/`); all agree except one rounding slip. Item 4: coverage-only's mean exposure on the test networks is 0.437 (0.43748), not 0.438; it was rounded twice. No verdict, count or claim changes. Two readings for the thesis, made by the challenge after the results (post hoc): tests that weigh the size of each D agree with item 3's "no difference detected" (Wilcoxon signed-rank p = 0.84; a sign-flip test on the mean p = 0.90; the 95% t-interval for the mean D is [−0.013, 0.015]), and in B3 the declared sign test was the most favourable to the chosen weights, whose wins were smaller than their losses; item 6's 0 of 133 counts only hard-No disagreements, since Mostly No passes Filter 1, and its 95% upper bound is 2.7%. The text above is unchanged.]*

**D54 — The tuning study's Stage 2 (batch B4): the robustness run on route-rule paths. The B3 choice (1, 2, 1, 1, 0.5) against the defaults on the 40 test networks, with the written paths replaced by paths drawn by the route rule in code: "no difference detected" (15 better, 15 equal, 10 worse, p = 0.424). A pre-declared descriptive analysis, frozen before the run. 2 December 2026. Independently checked: passed (2 December 2026).**

**0. Status.** Written by Claude (thread "Run B4 robustness test") under `data/tuning/tasks/B4.md`, plan v1.1, D51 (item 11 (k), (p); item 12) and D52 (item 4, Stage 2), on 2 December 2026. The numbers are copied from `runs/stage2/results.json` and `analysis/B4-analysis.json`, except where an item says it was counted by this thread after the result; nothing here is a finding until the independent check (plan §5; `tasks/B4.md` §7) passes. Timing: the user approved the B3 report and its suggestion of B4 (19:03 UTC) and then asked for B4 to run at once, not after Thursday's weekly reset (19:19 UTC), with deeper analysis and safe checkpoints (19:20 UTC).

**1. What Stage 2 is, plainly.** In B3 every attack path was written from the incident catalogue. Stage 2 asks whether B3's answer depends on that. On the same 40 test networks (41–80), it uses instead the paths drawn by the route rule of `03-tuning-study.md` §10: loop-free routes from an entry machine (firewall, jump host, workstation) to a PLC, RTU or historian, at most one hop longer than the shortest, on the connections taken without direction and without the Attacker node, drawn with `random.Random(52000 + k)`, as many as the network's written paths. They were generated and frozen in B2b (`stage2.jsonl` `e9b3c7fa…6c56`, `5d7914c`) and never read before this run. The candidates are the path rule on these paths ((p), A); no laptop scoring or validation applies to them. Greedy places decoys at the default and the chosen weights (B3's `choice.json`, unchanged) at budgets 1–4 and is scored as in B3. Stage 2 is a robustness stage: B3's primary answer (D53) stays the study's answer.

**2. What ran.** On branch `tuning-study`, Python 3.14.6 from `requirements.lock`, the testbed database built by `scripts/setup.py` with the 10 confirmed cards restored.
- *Start checks* (`tasks/B4.md` §2), all passed before anything was written: `tuning_freeze.py check` (123 files, and Phase D's manifest); `tuning_run.py check`; `tuning_candidates.py check`; `tuning_validate.py check` (385); the `SHA256SUMS` of `review/validation/` (5), `review/laptop/` (160), `review/packets/` (80), `networks/` (1); `tuning_study_selftest.py` 65 of 65 and `tuning_selftest.py` 61 of 61, logs unchanged; no `runs/stage2/`; `main` at `c8a402a`.
- *The freeze addition* (stage "B4 opening"): `runs/tune-L/choice.json` (`4330dd61…cd48`) and `scripts/tuning_b4_analysis.py` (`bba7b6ec…f5`), the pre-declared analysis of `tasks/B4.md` §5, self-tested beforehand on self-test networks 90101–90140 only. 125 files; manifest SHA-256 from then on `7454b784…3322`; `plan.json` `853e04f5…b58a`; both checks pass. Opening commit `ecd90db`, pushed.
- *Stages, each run once by one command that exited 0:* `tuning_run.py stage2 --batch B4`, 19:27:12–19:27:14 UTC, 40 of 40, at `ecd90db`, dirty false, inputs `networks.jsonl` `690cb6c1…4846`, `candidates.csv` `48a18978…41d3` (hashed only; Stage 2 does not read it), `stage2.jsonl` `e9b3c7fa…6c56`, `choice_sha256` `4330dd61…cd48`; committed in `1b617df`. Then `stage2-verdict --batch B4`; `results.json` `d6b3e81f…d9ab`, committed in `1c3656b`. Then `tuning_b4_analysis.py --batch B4`; `B4-analysis.json` `9e303760…4e92`, committed in `ffee0df`. The runner refused nothing. `--cut60` was not used.

**3. The Stage 2 verdict** (D51 item 12; `runs/stage2/results.json`). D = score(chosen) − score(default) on the route-rule paths:
- **No difference detected.** Better 15, equal 15 (|D| ≤ 10⁻⁹), worse 10; 25 untied, of which 18 one way were needed; two-sided exact sign test p = 0.4244.
- Mean D 0.0021; median D 0, with the seed-free 95% interval [0, 0.0119] (order statistics 14 and 27, coverage 0.962). Losses under 0.01: 1.
- Mean exposure: chosen 0.3525, default 0.3470; the chosen weights more exposed on 9 networks, less on 3 (the exposure condition does not enter "no difference detected").
- The fixed hold-out form gives the same verdict and counts (15/15/10), and equal held-out catches in every cell: as in B3, greedy never places a decoy off its training paths (D53 item 2).
- The analysis re-derived the primary from the 40 per-network files and it equals the runner's.

**4. The pre-declared analysis** (`analysis/B4-analysis.json`; `tasks/B4.md` §5; descriptive, no tests).
- *A1, how different the paths are.* 282 route-rule paths against 282 written ones; mean length 3.59 machines against 2.90; 26 two-step paths. Candidates: 9.93 per network on average against L's 8.40; L lies inside Stage 2's set on 23 of 40 networks; 86 machines are candidates only under Stage 2, 25 only under L; mean Jaccard overlap 0.745. Only 21 of the 282 route-rule paths equal a written path. 152 of them (54%) take at least one hop against a recorded connection's direction (178 hops), since the rule ignores direction (the simulation's routes do the same); 25 pass a backup switch. First steps: workstation 100, firewall 78, jump host 104 (written: 96, 68, 118). Targets: PLC 138, historian 92, RTU 52; the written paths also end at HMIs (50) and workstations (15), which the rule never targets. No shortfall.
- *A3, per measure and budget* (chosen against default; higher / equal / lower): held-out paths caught B1 9/28/3, B2 6/30/4, B3 9/29/2, B4 8/30/2; simulated detection B1 0/36/4, B2 0/32/8, B3 3/32/5, B4 4/29/7; earliness B1 1/36/3, B2 5/32/3, B3 6/32/2, B4 7/29/4; exposure B3 8/32/0, B4 9/29/2; decoys equal at B1–B2, one network more at B3, four more and two fewer at B4.
- *A4, placements.* Greedy stops early at B = 3 on 19 networks (default) and 18 (chosen), at B = 4 on 36 and 35 of 40 (B3: 4 and 26 at the default). With every path known, the chosen weights place exactly the default's decoys on 36, 32, 31 and 28 networks at B = 1–4, and at every budget on 28 networks.
- *A5, what drives D.* Averaged over budgets: held-out catches 0.6754 chosen against 0.6621 default (higher on 15 networks, lower on 5); earliness 0.4008 against 0.3919 (9 higher, 3 lower); simulated detection 0.5294 against 0.5454 (3 higher, 9 lower). The same trade as B3 (D53 item 4): the chosen weights catch more held-out paths, and earlier, and detect less in the simulation; the two roughly cancel.
- *A6, against B3 on the same networks.* The sign of D agrees on 12 of 40 networks (B3 better and Stage 2 worse on 7; B3 worse and Stage 2 better on 7; both better 4, both worse 3, both equal 5); Spearman's correlation of D −0.24, Pearson's −0.16. Mean D 0.0009 (B3) and 0.0021 (Stage 2). The default's mean score is 0.5493 under the written paths and 0.5331 under Stage 2's (higher under Stage 2 on 17 networks, lower on 23; Pearson 0.32). Greedy at the default weights places the same decoys under both kinds of path on only 9, 4, 2 and 1 networks at B = 1–4: the paths, not the graph alone, decide where decoys go.
- *A7, where the decoys sit* (with every path known, B = 1–4 summed): Stage 2, default 283 of 326 on entry machines (87%), 20 on targets, 44 on exposed devices; chosen 309 of 329 (94%), 4 on targets, 41 exposed. B3, default 295 of 366 (81%), 18 on targets, 92 exposed; chosen 347 of 374 (93%), 7 on targets, 65 exposed. Doubling earliness's weight (β = 2) moves decoys to the first step of the paths, in both stages.

**5. Expectations stated before the run** (`tasks/B4.md` §5, committed in `ecd90db` before the Stage 2 session), against what happened:
1. The primary outcome is "no difference detected" (likely): **as expected.**
2. Stage 2's candidate sets are larger than L on average (likely): **as expected** (9.93 against 8.40).
3. Some route-rule paths run against a recorded connection's direction (likely): **as expected**, and more than "some": 152 of 282.
4. Greedy puts most decoys on entry machines under Stage 2, and the chosen weights at least as large a share (likely): **as expected** (87% and 94%).
5. Greedy stops early at B = 4 on many networks (likely): **as expected** (36 and 35 of 40).
6. Whether a network's D keeps its sign between B3 and Stage 2 (open): **mostly not** (12 of 40, A6).

**6. Counted by this thread after the result** (post hoc, not pre-declared; descriptive; no test; changes no verdict).
- *Chance level for A6:* from the two stages' own counts (B3 20/9/11, Stage 2 15/15/10), independent signs would agree on 13.6 networks on average; 12 is at that level. The per-network effect of the chosen weights does not carry from one source of paths to the other.
- *Where D comes from.* On networks where the chosen weights place exactly the default's decoys at every budget, D comes only from the leave-one-path-out folds, since detection and earliness are computed on the full placement. Stage 2: on those 28 networks, 10 better, 15 equal, 3 worse; on the other 12, where the placement really changes, 5 better and 7 worse. B3, counted the same way from `runs/test-L/networks/`: 24 networks with identical placements (14 better, 9 equal, 1 worse) and 16 with changed ones (6 better, 10 worse). In both stages, most of the chosen weights' wins come from how greedy behaves on the folds with one path hidden, and where the real placement changes it more often loses than wins.
- *The largest loss* (network 63, D = −0.143) is all in the folds: both weightings place the historian (machine 5, the target of 5 of 7 route-rule paths) at B = 1 with every path known, but with one path hidden, the chosen weights' fold placements catch 1 of 7 held-out paths at B = 1 where the default's catch 6 of 7 (fold placements are not saved, so which machines they took is not recorded; the earliness weight is the likely cause, unconfirmed).

**7. The reading fixed before the run** (`tasks/B4.md` §5): "no difference detected" means B3's conclusion, that the default weights stand, also holds when the paths are drawn by the route rule instead of written from the incident catalogue. Item 6 adds, as description only, that the small per-network differences between the two weightings do not persist across path sources.

**8. What the thesis may claim** (D51 item 17, unchanged): only about networks from this generator's rule and these two path sources; never that the weights suit a real plant; Phase D's results (D41, D44) stay the pre-registered answer; Stage 2 supports B3's answer and does not replace it. Item 6 is post hoc and is presented as such.

**9. Limits** (D51 item 18, with Stage 2's own): the route rule ignores the direction of connections, so 152 of the 282 paths contain a hop an attacker could not take as the connection is recorded (the simulation's routes ignore direction too); its targets are PLCs, RTUs and historians only; its candidates are every machine on its paths, with no laptop scoring or validation ((p)); only greedy at the default and chosen weights runs on it (D52), so the risk-blind weights, the variant and the comparators have no Stage 2 result; one run, nothing re-run.

*Status: written by the B4 thread on 2 December 2026; independently checked the same day by the thread "Independently check B4 results", which did not produce B4: all ten items of `tasks/B4.md` §7 pass (`data/tuning/handoffs/B4-check.md`), so the numbers above may be reported. Reference: D26, D37, D49, D51 items 11, 12 and 16–18, D52 item 4, D53, plan §2 (k), (p), §6, §8 and §9, `03-tuning-study.md` §9–§10, `data/tuning/tasks/B4.md`, `data/tuning/handoffs/B4.md`, `data/tuning/runs/stage2/`, `data/tuning/analysis/B4-analysis.json`.*
*[Addition, 2 December 2026 (thread "Independently check B4 results"; `handoffs/B4-check.md`): two wording notes from the check; no number changes. (1) Item 4, A1: the written paths' HMIs (50) and workstations (15) are their declared targets (the paths' `target` field), not their last steps (by last step, 86 end at an HMI and 44 at a workstation; 65 of the 282 written paths declare a target that is not their last step); read "also end at" as "also target". (2) Item 4, A6: Spearman's −0.24 ranks D values within 10⁻⁹ of each other as tied, as the frozen analysis does; with exact floating-point ties it is −0.25. The reading is unchanged. The heading's and the status line's "awaiting the independent check" were updated when the check passed; the rest of the text above is unchanged.]*

*[Addition, 2 December 2026 (thread "Write tuning study results document"; the user's message of 19:57 UTC, 01:27 IST on 3 December, agreeing to the coordinator's two recommendations: start the results document now, and include the after-the-fact observations, clearly labelled). The results document, `docs/03-tuning-study-results.md` (RP milestone 11), reports D53 and D54 as checked. Its §8 adds post-hoc descriptive counts, made from the saved run files after both checks passed, by `scripts/tuning_posthoc.py` into `data/tuning/analysis/posthoc-counts.json` (`285dc4d`; SHA-256 `42576188…1282`). The script reads only `runs/test-L/networks/`, `runs/stage2/networks/` and `networks.jsonl`, imports nothing from `src/` or the runner, and runs no stage; it is not in the study's manifest, since no run reads it. What it counts, each labelled post hoc, with no test: on the 40 test networks under the written paths, undirected centrality's network score is higher than greedy's at the default weights on 38 (median gap 0.080), and at B = 1 and 2, where both place the same number of decoys at about the same exposure, on 27 and 32; greedy at the default weights is higher than random's expectation on 32; item 6's split and sign agreement, recounted equal; and the exact power of item 12's sign test at the untied counts that occurred (about 0.5 at a true 70% win share). The headline counts equal a separate count by the B4 check thread. No verdict, expectation, claim or limit of D53 or this entry changes; D51 item 17 governs what the thesis may claim, and the document says so. The text above is unchanged.]*
*[Addition, 2 December 2026 (thread "Challenge and re-verify all tuning results", which produced none of B4; `data/tuning/handoffs/X-challenge.md`): every number in items 2–6 was recomputed with separate code, and all 40 Stage 2 results and all 40 Stage 2 path sets were reproduced exactly by the frozen code in a scratch folder (nothing written into `runs/`); all agree. Item 5's expectations (`tasks/B4.md` §5) were written after B3's results were known, though before Stage 2 ran, so their "as expected" is weaker support than D51 item 16's, which were written before any run. Item 6's split where the placement changes (over both stages 11 better, 17 worse) is within chance: a sign test on it, for description only, gives p = 0.34, and the 28 cases are 22 distinct networks, 6 of which changed in both stages. Post hoc, by the challenge: Wilcoxon signed-rank p = 0.39 and a sign-flip test on the mean p = 0.72 agree with item 3. No verdict, number or claim changes. The text above is unchanged.]*

**D55 — Plant data input: a folder of CSV sheets that a plant fills in, which a script checks and builds into a database in the existing schema, with a declared default for every value that needs judgement. Written before any input code, on branch `plant-input`. Status: proposed; the user approves it at the Day 1 stop. 10 December 2026.**

**1. Why.** After the tuning study was merged (9cb73fa), the user asked what a company owner must give the model, and then for the input step to be built within one week (thread "Build plant-data input for companies", 10 December 2026; the user chose a new branch from `main` on the decision card at 17:30 UTC). Until now every input was typed by hand into `data/seed.sql` for the testbed: `src/api/main.py` has no input endpoint, the screens have no import, and `scripts/setup.py` never changes an existing database.

**2. What.** `docs/04-plant-data-input.md` is the specification. In short:
- Seven sheets: zones (with a zone kind and optional FR1–FR7), conduits, assets, connections (with `Outside` and an `outside` exposure mark), plant facts, asset profiles and attack paths. Budget and weights stay per run in the Dashboard.
- The importer adds the Attacker node, Purdue levels, SL-T and process-share defaults, exposure, Filter 2 detectability by the rubric's rule, the candidate cards, generated paths and profile drafts, and records every default in a build report.
- It refuses what Phase D's loaders refuse (a cross-zone connection with no conduit; a path of fewer than two steps or whose target is not on it), and the schema's own constraints.
- It writes a new database in the plant's folder, never the testbed's.

**3. Grounding in earlier decisions.**
- SL-T and process-share defaults are D33 (A37)'s declarations for the testbed. For a real plant they are placeholders, and the specification says so.
- Detectability: `02-detectability-rubric.md` §2 with D33 (A43): G1-B's anchors by type and G2-B's exposure rule. The rule gives all ten seeded scores exactly and equals `03-tuning-study.md` §2.3's table (checked 10 December 2026).
- Paths: the frozen route code and the catalogue's 12 routes (D51 items 5–6; D52's technique table), without R06 (the user's decision of 30 November 2026). Profile drafts: plan §2 (j1)'s templates. Conduits: D33 (A38). Path checks: D33 (A36 and Early's endpoint). Moves along recorded connections: D30, a warning only, as `formal-problem-definition.md` §3 does not require it.
- Every card starts with `blind_first` = 0: D26's blind cards measure the AI on the testbed and are not plant data.

**4. Found while writing: four places where today's code assumes the testbed's database.**
- (a) The frozen `compute_criticality` reads conduits from the testbed database's path (B2a's note). On a plant whose zones have other names, every ConduitSL would silently be 0.
- (b) The API serves one fixed database. (c) `scripts/review_io.py` reads one fixed database and exports by default into the frozen `data/review/plausibility_review.csv`. (d) The explanation reads criticality through `compute_criticality`.
- The specification (§7) closes all four in code that is in neither manifest: a `plant_criticality` checked equal to `compute_criticality` on the testbed, an `IDECOP_DB` setting, a `--db` option with a refusal to export a plant's review under `data/review/`, and explanations refused on a plant database.

**5. What does not change.** No file in either freeze manifest, including `data/schema.sql` and `data/seed.sql`; nothing under `data/review/`; no objective, optimiser or filter rule; Phase D's and the tuning study's results, and nothing is re-run.

**6. Proposed items.** The seven of the specification's §10: CSV sheets; the type list with `Other` as map-only; the defaults; detectability by rule with a per-asset override; generated paths capped at 30 with the seed 20261210; the two demonstrations, the second with the user's own Screen 3 review; the four gap fixes. Nothing is built on them before the user decides.

**7. What the thesis may claim.** The input step is shown by a round trip on the testbed and by one generated network from start to finish. It has not been used on a real plant, and its defaults are the testbed's declarations, not measurements of any plant.
*[Addition, 10 December 2026 (same thread): **decided**. On the approval card (17:43 UTC) the user chose "approve, with changes"; the change, asked for at 17:51 UTC, is that besides the CSV import the plant can be entered and edited in the application, on an interactive graph. Of the four versions offered, the user chose (17:53 UTC) the CSV import with a minimal editor: a fourth screen, Plant input, that draws the plant as zone bands in plain SVG and edits the same sheets through the API with the same checks (specification §12). It was chosen over a version trimmed to seven days, the CSV import alone, and a full drag-and-drop dashboard. The plan grows from seven days to eight, ending Friday 18 December. Writing §12 found a fifth testbed-only place, the Dashboard's fixed node positions (`src/frontend/src/Dashboard.jsx:18`), closed by a shared graph component that keeps the testbed's picture (§7 (e)). The screen edits only the fields the model reads, so the project stays clear of the brief's "generic OT asset inventory" and "generic network visualization tool" (`01-original-brief.md` §4). The user resumed the work at 17:59 UTC. Items 1–7 of §10 are approved as proposed. The text above is unchanged.]*
*[Addition, 10 December 2026 (same thread): **built**, on `plant-input` (0efcd58, 5944e93, b1c6b2c, 067eef4, 551f0f1 and the documents' commit). Days 2–8 of §11 were done on 10 December, ahead of the plan. Verified in the cloud container: the testbed round trip (§8 item 1); `data/plants/example-90001/` entered and built through the screen (26 paths, 17 defaults, no error or warning); `scripts/plant_input_selftest.py`, 81 checks, all pass, including the frozen round-robin's choices reproduced on all 80 study networks; `scripts/plant_input_browser_check.cjs`, 20 checks, all pass; `explain_selftest.py` (40) and `screen2_selftest.py` (41) still pass; both freeze checks unchanged. **Still to do:** the user's Screen 3 review of the example's 13 cards and the Dashboard run at budgets 1–4 (§8 item 2). Three refinements were made while building; none changes an approved item's purpose, and each is written into the specification: (1) **exposure counts only past the DMZ** (§3.4, §4.5): an `outside` mark on a DMZ asset has no effect and draws a warning, because a DMZ asset already takes the DMZ's exposure, and marking the jump host and historian had made the drafts of the OT Firewall's profile differ from the seed; with this rule all ten testbed drafts equal the seed. (2) **Explanations are refused only when the served database's conduit levels differ from the testbed's** (§7 (d)), not on every plant database: that is exactly when the frozen `compute_criticality` would give a wrong ConduitSL. (3) **A profile still word for word its draft is listed in the build report, not warned** (§4.8, §5): on the testbed every profile equals its draft by construction, so a warning would fire on correct data. §5's lists now match the code, which checks a few more things than first written (for example an empty assets or connections sheet, a reserved `Attacker` name, a step with no tactic). The documents brought up to date: `04-deployment-requirements.md` §1 (conduits, operating profile, detectability, the unused weight, and how a site gives the data now), `02-prototype-architecture.md` (module, endpoints, Screen 4), `README.md`, `04-setup-guide.md` §9, `data/plants/README.md` (the operator's guide), `05-thesis-structure.md` (§4.11) and a thesis draft, `05-thesis-plant-input.md`.]*
*[Addition, 10 December 2026 (review thread, at the user's request of 18:30 UTC): **independently reviewed and fixed** before the user's review. A thread that did not build the input re-analysed every change against the specification and this entry, recorded 23 findings before changing anything (`docs/04-plant-input-review.md`, d2efbdb: 1 high, 6 medium, 14 low, 2 info), then fixed them together. The high one: renaming a zone on the screen to a name in use merged the two zones (names now change when the field is left, and only to a free name). Among the medium ones: the frozen profile templates fail on plants with more than three workstations or PLCs or with no jump host, which left every draft blank, so the drafts now come from a plant-specific copy (`src/plant_input/profiles.py`) that the self-test shows equal to the frozen templates on the testbed and all 80 study networks, and that leaves blank only a field whose template names a machine the asset lacks; an `Other` asset given a detectability value had become a decoy candidate, against §3.3 and §9, and the value is now ignored with a warning; a new plant had no Attacker node to connect from; a refused build on the screen did not say why; unsaved edits were dropped without warning; and no screen but the Dashboard said which database it used, which a restart of the API silently resets, so every screen now names it. No approved item changes. One wording of the specification is made exact (§4.9 and §5 on `other` zones now agree with §4.6, which the code always followed). Verified in the cloud container: self-test 96 of 96, browser check 28 of 28, `explain_selftest.py` (40) and `screen2_selftest.py` (41) pass, both freeze checks unchanged, no protected file differs from `main`; the example plant's numbers are unchanged. **Still to do**, as before: the user's Screen 3 review of the example and the Dashboard run at budgets 1–4.]*
*[Addition, 11 December 2026 (review thread, at the user's request of 17:39 UTC): **plain wording**. After building example-90001 and pressing Run, the user found the screens' wording hard to follow and the refusal replacing the whole Dashboard. The screens now word the backend's refusals for a person ("No decoy locations are confirmed yet", what to do, and a button to the Plausibility Review), keep the Dashboard on screen when Run is refused, and keep the backend's own text, with its D26 and specification references, under Details; the build result and the profile-draft notes are plain sentences, and the top bar follows a switch made on the Plant input screen at once (`04-plant-data-input.md` §12). Then (18:00 UTC) the switch is called loading everywhere (**Load this plant**, **Load demo plant (testbed)**, "Loaded: …"), the testbed is named as the built-in demo plant with a tooltip, and Screen 3 says "AI suggestion" or that a card needs the reviewer's own answers and a reason, with the route A/B terms in a tooltip. Nothing D26 governs changed: the API's statuses and texts are the same, the blind cards, reasons and no-fallback safeguards are untouched, and the gate still refuses an empty or unreviewed L. Self-test 96, browser check 35, both freeze checks pass.]*
*[Addition, 11 December 2026 (thread "Design AI suggestions with model profiles"): AI suggestions for plants, which this entry left to the testbed, are decided in D56.]*

**D56 — AI suggestions for every plant, from a Generate button on Screen 3, through model profiles the user adds, edits, deletes and switches. One OpenAI-compatible adapter reaches local, free and paid model servers; the frozen prompt, parse, rule code and retry are reused unchanged. The Colab route is not used for plants. Decided by the user on 11 December 2026, before any of its code.**

**1. Why.** D55 built plant input, but AI suggestions existed only for the testbed: they were made once on Colab with Qwen3-14B (D12, D26) and copied in by `scripts/import_plausibility_scores.py`, which has no `--db` option (D55's addition of 11 December). The user asked (thread "Design AI suggestions with model profiles", 18:10 UTC) for a Generate button in the browser that makes suggestions for whatever plant is loaded, saves them and can be pressed again; for model profiles that can point at a paid API, a free API or a local model, the user's choice; and for Screen 3 to show the active profile and which profile, model and time made each card's suggestion. The proposal is `04-ai-suggestions-proposal.md` (53884ad, revised beeca0d and fefe11e).

**2. The user's choices.** At 18:47 UTC the user dropped the Colab route ("colab was temporary"). At 19:06 UTC the user ruled that cloud models are fine on dummy data, with a written caution for real plants. At 19:20 UTC, on the approval card, the user chose "Build as recommended", which settles the proposal's §11:
- (1) the design as proposed (§0–§7);
- (2) the first model: `openai/gpt-oss-120b` on Groq's free tier, with the same model on Cerebras as the backup (§5; sources #1118–#1135);
- (3) keys by name only, looked up in the environment and then in a secrets file outside the repository (`~/.idecop/secrets.env`), with a write-only box on the AI profiles screen; no endpoint returns a key;
- (4) cloud profiles: no prompt on dummy data (plants whose folder name starts with `example-`); a warning tick each run on any other plant, recorded with the run; `IDECOP_AI_ONPREM_ONLY=1` refuses every profile that is not on-premises; the caution of the proposal's §8.1 in the operator's guide, the setup guide, `04-deployment-requirements.md` §6 and the AI profiles screen;
- (5) the testbed keeps its Qwen3-14B suggestions, and Generate is refused on the testbed database;
- (6) example-90001 is reviewed by hand first and Generate pressed after, so the AI's answers appear beside the reviewer's on all 13 cards; *[D57: not met. Generate ran first on that plant (run 2, 12 December 2026), so the comparison is no longer possible there.]*
- (7) profiles cover suggestions only; the explanation layer keeps its declared model (D42, D43).

**3. What it changes.**
- *D12 and `02-ai-role.md` §1 and §7.* For plants the assist is no longer "a disconnected one-time batch step, not part of the live system": the running system calls it on demand, with any profile. It still never touches a placement. It writes only the AI columns and its own history, and only a person's confirmation changes L. The testbed's record (Colab, Qwen3-14B) is unchanged.
- *D13.* Suggestions for plants are written through `/api`, which fits D13 better than the notebook import did; the import stays as the testbed's record.
- *D6 and the brief's §8.* Kept: a paid service is an option, never a dependency, and the recommended model is open-weight.
- *`04-deployment-requirements.md` §6.* Kept as the deployment rule, now enforceable by `IDECOP_AI_ONPREM_ONLY`; the prototype allows a cloud profile by the user's choice.
- *D55.* The Colab route plus an `--db` import, offered for plants, is replaced by this one. Plants still have no blind cards.

**4. What does not change.** D26's safeguards: no unconfirmed suggestion reaches the optimiser; a suggestion already on a confirmed card is never changed; the reason rules; the blind cards. D30's context hash, reused per card per run. No file in either freeze manifest, including `data/schema.sql` (the history tables are defined in the new module and created in a plant's database only when it first uses Generate), `src/plausibility/` (imported, never edited), `src/explain/ollama.py` and `requirements.lock` (the adapter uses the standard library). Nothing under `data/review/`. Phase D's and the tuning study's results; nothing is re-run.

**5. What the thesis may claim.** The assist works with any model reachable through an OpenAI-compatible server, under the same prompt and checks. The testbed's agreement figures are Qwen3-14B's only (D31). Another model's answers on an example plant are a demonstration outside the study, reported with their run record. A new run is a record of what was asked and answered; it is not guaranteed to repeat, because a cloud model can change behind its name.

*[Addition, 11 December 2026 (thread "Design AI suggestions with model profiles"): built the same evening on `plant-input` as decided (edf5e13 backend, b1872c1 screens, then the documents). `docs/04-ai-suggestions-proposal.md` §13 lists six small departures from the proposal's text, none of which changes a choice above: export is a POST; run exports are ignored by git, an example plant's too (commit one with `git add -f` if wanted); a rebuild is refused while a run is going; a card names a source only while it shows a suggestion; a lasting rate limit is worded plainly and the run goes on; the button reads "Generate fresh suggestions" after a first run. Checks: AI self-test 84/84 and browser check 22/22 against a stand-in model server; plant-input 96/96 and 35/35, explanations 40/40, Screen 2 41/41; both freeze checks pass, so no frozen file changed. Not yet tried against a real model service: that is the user's run with a Groq key.]*

*[Addition, 11 December 2026 (thread "Review AI suggestions build"): the independent review the plan asks for (proposal §12) recorded 22 findings before any fix (2baee01; `docs/04-ai-suggestions-review.md`: 2 medium, 16 low, 4 info) and the fix commit that follows fixed all 18 that needed code. No choice of item 2 changes; two readings are made explicit for the user to confirm or reverse. (a) Item 4's "on-premises": this computer's addresses, a profile marked on-premises whose host is a private address (the LAN case of proposal §2), or a host the deployment lists in `IDECOP_AI_ONPREM_HOSTS` where the backend starts; a cloud host marked on-premises on the screen still counts as off-site, needs the tick and is refused under `IDECOP_AI_ONPREM_ONLY` (finding A2). (b) Proposal §7's rule 4 ("an open card the run could not score is left with no suggestion") applies to a card the model was asked about; the card where a run stops on a profile error (a refused key, an unknown model) keeps what it had, like the cards the run never reached (finding A4). Also: the backend now answers only requests addressed to this computer and changes only from the app's own page (finding A1, for every endpoint); a card is not confirmed against a suggestion a run changed after the screen loaded it (A14). D26 held in every probe. Checks: AI self-test 113/113, AI browser check 25/25, plant-input 96/96 and 35/35, explanations 40/40, Screen 2 41/41; both freeze checks pass.]*

*[Addition, 12 December 2026 (thread "Review AI suggestions build"): the user confirmed both readings above, answering the coordinator's question "yes to both (a) and (b)?" with "i agree and approve continue" (09:18 UTC). (a) "On-premises" is this computer, a private address marked by hand, or a host in `IDECOP_AI_ONPREM_HOSTS`; (b) the card where a run stops on a profile error keeps its earlier suggestion. Both are now decided, not readings. The user also stated the position on model choice (09:12 UTC): on-premises models need hardware the user does not have, which is why the build offers several model APIs; a large plant owner can arrange the hardware, because the tool runs only when decoys are deployed and after network changes, so which LLM to use is the plant owner's decision. That position is added to the real-plant caution (`data/plants/README.md`, proposal §8.1, `04-deployment-requirements.md` §6, the AI profiles screen).]*

*[Addition, 12 December 2026 (thread "Design AI suggestions with model profiles"): the user reported (09:32 UTC) that **Make active** did not check whether the model works, which was true. Make active now runs the profile's Test first and refuses a profile that fails it, unless the user presses **Make active anyway**; Test now also has the model answer one sample card from the demo plant (public data from the committed seed, not a loaded plant's) through the frozen `run()`; each profile's last test is kept and shown, on Screen 3 too. No choice of item 2 changes: the active profile is still the user's choice, and the frozen prompt, parse and rules are reused unchanged (`docs/04-ai-suggestions-proposal.md` §13). The user also said that key, secrets and plant-data security will be looked at later, once a plant is fully working.]*

*[Addition to D55, 12 December 2026 (thread "Design AI suggestions with model profiles"): at the user's request ("add gui to show or extract all or selected files in their respective location"), the Plant input screen gains a **Files** tab: every file in the plant's folder by kind, with its place on disk; download of one, some or all (several as one zip); **Show in folder**, which opens the computer's file window; and the plant's AI runs written to `ai-runs/`, all or the ones ticked. It reads only inside the plant's own folder (a file is served only if the folder's listing has it) and deletes or changes nothing, so no choice of D55 or D56 changes (`docs/04-plant-data-input.md` §12).]*

**D57 — On a plant, a card that shows an AI suggestion may be accepted from the AI, one card at a time: it is confirmed with the AI's four answers and the AI's reasoning as its reason, and is recorded and shown everywhere as accepted from the AI, not checked by an expert. The user's choice, 12 December 2026, 12:02 UTC.**

**1. Why.** After pressing Generate on example-90001 (run 2, Qwen3 4B on the user's laptop through Ollama, 12 December, about 11:01 UTC), the user wrote (11:53 UTC): "despite having ai i still needs to answer queries. i am not the expert who can answer, so how can i justify? … why does it require to give reason and etc answers?" D26's reason rule (item 6) asks the reviewer to write a reason on every boundary answer, after any change to the AI's answer, and, on an asset on several paths, with each path's Interaction level (item 4). It assumes the reviewer is an expert. On the example plant the reviewer is not, so a reason written to satisfy the rule would be a reason in name only. The coordinator put the question to the user on a decision card, and the user chose **"Add Accept AI answer"** (12:02 UTC).

**2. The rule.**
- **Accept AI answer**, a button on each open card that shows a suggestion, confirms that card with the AI's four answers. The same frozen rules apply (`src/plausibility`: the sequential and path rules, and the combination rule). The reason rule is met by the AI's own reasoning, which is kept as the card's reason. It names each path's level by construction, because the frozen `derive()` refuses an answer without an entry for every path.
- **One card at a time.** There is no bulk form, in the API or on the screen.
- **Recorded distinctly.** A table in the plant's database (`ai_acceptances`, defined in `src/ai_suggest/store.py`, because `data/schema.sql` is frozen) records the card, the run, profile and model behind the suggestion, and the time. The stored reason begins "Accepted from the AI, not checked by an expert." and names the same.
- **Shown everywhere.** The card shows **Accepted from AI** and **Not checked by an expert**. The review screen's count says how many cards were accepted. After a run, the Dashboard says which decoy locations on the shortlist, and which of those placed, were accepted from the AI. A plant's `review.csv` has `accepted_from_ai` and `accepted_at`, and its restore re-creates the record only for a card whose answers and reason are the AI's. A run's export names each card accepted from it. A rebuild keeps the record on an unchanged card, as it keeps the answers.
- **Changing an answer still needs the reviewer's own reason, as before.** The button is off once an answer is changed or a reason written. Confirming an accepted card with the reviewer's own reason makes it the reviewer's: the record is removed. A reason that carries the AI-acceptance words is refused on Confirm, so a reviewer's confirmation cannot hold the AI's text.
- **Not offered** on the demo plant (the testbed), whose review is the thesis's record (D26, D30, D31); on a blind card; on a confirmed card; on a card with no suggestion; or where a reason is needed and the AI gave no reasoning.

**3. What it changes.**
- *D26 item 6, for plants only.* A written reason is still required in the same cases. On an accepted card it is the AI's, and the card says so. "No fallback to the AI's answer" stands: nothing is filled from the AI unless the reviewer presses the button on that card.
- *D56 item 2 (6).* Hand review first is no longer possible on example-90001, because Generate ran first there. The planned comparison with a hand review is dropped for that plant.
- *D56 item 4.* "Only a person's confirmation changes L" now includes a person's acceptance of the AI's answer. The marking keeps the two apart.
- *The real-plant caution* (`data/plants/README.md`, item 6): a card accepted from the AI was not checked by anyone who knows the plant, and on a real plant it should be checked before decoys are deployed.

**4. What does not change.** The testbed and everything recorded on it: its review, blind cards and agreement measure, `data/review/` (the testbed's export keeps its columns, and a re-export is byte for byte the frozen file), Phase D's and the tuning study's results. No frozen file. The rules' code in `src/plausibility` is used unchanged. The optimiser, which reads confirmed cards as before.

**5. What the thesis may claim.** A card accepted from the AI is the model's judgement, not a validated one, and is reported apart from cards a reviewer confirmed. On the example plant, the review shows the pipeline from plant data to placement working end to end. It does not measure the AI's accuracy, because no answers independent of the AI exist there. The assist's one unanchored measure stays the testbed's blind cards (D26, D31). Run 2's answers are recorded as a demonstration: of 52, 32 Yes, 19 Mostly Yes and one Mostly No, so all 13 cards would pass Filter 1. The thesis figure should come from the recommended `gpt-oss-120b` (D56 item 2 (2)).

*[Built 12 December 2026 (thread "Design AI suggestions with model profiles"): `POST /candidates/{asset_id}/accept-ai`, Screen 3's button and marks, the Dashboard's note, `review_io.py`'s plant columns, the run export's `accepted_from_ai_at`. Checks: AI self-test 154/154 (18 new), AI browser check 42/42 (6 new); plant-input 96/96 and 35/35, explanations 40/40, Screen 2 41/41; both freeze checks pass.]*
