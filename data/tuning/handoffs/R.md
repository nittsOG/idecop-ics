# R handoff
Started from commit: 9d095bb     Date: 30 November 2026     Thread: Build attack catalogue (batch R)

Done:
- Verified every row of plan §3 against free primary sources, read on 30 November 2026 (`docs/03-attack-catalogue.md` §5 gives each row's old and new position).
- 22 incidents in scope (21 without the contested Oldsmar case), backing 12 distinct routes; P1–P4's routes are among them (R01, R03, R04, R05).
- Internet-exposed device routes included per (o) = A: R10 firewall → exposed PLC, R11 firewall → exposed HMI → PLC, R12 firewall → exposed HMI (new; BlackEnergy2 and Bowman Dam stop at the HMI). Each needs a firewall → device connection the testbed lacks; the rule is left to D51.
- Every ATT&CK ID checked against MITRE's v20.1 data (sources #1097) and eight pages on attack.mitre.org (#1098). The catalogue uses T1692.001 and T1694.001 where sources still write the revoked T0855 and T0812.
- Screened out, each with a reason (catalogue §4): Colonial, Norsk Hydro, NotPetya, Maroochy, Fuxnet, EKANS, IOCONTROL, Israel 2020, Bremanger 2025, German steelworks 2014, Danish energy 2023.
- Unreadable free sources listed with links (catalogue §6; sources #1065, #1090, #1091, #1096).
- sources.md §EEE appended, #1060–#1099. Every source number cited in the catalogue was checked to exist in sources.md.

Not done / deferred:
- **R06, jump host → switch → PLC (P5's route), is dropped: no incident with a readable free primary source backs it** (VPNFilter is a capability with no named ICS victim; the Auly chlorine station is known only through Dark Reading). This is a task §6 stop condition; see the decision below.
- R14, firewall → historian → HMI, dropped: no documented incident found.
- Several sources were only partly returned verbatim (Stuxnet's PLC chapters, AA22-083A after p. 17, the Ukraine 2015 report after p. 15, Mandiant's 2022 ATT&CK table). Steps resting on the unread parts are marked "summary only" or held at likely.
- /usage could not be run in this cloud thread (below).

Files (also in ledger.csv):
- docs/03-attack-catalogue.md — 390b70c924dfff06d133c9756f32332f557acb28c4d45f92a7cd3c2a40255f37
- docs/sources.md — 5b3bea3b21a15a8a25a81f3a15373d450a078aaa50dfcce5b3b33a02d52b3433
- data/tuning/sessions.csv — d4e4d680a84855fbb603cc1ae6a71c276e5e9839da9fb83b12a8946e8e5230b6
- data/tuning/handoffs/R.md — this file; its hash is in ledger.csv

Checks run:
- Every route backed by at least one incident whose free primary source was opened and read, logged 🟢 — pass (R01–R05, R07–R13). R06 and R14 dropped with reasons.
- Every ATT&CK ID checked on attack.mitre.org's v20.1 data, check date 30 November 2026 recorded — pass (IDs looked up in the v20.1 STIX bundles with a script; all present and active; site pages agree).
- At least 20 in-scope incidents; route count stated — pass (22 incidents; 21 without Oldsmar; 12 routes).
- Every screened-out incident and dropped route has a reason — pass.
- Unreadable free sources listed with links — pass.
- `sha256sum` of each listed file matches this handoff and ledger.csv — pass at commit time.
- `git status` shows only the files of task §3 — pass.

Tokens: not measured. /usage is a terminal command this cloud thread cannot run. The 16 page-reading subagents reported 693,100 tokens between them; the main thread's tokens are not included, and no estimate was made. Plan was 2–3 M effective.

Decisions needed from the user:
1. **P5's route has no documented incident.** Options: (a) leave R06 out of the catalogue, so generated networks get no switch route, while the testbed's P5 stays as it is (plan §1) — this follows plan §10's rule ("a route with no readable free primary source is dropped"); or (b) keep R06 as a declared composition at "unconfirmed", the way D27 built P5 itself from documented techniques rather than one campaign. The catalogue is written for (a).
2. *(Noted for D51, no decision now.)* R04 runs on an existing connection (D30's firewall → Engineering WS-2 rule), so the new connection rule covers only firewall → PLC and firewall → HMI. The three Canadian incidents (I20–I22) do not name the device reached and are filed under R10 at likely. R01's last hop runs against the seeded HMI → PLC edge's direction, as P1 already does.

Next batch can start: no, because decision 1 is a task §6 stop condition (a route the study needs, P5's, cannot be backed). Once you answer it, B1 can start; nothing else blocks it.
