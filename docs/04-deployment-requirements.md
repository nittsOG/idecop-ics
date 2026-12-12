# Deployment Requirements — What an Industrial Site Would Need

What it would actually take for a real plant to use iDECOP-ICS. Written for the Limitations and Future Work chapter, and as the prepared answer to "could this be used in industry?"

**Framing, stated first.** iDECOP-ICS is a research prototype validated on a synthetic testbed. This document is not a claim that it is deployable today; it is an inventory of what deployment would require. Several items below are open engineering problems, not configuration steps, and they are marked as such. Being able to enumerate them precisely is a stronger position than claiming the gap is small.

**Confidence markers used throughout:** **[verified]** — actually run and observed in this project. **[likely]** — reasoned from the design or from comparable published work. **[unverified]** — not tested; stated as an open question.

---

## 1. Data the site must supply

This is the real barrier, and it is worth putting first. Every software dependency below is trivially satisfiable. The data is not.

| Input | What it is | Where a plant gets it | Difficulty |
|---|---|---|---|
| Asset inventory | Every asset in scope, with a stable identifier | Existing CMDB, or passive discovery tooling | **Hard.** Most sites do not have a complete, accurate OT inventory. This is the industry's standing problem, not a gap unique to this system |
| `type(v)` | Asset class per asset — PLC, HMI, historian, workstation, firewall | Inventory, or inferred from protocol behaviour | Moderate |
| `zone(v)` | IEC 62443 zone membership | Existing zone and conduit model | **Hard** if no formal segmentation model exists, which is common |
| `level(v)` | Purdue level | Usually derivable once zones are known | Easy |
| `E` — communication relationships | Which assets talk to which, in which direction, with the protocol; and which assets a perimeter-firewall rule lets outside connections reach directly | Passive network capture, firewall rules, switch configuration | Moderate. Passive capture is the realistic route; active scanning in OT is often prohibited. *(D55: a weight may be recorded, but no term reads it, D33 A35.)* |
| Conduits | Which pairs of zones a conduit joins | The same zone and conduit model | Easy once zones exist. *(Added by D55: ConduitSL, a quarter of Crit, reads them.)* |
| `SL(v)` | IEC 62443-3-3 Security Level vector per zone | A completed IEC 62443-3-2 risk assessment | **Hard.** Many sites have not done one. Without it, this term has to be substituted or dropped |
| `Damage(v)` | Share of process load the asset is responsible for | A control engineer, not a security team | Moderate — requires process knowledge the security function does not hold |
| `P` — attack paths | Plausible attack scenarios against this specific architecture, each with its target and each step's tactic | Threat modelling against MITRE ATT&CK for ICS | Moderate. Quality of output depends directly on quality of P. *(D55: the tool can generate them from the incident catalogue's 12 routes, for the analyst to review.)* |
| Operating profile | A few plant facts (shifts, monitoring, remote access, scheduled jobs) and each asset's role, software and routine activity | Operations manager and OT engineer | Moderate. *(Added by D55: Filter 1's review and its AI assist read them, D30. The tool drafts each asset's profile from the testbed's texts, which a plant must replace.)* |
| Detectability `r(v)` | Filter 2's risk score per candidate | The rubric's rule (`02-detectability-rubric.md`), from zone, type and exposure | Easy. *(Added by D55: worked out by rule, with an optional per-asset override by the analyst.)* |
| Plausibility scores | The four-criterion rubric applied per candidate asset | Security analyst, optionally AI-assisted first pass | Easy but manual |
| `B` — budget | How many decoys the site will actually deploy. It caps the placement and never changes what a placement is worth (D25) | Management decision, constrained by licence cost and operational appetite | Easy |
| `α…ε` — weights | Relative importance of coverage, earliness, criticality, risk, cost | Sensitivity sweep plus a policy decision by the asset owner | Moderate — the sweep is mechanical, the choice is not |

**The honest summary of this table:** a site that already has an accurate asset inventory and a completed IEC 62443 risk assessment can supply these inputs in days. A site that has neither is looking at a multi-month prerequisite project that has nothing to do with deception.

*10 December 2026 (D55): how a site now gives this data.* Until D55 every input was typed into `data/seed.sql` for the one testbed. A site now fills in seven CSV sheets (`data/plants/template/`), or enters the same data on the **Plant input** screen, where the plant is drawn as a graph; one set of checks serves both, and a build writes a database in the existing schema (`docs/04-plant-data-input.md`). What the site must give: zones with their kind and Purdue level, conduits, assets (name, type, zone), connections, and at least one plant fact. What has a declared default, marked in the build report: SL-T by zone kind, equal process shares over the controllers, each asset's Purdue level (its zone's), profile drafts and generated paths. What is worked out by rule: exposure, detectability, centrality, Crit and the candidate cards. Filter 1's review in Screen 3 stays by hand. **[verified]** on the testbed (the workbook builds the seed's database) and on one generated network entered through the screen; **[unverified]** on any real plant.

