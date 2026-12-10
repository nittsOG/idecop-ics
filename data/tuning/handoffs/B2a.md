# B2a handoff
Started from commit: eaa7df5 (B1 verification and this batch's task; branch at 3704806 before it)     Date: 30 November 2026     Thread: Build network generator (batch B2a)

Done:
- Coordinator verification of B1 (commit eaa7df5): the 12 files hashed in handoffs/B1.md match their SHA-256 at 51be3d1, and S1's four at 3704806; all four existing self-tests pass on Python 3.14.6. ledger.csv's B1 and S1 rows carry their commits; plan §8 updated (B1 verified, S1 done, plan type still pending); tasks/B2a.md written.
- The generator, `src/tuning/` (new package): `generator.py` (03-tuning-study.md §2: counts, the twelve connection rules in order, detectability with D33's exposure exception, machine order, seeds; one draw interface, so the testbed is built by forcing draws on the same code path), `routes.py` (§3–§4: placements on recorded connections in either direction, the shuffle, the round-robin, 7 or 8 paths, shortfall reported; P1–P4's step templates for R01, R03, R04, R05), `profiles.py` (j1 templates from the testbed's own texts), `export.py` (the testbed's database format, JSON records, packets).
- `scripts/tuning_packets.py`: generates networks and exports packets. `trial` wrote the five trial networks (seeds 90001–90005) to `data/tuning/trial/`; `study` refuses unless run with `--batch B2b`.
- `scripts/tuning_score.py`: the laptop scoring script for LT and L (`check`, `run`, `run --dry-run`).
- `scripts/tuning_selftest.py`: 61 checks, all pass; log in `data/tuning/selftest-B2a.log`.

Not done / deferred:
- No study network was generated and no measure was computed on any network (plan §9). Crit was computed on the testbed only, as D51 item 5 requires.
- The scoring script was tested with a stand-in model only. No Ollama is reachable from the cloud; LT is its first real run.
- /usage could not be run (below).

Files (also in ledger.csv):
- src/tuning/__init__.py — 70f144edd818d3d9048bc08d1ec041d2991652cbf40c587fc89b45d9ff62c36f
- src/tuning/generator.py — b6b74a2387e1a564163190d2ce77963e39795885a3eaafd61a6bfd12e1621984
- src/tuning/routes.py — 00ba75818e3de8a343e531c01530d029b833da99131a26d9bb4ad480ea846b86
- src/tuning/profiles.py — 9b9322c365ff55adb0d2a9b1e0f69b3c5e946650668aa536a6f9f5832fdfa410
- src/tuning/export.py — 054201c80f980e61299d5ba971e294c4bf3e7cef7986aec5e6ab8225a693c571
- scripts/tuning_packets.py — 3cee68f188aae42fc412a9f57d65c72287d8b7bdf36f9ed14a7125b05fabdad8
- scripts/tuning_score.py — da9bcb612d8588c456313a7d47041c01eb4ce6f669523c57ffad0194378c229e
- scripts/tuning_selftest.py — 67d50f4d47fe74a42783bd8ba381ffe0b4721f6fad35dac6386061957bcb643d
- data/tuning/selftest-B2a.log — 4027f01c2a7e86dc1c08f3a2302b3a1666e1f1c4e3f18582ac33b40d1681cefd
- data/tuning/trial/networks.jsonl — 0320228bf3ef2d77b31fc208eddcbf9dc40f43386a71c935d3f9f395bd5baf85
- data/tuning/trial/packets/90001.json — d44612f2806b10ed22a8af663e9de819f6369be1fb4e27db0818ec4429b17a48
- data/tuning/trial/packets/90002.json — 7d9e2c09d24376a6945312e5c24118c34d99b45e6b319ac9a2fa2cd4e0cb6916
- data/tuning/trial/packets/90003.json — 63f8b19073800672c478fe28dce84b337404fd68da9aaedeb95dadaa96dc9727
- data/tuning/trial/packets/90004.json — fb5249e306fb892336e1138cdb13632091dab93f0187f5fdddc1460580870f06
- data/tuning/trial/packets/90005.json — fa24dc44f7a8fc05efc1b5f5eba3326d7709f427ed3734c51db390f9e76216ff
- data/tuning/trial/SHA256SUMS — e1dcfe9fd49abeb73fe8e9ae32dacb45b9d41b255479835f542d1e8e7db4621a
- .gitignore — c59602f9349366334ef423205db53000aacb97ae2937f08b6c3803a06a7bbc9f (ignores `data/tuning/**/db/` and `*.partial`)
- data/tuning/sessions.csv — hash in ledger.csv
- data/tuning/handoffs/B2a.md — this file; its hash is in ledger.csv
- (also changed, not hashed: data/tuning/ledger.csv)

The trial networks (5 networks, 61 cards, 35 paths, no shortfall): 90001 13 machines, 90002 10, 90003 12, 90004 12, 90005 14. Longest prompt 8,212 characters (about 2,300 tokens).

Checks run:
- `python scripts/tuning_selftest.py` — pass, 61 of 61. Among them:
  - the testbed rebuild (D51 item 5): the 18 connections with their protocols; P1–P4 from R01, R03, R04, R05 (placement fits; steps, techniques, target and description equal the seed's); P5 supplied; the nine path-rule candidates; all ten risk values; Crit by the frozen `compute_criticality`, equal on every machine (max difference 0); zones, SL-T vectors, conduits, plant facts and Damage shares equal; all ten profiles reproduced exactly by the templates; every testbed card's prompt context equal to the seed database's, up to the order of its connections (8 of 10 identical in order too);
  - plan.json against the spec: grid 750, 80 = 40 + 40, 7 / 8 at 15+, the 12 routes' steps against the spec's route table;
  - generator invariants over self-test seeds 90001–90300: counts in range, every edge from a rule with its protocol, no duplicate, each PLC programmed and polled once, exposure equals the firewall-to-device edges, detectability, path counts, moves on recorded connections, no placement repeated, even spread, determinism; Phase D's loaders accept 20 generated databases (conduit check);
  - packets and scoring with a stand-in model: one card per machine, Attacker excluded; paths per card; a tampered context refused; resume after a stop; an answer unparseable twice marked failed with no levels; unparseable once retried and kept; D26's path rule respected; answers never attached to another packet; no optimiser or evaluation module imported.
- Mutation check (not committed): forcing the wrong leftover pick, or changing one P2 technique, makes the testbed checks fail, so they are not vacuous — pass.
- `scripts/evaluation_selftest.py`, `explain_selftest.py`, `screen2_selftest.py`, `structure_check.py` — all pass (no existing file was changed).
- `python scripts/tuning_score.py run data/tuning/trial/packets data/tuning/trial/laptop --dry-run` — pass: 5 packets, 61 cards, every context matches its hash.
- `python scripts/tuning_packets.py study` — refuses without `--batch B2b`, as intended.
- sha256sum of each listed file matches this handoff and ledger.csv — pass at commit time; `git status` shows only this batch's files — pass.

Information from self-test seeds only, not a study result: over 300 self-test networks, mean 11.41 machines (spec: about 11.5) and 7.03 paths each (about 562 for 80 networks; spec: about 570), one network short by one path. Every route is drawn.

Choices made in code that the spec leaves open (task §5). None changes a rule of D51; the user may want to see them:
- *Implementation readings that fix which realisation a seed gives* (the distributions are the spec's): coins and picks are drawn in machine order within each rule (rule 5: jump host by jump host, workstation by workstation); a route's placements are listed by `itertools.product` over each letter's machines in machine order before `rng.choice`; the routes are listed R01…R13 before the shuffle; the "no shared machine" preference compares a placement with every machine of that route's earlier paths on the network, and falls back to any unused placement. They are frozen with the code in B2b.
- *Text shown on cards only* (no term of F and no measure reads it): machine names follow the testbed (`DMZ Jump Host-2`, `Engineering WS-3`, RTUs continue the PLC numbering as `PLC-03 (RTU)`); exposed HMIs and PLCs reuse Engineering WS-2's sentence ("A firewall rule, left over from an earlier setup, lets connections from outside reach this HMI directly; no scheduled traffic uses it"), and the firewall's profile says "Another rule" for each further device; the jump host's tool list names an SSH client only if switches exist and an IEC-104 tool only if RTUs exist; a second or third workstation that programs no controller is "used for engineering work; it programs no controller"; the eight new routes' descriptions name their sequence and incidents from the catalogue's §1; their steps have no technique, so the card line ends with "— " (prompt.py's format, unchanged).
- *Recorded but read by nothing:* the firewall → HMI / PLC edges carry no protocol, as D30's firewall → Engineering WS-2 carries none; every generated edge has weight 1.0 (D33, A35); every generated machine has `is_physical` 1 (read only by the API's screens).
- *Scoring settings:* temperature 0, seed 0, thinking off (as D43); `num_predict` 900, the scoring notebook's `MAX_NEW_TOKENS`; `num_ctx` 8192, which holds the longest trial prompt and the answer.
- *Where the trial files live:* `data/tuning/trial/` (networks, packets, and later `laptop/` and validation), apart from the study's folders of plan §4, since D51 item 14 keeps seeds 90001–90005 apart.

Notes for later batches:
- B2b: `src/graph_model.compute_criticality` reads conduits from the testbed database's path (`load_conduit_sl`'s default), not from the network's own database. The generated databases' zones and conduits are identical to the testbed's (checked), so the result is right, but the runner needs the testbed database present, and should assert that equality per network or pass the network's database explicitly in study code.
- LT: on the user's computer, `python scripts/tuning_score.py check` first, then `python scripts/tuning_score.py run data/tuning/trial/packets data/tuning/trial/laptop`, with IDECOP_OLLAMA_URL set as for the explanations. The script resumes if stopped; it writes `<k>.csv`, `<k>.raw.jsonl`, `run.json`, `summary.json` and `SHA256SUMS`.

Tokens: not measured. /usage is a terminal command this cloud thread cannot run. No subagents were used. Plan was 1.0–1.5 M effective.

Decisions needed from the user: none to continue. The choices above are declared for the user to see; any change to them should come before B2b freezes the code.

Next batch can start: yes, because every acceptance check of plan §6 passes. LT needs the user: Remote Control running on the computer that reaches Ollama (plan §7).
