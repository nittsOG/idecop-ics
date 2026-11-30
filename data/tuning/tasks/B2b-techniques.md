# B2b stop: technique names on the eight catalogue routes

*Prepared in the thread "Freeze study code (batch B2b)", 1 December 2026 (IST), under `tasks/B2b.md` §2 item 1 and `plan.json` `g1.technique_labels`. The rule says: where no technique matches a step's tactic label, B2b stops and asks. Five steps have no match, so this is a stop. No study network has been generated and no measure has been computed on any network.*

## What the question is, in plain words

On every scoring card, each attack path through the machine is shown step by step, as "machine — tactic — technique". For the eight routes added from the catalogue (R02, R07–R13), the tactic was set by a simple convention at S1: the first step is "Initial Access", middle steps "Lateral Movement", and the last step "Impact" (HMI or historian) or "Impair Process Control" (PLC or RTU). At G1 you decided to add a real technique to each step, taken from the incidents in the catalogue, chosen so that it matches that tactic.

For 15 of the 20 steps such a technique exists. For 5 it does not: the incidents record what happened on that machine, but under a different tactic. For example, on R13's HMI (the wiper route) the incidents record "Data Destruction", which ATT&CK files under "Inhibit Response Function", not "Impact". So the convention's tactic and the incidents disagree on those 5 steps.

Labels enter neither F nor any measure. They reach only the laptop's scoring, through the packets.

## How matching was checked

- A technique counts for a step when `03-attack-catalogue.md` §2 records it, in one of the route's backing incidents (§1), for what happened on that step's machine or on the hop into it, and its tactics in MITRE ATT&CK v20.1 (`sources.md` #1097; the ICS and Enterprise STIX bundles, downloaded again today, collection version 20.1 of 5 November 2026) include the step's tactic label.
- Where several count, the first backing incident in §1's order, then the first technique the catalogue lists there.
- Oldsmar (I11) is not used: the catalogue marks it unconfirmed and says it "does not back R07 by itself". *Confidence in each row: verified against the catalogue's text and the STIX data.*

## The 20 steps

| Route | Step | Declared tactic | Technique that matches | From | Recommended (option A) |
|---|---|---|---|---|---|
| R02 | 1 workstation | Initial Access | T0847 Replication Through Removable Media | I01 step 1 | same |
| R02 | 2 PLC | Impair Process Control | T0836 Modify Parameter | I01 step 4 | same |
| R07 | 1 jump host | Initial Access | T0822 External Remote Services | I10 step 1 | same |
| R07 | 2 HMI | Lateral Movement | **none** (I10 records T0823 Graphical User Interface, which is Execution) | — | Execution — T0823 Graphical User Interface (I10 step 2) |
| R07 | 3 PLC | Impair Process Control | **none** in I10, which records T0831 Manipulation of Control (Impact). Only the contested Oldsmar (I11) has T0836 Modify Parameter | — | Impact — T0831 Manipulation of Control (I10 step 3) |
| R08 | 1 jump host | Initial Access | T0822 External Remote Services | I05 step 2 | same |
| R08 | 2 HMI | Lateral Movement | T0886 Remote Services | I05 step 3 | same |
| R08 | 3 RTU | Impair Process Control | T1692.001 Unauthorized Message: Command Message | I13 step 3 (I05 step 4 records only Impact techniques) | same |
| R09 | 1 jump host | Initial Access | T1078 Valid Accounts (Enterprise; its v20.1 tactics include Initial Access, though the catalogue labels this step Lateral Movement) | I07 step 1 | same |
| R09 | 2 workstation | Lateral Movement | T0886 Remote Services | I07 step 2 | same |
| R09 | 3 PLC | Impair Process Control | **none** (I07 records T0843 Program Download, Lateral Movement; T0889 Modify Program, Persistence; T0880 Loss of Safety, Impact, as intent only) | — | Lateral Movement — T0843 Program Download (I07 step 3, what was done to the controller) |
| R10 | 1 firewall | Initial Access | T0883 Internet Accessible Device | I14 step 1 | same |
| R10 | 2 PLC | Impair Process Control | T1692.001 Unauthorized Message: Command Message | I18 step 2 (I14 records none) | same |
| R11 | 1 firewall | Initial Access | T0883 Internet Accessible Device | I17 step 1 | same |
| R11 | 2 HMI | Lateral Movement | T0886 Remote Services | I17 step 1 | same |
| R11 | 3 PLC | Impair Process Control | T0836 Modify Parameter | I17 step 3 | same |
| R12 | 1 firewall | Initial Access | T0883 Internet Accessible Device | I02 step 1 | same |
| R12 | 2 HMI | Impact | **none** (I02 records nothing past access; I03 records T0801 Monitor Process State, Collection) | — | Collection — T0801 Monitor Process State (I03 step 2) |
| R13 | 1 jump host | Initial Access | T0822 External Remote Services | I05 step 2 | same |
| R13 | 2 HMI | Impact | **none** (the steps the catalogue tags R13 are T0809 Data Destruction and T0881 Service Stop, Inhibit Response Function, and T0852 Screen Capture, Collection) | — | Inhibit Response Function — T0809 Data Destruction (I05 step 6) |

## The options

- **A. Fill all 20; on the 5 steps, the tactic follows the incident (recommended).** Every step then carries a technique the incident records and that technique's own tactic, so no card shows a tactic and a technique that disagree. It changes the tactic label of 5 of the 20 declared steps (text only), so D51 item 18's limit "the step templates of eight routes are declared, not taken from the incidents" shrinks to the step structure. Recorded in D52.
- **B. Fill the 15 that match; leave the 5 without a technique.** Keeps every S1 tactic label. Those 5 steps look as all 20 did in the trial: a tactic and no technique.
- **C. Keep all eight routes blank, as at S1.** No change from the trial packets; G1's reason for the change (the scorer has less to go on for these routes) stays as a stated limit.

**Recommendation: A.** It does what G1 asked for on every step, and the 5 labels it changes are a convention, not a finding: each new label is the one ATT&CK itself gives the technique the incident records. *Confidence: likely the better choice; either way nothing enters F or any measure.*

## What waits on your answer

Only the technique table and what is frozen after it: the code freeze, the 80 networks, the packets and Stage 2's paths. The measures, the runner, the freeze tool and their self-tests are being built meanwhile, on self-test networks only.
