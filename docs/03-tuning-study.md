# The tuning study: specification

*Written with D51 by the batch B1 thread, 30 November 2026, on branch `tuning-study`. D51 summarises the design and records who decided what; this file is what the code in batches B2a and B2b is built from. `data/tuning/plan.json` holds the same values in machine-readable form, and a self-test checks the two agree. Status: items marked **(proposed)** in D51 wait for the user's decision at stop S1 (plan §6); nothing here is built before then. *[Stop S1, 30 November 2026: the user accepted every proposed item as recommended, so every item here is decided.]* Where this file and D51 disagree, D51 governs; where D51 and plan §2 disagree, the plan governs.*

## 1. Scope

- Tunes (α, β, γ, δ, ε) over the grid of §6 on 40 generated networks and tests the choice on 40 others (D51 items 3, 8, 13).
- Reads Phase D's frozen code for F, greedy and the evaluation measures; changes none of it (D51 item 14).
- Writes only under `data/tuning/` and `data/freeze/tuning-manifest.json`.

## 2. The generator

Network k (k = 1–80, study; 90001 on, self-tests) is drawn with one `random.Random(50000 + k)` (self-tests: `random.Random(k)`) under CPython 3.14, in the order below. "Uniform" means `rng.randint` for counts and `rng.choice` for picks over machines in the order of §2.4.

### 2.1 Machines