---

## 2. Software dependencies

Current prototype stack. All open source, no paid dependency — the original brief's constraint, which turns out to matter more for deployment than it did for development.

**Core system**
- Python 3.10 to 3.14. **[verified]** on Linux, 13 October 2026 (#358).
  - Not 3.15 yet: OR-Tools publishes no package for it.
  - Not 3.9: the API's `str | None` annotations fail at run time before 3.10.
  - This line read "Python 3.x" until then.
  - The development environment pins 3.14 (D50; 3.13 under D29 until then).
- **Reference environment (D29).** `.python-version` fixes Python 3.14 (D50). `requirements.lock` fixes every Python package and Node.js, at exact versions with checksums. A deployment built from the lock runs the configuration the evaluation runs on.
- NetworkX — graph construction and centrality
- Google OR-Tools, CP-SAT solver — exact MILP validation
- FastAPI + an ASGI server (uvicorn) — backend
- SQLite — datastore. **[likely]** a site with existing database standards would substitute PostgreSQL; the schema is not SQLite-specific

**Interface**
- Node.js toolchain (build time only). In development it comes inside the pinned environment, from an unofficial build of Node.js (D29).
- React + Vite — the three screens, and since D55 a fourth, Plant input
- Served as static files at runtime; no Node runtime needed in production

**AI components, both optional**
- Ollama or an equivalent local inference runtime
- A small instruction-tuned model for explanation
- A larger model for the plausibility assist, if that step is used at all

**Operating system** — Linux or Windows. Nothing platform-specific. **[unverified]** the prototype has been run on the development machine only.

*13 October 2026:* one platform difference was found in the setup instructions, not in the code, and fixed.
- **The defect.** The README's database command read the SQL files in the system's default encoding. On Windows that garbles three kinds of value.
- **The effect.** No live result moved (`04-setup-guide.md`, *Notes*).
- **Still unverified:** a full run on Windows.

**Critical property:** both AI components can be removed entirely and the system still produces a valid placement. Explanation degrades to the raw metric breakdown; plausibility scoring degrades to a human filling in the rubric, which is how it worked before that component existed. A deployment with no AI at all is a supported configuration, not a broken one.

---

## 3. Hardware

**For the optimizer** — negligible. **[verified]** at this project's scale (11 nodes, 5 candidates — the legacy D25 set; D26 empties the candidate set until the A32 review — 4 paths, P4 added by D21; D27 has since added P5) greedy completes in well under a millisecond and the CP-SAT validator in about 20 ms, measured in the D25 session. Any modern machine runs it.

**Scaling is the open question.** **[unverified]** — behaviour at plant scale has not been tested. Reasoning, not measurement:
- Greedy cost grows with budget × candidate count × cost of evaluating F(x), and **[likely]** stays tractable into the hundreds of candidates.
- The MILP validator is the part that will not scale. Since D20 it is a single exact solve rather than one solve per coverage count, but exact methods on NP-hard placement problems degrade sharply with instance size. Comparable published work places MILP tractability at testbed scale, not plant scale.
- **Practical consequence:** at real scale the MILP becomes a validation tool for a sampled sub-problem, not a whole-network validator. That is a design change, not a parameter change, and it is genuine future work.

**For local inference, if the AI components are used**
- Explanation, small model: runs on CPU, or a modest GPU. **[likely]** 8 GB system RAM is sufficient.
- Plausibility assist, larger model: **[likely]** roughly 10–16 GB VRAM for GPU inference, or CPU inference with more RAM and more patience. It is a one-time batch job, so slow is acceptable. This project runs it on Colab specifically because the development machine has 4 GB VRAM — in a plant it must be on-premises instead.

**For hosting** — one modest VM or server inside the plant's security perimeter. No external connectivity required, and that should be enforced rather than merely expected.

---

## 4. What the site needs that this system does not provide

The most commonly missed point, and the one to state plainly. iDECOP-ICS answers *where*. It does not deploy anything, and it does not detect anything.

To act on its output, a site additionally needs:

- **An actual deception platform** — Conpot, HoneyPLC, a commercial OT deception vendor, or an in-house decoy build. This is the crowded, well-served part of the field, which is precisely why this project does not address it.
- **Network capability to place decoys** — VLAN, switch port, or virtualisation capacity at the selected positions. A recommended location that cannot physically host a decoy is an unusable recommendation.
- **Alerting and monitoring integration** — decoy interactions have to reach a SIEM or SOC. A decoy nobody is watching is decoration.
- **An incident response process for decoy alerts.** A decoy alert is high-confidence by construction. Treating it like any other alert wastes its main advantage.

---

## 5. Organisational and process requirements

Usually the binding constraint in OT, ahead of anything technical.

- **Asset owner authorisation.** Placing anything new on a control network is a change to a safety-relevant system.
- **Change management and a safety case.** Specifically: what happens if a decoy PLC is accidentally addressed by an engineering workstation, and does decoy traffic disturb deterministic timing on the segment? These are safety questions, not risk scores. **[unverified]** — not examined in this project, and a real deployment could not skip them.
- **Control engineering time** for `Damage(v)`. Security cannot supply this.
- **Security analyst time** for the plausibility rubric and for reviewing the output before it is acted on. The system is advisory.
- **Re-run cadence.** Networks drift. A placement computed once is stale as soon as a vendor adds a device. A site needs a defined trigger — periodic, or on significant architecture change.
- **Governance of the output itself.** See below.

---

## 6. Security requirements of the deployment

The system's own inputs and outputs are sensitive, and this is easy to overlook because the software is small.

- **Inputs are a target map.** Asset inventory plus zone structure plus criticality plus attack paths is a more useful document to an attacker than most individual device configs.
- **The output is worse.** `x*` states exactly where the decoys are. A leaked placement does not merely neutralise the deception — it inverts it, because the defender continues trusting alerts from positions the attacker now knows to avoid.
- **Therefore:** the whole pipeline runs inside the plant's security perimeter. Inference is on-premises. The placement database is access-controlled at least as strictly as the asset inventory, arguably more. No cloud service touches any of it, including the plausibility-assist step, which must move on-premises or be done manually.
- *[D56, 11 December 2026: the prototype can now send a plant's cards to an AI model named by a profile (`docs/04-ai-suggestions-proposal.md`), so that the plausibility assist works on any plant. The rule above still governs a deployment, which meets it in two ways: run the model on a server inside the perimeter (a local OpenAI-compatible server such as Ollama, LM Studio or vLLM; `gpt-oss-120b` runs on one 80 GB GPU), and start the backend with `IDECOP_AI_ONPREM_ONLY=1`, which makes it refuse every profile that is not on-premises (this computer, a private address, or a host the deployment lists in `IDECOP_AI_ONPREM_HOSTS`; a public host marked on-premises on the screen does not count, since the D56 review). Cloud profiles exist for testing on dummy data (the `example-*` plants). Before any real plant's data goes to a model, follow the caution in `data/plants/README.md` (*AI suggestions*): read the plan's current terms on training, human review, retention, server location and a processing agreement; never a free tier that trains or allows human review; the security owner's approval. Each run records the profile, host and model it used, and whether the off-site warning was accepted. Which model to use is the plant owner's decision (the user, 12 December 2026): the prototype offers several model APIs because it was built without hardware for a large local model, and an owner can usually arrange such hardware, since Generate runs only when decoys are first placed and after network changes.]*
- **Architectural property worth stating:** because the optimiser is deterministic and both AI components sit outside the decision path, a compromised or malfunctioning model cannot alter `x*`. Worst case is a bad explanation or a bad suggestion that a human reviews, not a bad placement.

---

## 7. Open problems, not configuration steps

Listed separately so they are not mistaken for setup tasks.

1. **MILP scalability** beyond testbed size — see §3.
2. **Topology drift** — the model is static; real networks are not. No incremental re-optimisation exists.
3. **Validation methodology** — nobody runs Industroyer2 against a live substation. Real validation means a red team in a maintenance window, or a digital twin. This project validates against modelled attack paths, which is appropriate for a thesis and insufficient for a deployment claim.
4. **`Damage(v)` elicitation at scale** — workable for 11 assets by asking an engineer; unclear for 800.
5. **Detectability scoring is rubric-based, not measured.** Since D22/D22a each value is derived by a stated three-factor rubric grounded in a fingerprinting review (#352), so it is reproducible, but it is still not computed from signatures measured at the site. A deployment would want it measured.
6. **Safety analysis of decoys on live control segments** — not addressed here at all.

---

## 8. A realistic first deployment

If a site wanted to trial this rather than adopt it, the sensible shape is narrow:

- **One zone pair**, not the whole plant — most plausibly the DMZ-to-supervisory boundary, where the data is easiest to obtain and the operational risk of a decoy is lowest.
- **An offline copy of the topology**, not a live integration.
- **Advisory output only** — the system proposes, humans decide and deploy.
- **A small budget**, two or three decoys, so the change-management burden stays proportionate.
- **A defined success measure agreed in advance** — otherwise the trial produces an opinion rather than a result.

That scope tests the method without requiring any of the open problems in §7 to be solved first. It is also, not coincidentally, close to what this project already demonstrates.