| Type | Zone | Count | Data `asset_type` |
|---|---|---|---|
| Attacker | External | 1 | Attacker |
| Firewall | OT DMZ | 1 | Firewall |
| Jump host | OT DMZ | 1–2 | Jump Server |
| Historian | OT DMZ | 1–2 | Historian |
| Engineering workstation | Supervisory | 1–3 | Engineering Workstation |
| HMI | Supervisory | 1–2 | HMI |
| PLC | Control | 1–3 | PLC |
| RTU | Control | 0–2 | PLC (named "(RTU)", as the testbed's PLC-03) |
| Backup switch | Control | 0–2 | Switch |

Counts are drawn in the table's order. Machines: 6–17, mean 11.5 (the Attacker not counted).

### 2.2 Connections

Drawn in this order. Each is a directed edge as the testbed records it; a path move may use it in either direction (D30).

1. Attacker → firewall.
2. Firewall → every jump host; firewall → every historian.
3. *Leftover workstation rule:* with probability ½ (`rng.random() < 0.5`), firewall → one workstation, uniform. That workstation is *exposed*.
4. *Exposed-device rule (D51 item 4, proposed):* with probability ½, firewall → one HMI, uniform; then, independently, with probability ½, firewall → one PLC, uniform. Those devices are *exposed*.
5. Each jump host → each workstation with probability ½ per pair; if a jump host gets none, it gets one, uniform.
6. Each jump host → every HMI, every RTU, every switch.
7. Workstations in a chain: workstation i → workstation i + 1.
8. Each PLC: one workstation → it, uniform (programming).
9. Each controller (PLCs, then RTUs): one HMI → it, uniform (polling).
10. Every switch → every PLC.
11. Each HMI → one historian, uniform.
12. Each historian: one workstation → it, uniform.

Every cross-zone edge must cross a recorded conduit: External–OT DMZ, OT DMZ–Supervisory, Supervisory–Control and OT DMZ–Control, as in the seed. The generator records the same four conduits on every network.

### 2.3 Inputs per machine

- **Detectability** (`02-detectability-rubric.md`, D33's exposure exception: an exposed machine takes E = 0.9):

  | Type | Unexposed | Exposed |
  |---|---|---|
  | Firewall | 0.78 | — |
  | Jump host, historian | 0.69 | — |
  | Workstation | 0.56 | 0.72 |
  | HMI | 0.62 | 0.78 |
  | PLC | 0.62 | 0.90 |
  | RTU | 0.62 | — |
  | Switch | 0.56 | — |

- **SL-T** by zone as in the seed; **Damage** in equal shares over the controllers (D33); **ConduitSL** by the edge rule (D33, A38); **Crit** with weights 0.25 each and the frozen directed betweenness, all computed by Phase D's frozen functions on the generated graph.

### 2.4 Machine order

Attacker, firewall, jump hosts, historians, workstations, HMIs, PLCs, RTUs, switches, each group in creation order. This is the testbed's order, and greedy's frozen tie-break follows it.

### 2.5 The testbed as an output

With counts (1, 1, 1, 2, 1, 2, 1, 1), the leftover rule to the second workstation, neither exposed device, jump host → first workstation only, and the testbed's picks in rules 8–12, §2.2 gives the testbed's 18 edges exactly. The B2a self-test builds it by forcing those draws.

## 3. Routes

From `03-attack-catalogue.md` §1, frozen in the study's manifest. R06 (jump host → switch → PLC) is dropped by the user's decision of 30 November 2026; R14 was dropped in batch R.

| Route | Steps (machine; tactic label) | Fits when | Target |
|---|---|---|---|
| R01 | W; W; P; P; H (P1's template: Initial Access, Execution, Lateral Movement, Impair Process Control, Impact) | W programs P; H polls P | P |
| R02 | W; P | W programs P | P |
| R03 | J; R; R; R (P2's template) | an RTU exists (J reaches every RTU) | R |
| R04 | F; W (P3's template) | W is the exposed workstation | W |
| R05 | W; Hs; W, the same W (P4's template) | W queries Hs | Hs |
| R07 | J; H; P | H polls P | P |
| R08 | J; H; R | H polls R | R |
| R09 | J; W; P | J → W edge; W programs P | P |
| R10 | F; P | P is exposed | P |
| R11 | F; H; P | H is exposed; H polls P | P |
| R12 | F; H | H is exposed | H |
| R13 | J; H | always (J reaches every HMI) | H |

F firewall, J jump host, W workstation, H HMI, P PLC, R RTU, Hs historian. For R07–R13 and R02 (proposed), one step per machine, tactic labels Initial Access for the first step, Lateral Movement between, and Impact (HMI or historian last) or Impair Process Control (controller last) for the last; technique IDs are left empty, since labels enter neither F nor the evaluation (D49). *[G1, 30 November 2026, by the user's decision (D51's G1 note): from B2b on, each step of these eight routes also carries a technique ID and name that `03-attack-catalogue.md` §2 records for that movement in one of the route's backing incidents, chosen to match the step's tactic label; where none matches, B2b stops and asks. Labels still enter neither F nor the evaluation, but they reach the laptop's scoring through the packets. The code follows in B2b (D52). LT and VT used packets with these IDs empty.]* A *placement* of a route is one assignment of the network's machines to its steps that fits.

*[B2b, 1 December 2026 (D52; the user chose option A at B2b's stop, 1 December 2026, 02:23 UTC): 15 of the 20 steps have a technique that the catalogue records and whose ATT&CK v20.1 tactics include the declared label. The other 5 have none, so their tactic label follows the technique the incident records (marked †). Oldsmar (I11, unconfirmed) is not used. The step's source is the catalogue's incident section and numbered movement (`data/tuning/tasks/B2b-techniques.md` has the reasoning per step).*

| Route | Steps: tactic — technique (source) |
|---|---|
| **R02** | Initial Access — T0847 Replication Through Removable Media (I01.1); Impair Process Control — T0836 Modify Parameter (I01.4) |
| **R07** | Initial Access — T0822 External Remote Services (I10.1); Execution† — T0823 Graphical User Interface (I10.2); Impact† — T0831 Manipulation of Control (I10.3) |
| **R08** | Initial Access — T0822 External Remote Services (I05.2); Lateral Movement — T0886 Remote Services (I05.3); Impair Process Control — T1692.001 Unauthorized Message: Command Message (I13.3) |
| **R09** | Initial Access — T1078 Valid Accounts, Enterprise (I07.1); Lateral Movement — T0886 Remote Services (I07.2); Lateral Movement† — T0843 Program Download (I07.3) |
| **R10** | Initial Access — T0883 Internet Accessible Device (I14.1); Impair Process Control — T1692.001 Unauthorized Message: Command Message (I18.2) |
| **R11** | Initial Access — T0883 Internet Accessible Device (I17.1); Lateral Movement — T0886 Remote Services (I17.1); Impair Process Control — T0836 Modify Parameter (I17.3) |
| **R12** | Initial Access — T0883 Internet Accessible Device (I02.1); Collection† — T0801 Monitor Process State (I03.2) |
| **R13** | Initial Access — T0822 External Remote Services (I05.2); Inhibit Response Function† — T0809 Data Destruction (I05.6) |

*Labels still enter neither F nor any measure. LT and VT used packets with these steps blank, and the trial networks are not re-scored.]*

## 4. Paths per network

1. n = 8 if the network has 15 or more machines, else 7.
2. List the routes with at least one placement. Shuffle them with the network's generator (`rng.shuffle`).
3. Go round the shuffled list, each route taking one path per turn: a placement drawn uniformly from its placements not yet used on this network, preferring placements that share no machine with that route's earlier paths; a route with none left is skipped. Stop at n paths, or when no route has a placement left (the shortfall is reported).
4. Paths are named T1…Tn in order; each records its route, steps and target.

Expected: about 570 paths over 80 networks.

## 5. Candidates

- **Packets (B2a, B2b):** one per network: the operating profile from the templates of the testbed's profile texts by machine type (j1), the paths, and one card per machine (the Attacker excluded).
- **Laptop scoring (L):** `qwen3:4b-q4_K_M`, D26's four criteria and scale, saved after each network; an unparseable answer is retried once, then marked failed (plan §7).
- **Validation (V):** every card the laptop fails or could not answer, plus a 20% sample of the rest, drawn with `random.Random(51020)` over the cards in network then machine order; machines on no path are left out of the sample (D51 item 7, proposed detail). Claude's answer, with a reason where it differs, is final for the cards it decides.
- **L per network:** machines passing Filter 1 on the final answers. **Path-rule set:** machines on at least one path. Both go to `data/tuning/review/candidates.csv`, hashed at G2.

## 6. Weights, score and exposure

- **Grid:** α ∈ {0, 1}; β, γ, δ ∈ {0, 0.5, 1, 2, 3}; ε ∈ {0, 0.1, 0.5}; K = 4: 750 weightings. Default (1, 1, 1, 1, 0.1).
- **Budgets:** 1, 2, 3, 4.
- **Score(w, network):** mean over budgets of the mean of (held-out paths caught / paths; simulated detection; simulated earliness) for greedy's placement under w, all as Phase D's code computes them.
- **Exposure(w, network):** mean over budgets of Σ detectability(placed) / K.

## 7. Choosing the weights

1. For each w: mean score and mean exposure over the tuning networks (1–40, or 1–30 after a G1 cut).
2. *Chosen:* highest mean score among w with mean exposure ≤ the default's + 10⁻⁹.
3. *Risk-blind:* highest mean score over all w.
4. Ties within 10⁻⁹: least Σ|w − default|, then lexicographically smallest (α, β, γ, δ, ε).
5. Write both to `data/tuning/runs/<tune-run>/choice.json` and hash it before the test stage starts.

## 8. The budget-filling variant

Greedy's placement; if it has fewer than B decoys and candidates remain, add the remaining candidates of highest undirected betweenness on the graph without the Attacker node until B. Ties at the cut-off: every completion equally weighted, measures averaged.

## 9. Test and verdict

- **Test networks:** 41–80 (41–70 after a G1 cut).
- **Run:** greedy at the default, chosen and risk-blind weights; the variant at the default and chosen weights; the comparators (centrality, both definitions; random's exact expectation and greedy's rank; coverage-only, ties averaged); both hidden-path forms; the exhaustive F check.
- **Per-fold form (primary):** a fold's candidates are L ∩ machines on at least one training path. **Fixed form:** L.
- **Verdict:** D = score(chosen) − score(default) per network; two-sided exact sign test at 0.05 over |D| > 10⁻⁹; outcomes as D51 item 12. Losses under 0.01 counted.
- **Testbed check:** Phase D's frozen inputs, P1–P5, labelled as seen data.

## 10. Stage 2

For each test network, as many paths as it has, each drawn with `random.Random(52000 + k)` uniformly from the loop-free routes, at most one hop longer than the shortest, on the undirected graph without the Attacker node, from an entry machine (firewall, jump host, workstation) to a controller or historian, no machine repeated. One step per machine; target the last. Candidates: the path rule on these paths (p). Generated in B2b and frozen; run in B4.

## 11. Files and freeze

As plan §4. `data/freeze/tuning-manifest.json` holds the SHA-256 of the study's code, `plan.json`, `03-attack-catalogue.md`, `networks/networks.jsonl`, `paths/stage2.jsonl`, `review/candidates.csv`, and every frozen Phase D file the study reads. Every run refuses to start if any differs, and records its commit, the manifest's hash, the plan's hash and its inputs' hashes. *[B2b (D52): the manifest also holds the packets (`review/packets/`, what the laptop scores) and the two files outside Phase D's manifest that the study reads (Phase D's manifest itself, and D42's Ollama client, used by the scorer's preflight). It is written by `scripts/tuning_freeze.py`, which only ever adds entries: the code first, in its own commit, then the networks, packets and Stage 2's paths, and `candidates.csv` at G2 or B3.]*
