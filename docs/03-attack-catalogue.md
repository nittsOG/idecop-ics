# The attack catalogue (batch R)

*Purpose: plan §2 (o). The catalogue lists documented OT/ICS incidents and the routes they took through the testbed's machine types. D51 (batch B1) reads it to define the routes the generator may place on study networks, and it is then frozen. Date: 30 November 2026. Started from commit `9d095bb` on `tuning-study`. Status: written by Claude (batch R thread) from free primary sources read on 30 November 2026 through the fetch tool; not yet reviewed by you. Each route and incident carries its own confidence (verified / likely / unconfirmed, as in the Rigor rules of `00-workflow-and-rules.md`). Source numbers refer to `sources.md` §EEE (1060–1099).*

## How to read this

- **A route** is the sequence of machine types the attacker moved through, written with the testbed's eight types: firewall, jump host, workstation (engineering or operator), HMI (including SCADA servers and operator consoles), PLC (including other controllers), RTU (including protection relays and substation field devices), historian, switch.
- **Mapping the source to a type is a judgement.** Sources rarely name a "jump host"; they name a VPN, a remote-access system, a DMZ host or a hypervisor. Each incident section says what the source names and which type it is mapped to. Where the mapping is mine and not the source's, the step is at most "likely".
- **Connections.** "Existing" means every hop is an edge already in `data/seed.sql` (the 18 edges; see the note under the table). "New" means the route needs the internet-exposed device connection of plan (o), which the testbed lacks: a direct firewall-to-device connection, standing for a device reachable from the internet through the perimeter. The rule itself is not formalised here; D51 states it as an extension of (a).
- **ATT&CK IDs** are ATT&CK for ICS unless labelled "Enterprise". Every ID was checked on 30 November 2026 against MITRE's ATT&CK v20.1 data (ICS and Enterprise STIX bundles, #1097), the data attack.mitre.org v20.1 is built from; eight pages were also opened on attack.mitre.org itself and agreed (#1098). Two IDs that sources still use are revoked in v20.1: T0855 Unauthorized Command Message is now **T1692.001** Unauthorized Message: Command Message, and T0812 Default Credentials is now **T1694.001** Insecure Credentials: Default Credentials; the site's old pages redirect to the new ones (#1098). The catalogue uses the current IDs.
- **"No fitting technique"** is written where a step has a tactic but nothing the source says fits a technique.

## 1. The route table

| Route | Machine-type sequence | Connections | Backing incidents (section) | Confidence | Testbed path |
|---|---|---|---|---|---|
| R01 | workstation → PLC → HMI | existing | Stuxnet 2010 (I01) | PLC leg verified; HMI leg likely | P1 |
| R02 | workstation → PLC | existing | Stuxnet 2010 (I01); INCONTROLLER 2022 as a capability only (§3) | verified | — |
| R03 | jump host → RTU | existing | Industroyer 2016 (I06), Industroyer2 2022 (I12) | likely (the source names a Windows host inside the ICS network, not a jump host) | P2 |
| R04 | firewall → workstation | existing (D30's firewall rule to Engineering WS-2) | Volt Typhoon 2023 (I19); XENOTIME 2019 (I09) backs the firewall step only | likely | P3 |
| R05 | workstation → historian → workstation | existing | Dragonfly 2.0 2017 (I08); Havex 2014 (I04) backs the workstation entry only | likely (no source names a historian) | P4 |
| R07 | jump host → HMI → PLC | existing | Post Rock (Kansas) 2019 (I10); Oldsmar 2021 (I11, unconfirmed) | likely | — |
| R08 | jump host → HMI → RTU | existing | Ukraine 2015 (I05), Ukraine 2022 MicroSCADA (I13) | verified | — |
| R09 | jump host → workstation → PLC | existing | TRITON 2017 (I07) | workstation → PLC verified; first hop likely | — |
| R10 | firewall → exposed PLC | **new** | CyberAv3ngers / Unitronics 2023 (I14), FrostyGoop 2024 (I18); Canada 2025 ×3 (I20–I22, device type not stated) | verified | — |
| R11 | firewall → exposed HMI → PLC | **new** | US water HMI manipulation 2024 (I17), European wastewater 2023 (I15), US dairy farms 2023 (I16) | verified | — |
| R12 | firewall → exposed HMI | **new** | BlackEnergy2 HMI campaign 2011–14 (I02), Bowman Avenue Dam 2013 (I03) | verified | — |
| R13 | jump host → HMI (wiper, screen capture) | existing | Ukraine 2015 (I05), Industroyer2 2022 (I12), Dragonfly 2.0 2017 (I08) | likely | — |

**Count.** 12 distinct routes are kept, four of them carrying the testbed's paths P1–P4 (R01, R03, R04, R05). Two rows of plan §3 are dropped (§5): R06, jump host → switch → PLC, which is P5's route, and R14, firewall → historian → HMI. **P5 is not backed by any incident** with a readable free primary source; see "Decisions needed" in the handoff. 22 incidents are in scope (I01–I22), 21 of them without the contested Oldsmar case.

**Connections, checked against `data/seed.sql`.** Firewall → jump host, firewall → historian, firewall → Engineering WS-2 (D30), jump host → workstation, jump host → HMI, jump host → RTU (PLC-03), jump host → switch, workstation → PLC, workstation → historian (D30), HMI → PLC, HMI → RTU (D30), HMI → historian (D30), switch → PLC. There is no firewall → PLC, firewall → HMI or historian → HMI edge. R10–R12 need the first two; R14 needed the third. R01's last hop runs against the direction of the seeded HMI → PLC edge; P1 already takes it, so it is listed as existing, and whether D51 treats edges as directed is for B1.

## 2. The incidents

### I01. Stuxnet (found 2010)
- **Routes:** R01, R02.
- **Source:** Symantec, *W32.Stuxnet Dossier* v1.4 (February 2011), #1060. Verbatim text read to about p. 19; the PLC chapters came back only as the fetch tool's summary and are marked below.
- **Movement:**
  1. *Workstation, Initial Access.* T0847 Replication Through Removable Media. The dossier lists removable-drive spread (p. 2); that it was the original vector is its own speculation: "The original infection may have been introduced by removable drive" (p. 3). Likely.
  2. *Workstation, Persistence.* T0873.001 Project File Infection: Siemens Project File Format. "Copies itself into Step 7 projects in such a way that it automatically executes when the Step 7 project is loaded" (p. 2). Verified.
  3. *Workstation → PLC, Lateral Movement.* T0843 Program Download. The payload is injected into the Step 7 process `S7tgtopx.exe` (p. 18), and Table 4 lists a "Step 7 replacement DLL" (p. 13). That the blocks written to the S7-315 are the attack code is in the summarised chapters. Verified for the route; the block details are likely.
  4. *PLC, Persistence / Evasion / Impair Process Control.* T0889 Modify Program; T0851 Rootkit, "Hides modified code on PLCs, essentially a rootkit for PLCs" (p. 2), verified; T0836 Modify Parameter, the drive-frequency changes (summary only), likely.
  5. *HMI, Impact.* T0832 Manipulation of View. The dossier states the aim "to hide those changes from the operator of the equipment" (p. 1) but the part read does not say what the operators' screens showed. The MITRE T0832 page cites Langner's analysis of Stuxnet as a procedure example (#387). Likely.
- **WinCC:** infected as a spread target ("Copies and executes itself on remote computers running a WinCC database server", p. 2), not as the step that hid the attack.
- **Confidence:** route workstation → PLC verified; the HMI leg likely.

### I02. BlackEnergy2 campaign against internet-connected HMIs (2011–2014)
- **Route:** R12. *Correction to plan §3:* the plan put it on firewall → exposed HMI → PLC; the source finds no step past the HMI.
- **Source:** ICS-CERT, ICS-ALERT-14-281-01B (Update E; first published 8 October 2014), #1077.
- **Movement:**
  1. *Firewall → HMI, Initial Access.* T0883 Internet Accessible Device; T0819 Exploit Public-Facing Application. GE Cimplicity HMIs with "a direct connection to the Internet" were exploited through CVE-2014-0751; Advantech/BroadWin WebAccess victims ran it "with a direct Internet connection". For Siemens WinCC the vector is unknown. Verified.
  2. *Beyond the HMI:* ICS-CERT "has not identified any attempts to damage, modify, or otherwise disrupt the victim systems' control processes" and could not verify any access "beyond the compromised HMI". No step recorded.
- **Confidence:** verified.

### I03. Bowman Avenue Dam, Rye, New York (2013)
- **Route:** R12.
- **Source:** US Department of Justice press release 16-348 (24 March 2016), #1081.
- **Movement:**
  1. *Firewall → HMI (the dam's SCADA system), Initial Access.* "Between Aug. 28, 2013, and Sept. 18, 2013, Firoozi repeatedly obtained unauthorized access to the SCADA systems of the Bowman Dam." The release names no vector; T0883 Internet Accessible Device is my mapping of remote access from abroad and is likely, not stated.
  2. *HMI, Collection.* T0801 Monitor Process State: he obtained "information about the water levels, temperature and status of the sluice gate". Verified.
  3. *Controller:* not reached. The access "would normally have permitted" operating the sluice gate, but the gate "had been manually disconnected for maintenance". No step recorded.
- **Not supported by the source:** the cellular-modem vector often repeated in the press; the release does not mention it.
- **Confidence:** route likely (the SCADA access is verified; that it came through an internet-exposed connection is my inference).

### I04. Havex (2013–2014)
- **Route:** the workstation entry of R05 only. *Correction to plan §3:* the plan's "workstation → historian → workstation" is not what the Havex sources show.
- **Sources:** ICS-CERT ICSA-14-178-01 and ICS-ALERT-14-176-02, #1069 and #1070; CISA AA22-083A's Havex table, #1068.
- **Movement:**
  1. *Workstation, Initial Access.* T0862 Supply Chain Compromise and T0817 Drive-by Compromise: "trojanized update installers on at least three ICSs vendor web sites, in what are referred to as watering-hole style attacks". Verified.
  2. *Workstation, Discovery / Collection.* T0846 Remote System Discovery, T0861 Point & Tag Identification, T0802 Automated Collection: the OPC module "enumerates all connected network resources" and records OPC server details and tags. ICS-CERT found no function "to control or make changes to the connected hardware". Verified; AA22-083A lists the same IDs for Havex.
- **Historian:** not named in any Havex source read. The OPC servers it enumerated may include historians, but no source says so.
- **Confidence:** verified for what is recorded; it does not back a historian step.

### I05. Ukraine power grid (December 2015)
- **Routes:** R08, R13.
- **Source:** E-ISAC and SANS ICS, *Analysis of the Cyber Attack on the Ukrainian Power Grid — Defense Use Case* (18 March 2016), #1064, verbatim pp. 1–15. The ICS-CERT alert IR-ALERT-H-16-056-01 could not be read (#1065).
- **Movement:**
  1. *Business network, Initial Access* (before the route starts). T0865 Spearphishing Attachment: Office documents "delivered via email to individuals in the administrative or IT network" (p. 9).
  2. *Jump host (the VPN into the ICS), Initial Access / Lateral Movement.* T0822 External Remote Services and T0859 Valid Accounts: "The use of virtual private networks (VPNs) to enter the ICS network" with stolen credentials (p. 5); the VPNs "appear to lack two-factor authentication" (p. 6). Verified.
  3. *HMI, Execution / Lateral Movement.* T0823 Graphical User Interface and T0886 Remote Services: "using existing remote administration tools on the operator workstations" (p. 11) and "a remote rogue client" (p. 14). Verified.
  4. *HMI → RTU (substation breakers), Impact.* T0831 Manipulation of Control: "the adversaries used the HMIs in the SCADA environment to open the breakers" (p. 11); T0826 Loss of Availability, the outage. Verified.
  5. *Field gateways, Inhibit Response Function.* T1693.001 Modify Firmware: System Firmware: "uploaded the malicious firmware to the serial-to-ethernet gateway devices" so that "remote commands could not be issued to bring the substations back online" (p. 12). Verified.
  6. *HMI and workstations, Inhibit Response Function (R13).* T0809 Data Destruction: KillDisk "wiping of workstations, servers, and an HMI card inside of an RTU" (p. 13). Verified.
- **Confidence:** verified.

### I06. Industroyer / CRASHOVERRIDE (Ukraine, December 2016)
- **Route:** R03.
- **Source:** ESET, *Win32/Industroyer* white paper (12 June 2017), read from a distributor's copy of ESET's PDF, #1062.
- **Movement:**
  1. *Jump host (a Windows host inside the ICS network), Discovery.* T0846 Remote System Discovery: a custom port scanner used to find the relevant computers. "The infection vector remains unknown." The paper never names the host's role; mapping it to the jump host follows P2 and is likely.
  2. *Jump host → RTU, Impair Process Control.* T1692.001 Unauthorized Message: Command Message and T0806 Brute Force I/O: the IEC 60870-5-101 and -104 payloads change "the On/Off state" of command points; there are also IEC 61850 and OPC DA payloads. Verified for the protocols and targets.
  3. *RTU / protection relays, Inhibit Response Function.* T0814 Denial of Service: the SIPROTEC DoS (CVE-2015-5374). Verified.
  4. *Hosts, Inhibit Response Function.* T0809 Data Destruction: the wiper, which also targets ICS configuration files. Verified.
- **Confidence:** likely (the host type is inferred).

### I07. TRITON / TRISIS (Saudi Arabia, 2017)
- **Route:** R09.
- **Sources:** Mandiant, *TRITON Actor TTP Profile* (10 April 2019), #1067; CISA/FBI/DOE AA22-083A (24 March 2022), #1068, verbatim to p. 17.
- **Movement:**
  1. *IT → OT DMZ (jump host), Lateral Movement.* The actor "switched to custom backdoors in IT and OT DMZ right before gaining access to the engineering workstation". Enterprise T1021.001 Remote Desktop Protocol and T1078 Valid Accounts are in Mandiant's table (its old T1076 now resolves to T1021.001). The source names the DMZ, not a jump host; likely.
  2. *Workstation (the SIS engineering workstation).* The actor was present "for almost a year before gaining access to the Safety Instrumented System (SIS) engineering workstation". Lateral Movement; T0886 Remote Services is my fit and likely. Verified for the hop.
  3. *Workstation → PLC (the Triconex safety controller), Lateral Movement / Persistence.* T0843 Program Download and T0889 Modify Program: TRITON "affects Triconex Tricon PLCs by modifying in-memory firmware to add additional programming" (AA22-083A). Verified.
  4. *PLC, intended Impact.* T0880 Loss of Safety: the stated capability is "disabling the safety system". Not achieved in the incident; recorded as intent.
- **Confidence:** workstation → PLC verified; the first hop likely.

### I08. Dragonfly 2.0 (2016–2017)
- **Routes:** R05, R13.
- **Sources:** US-CERT TA17-293A (20 October 2017) and TA18-074A (15 March 2018), #1071 and #1072; AA22-083A, #1068.
- **Movement:**
  1. *Jump host (remote access), Initial Access.* T0822 External Remote Services and T0859 Valid Accounts: VPN, RDP and OWA with harvested credentials and no multi-factor authentication; staging through "trusted third-party suppliers". Verified.
  2. *Workstation and servers, Collection.* T0811 Data from Information Repositories: the actors "accessed workstations and servers on a corporate network that contained data output from control systems", taking files such as "SCADA WIRING DIAGRAM.pdf" and "SCADA PANEL LAYOUTS.xlsx". Verified for the step. That these servers stand for a historian is my mapping; likely.
  3. *HMI, Collection (R13).* T0852 Screen Capture: DHS "was able to reconstruct screenshot fragments of a Human Machine Interface (HMI) that the threat actors accessed". Verified that an HMI was accessed; the route by which it was reached is not stated, so R13 is likely.
- **Confidence:** likely for R05 (no historian named); likely for R13.

### I09. XENOTIME probing of electric utilities (2018–2019)
- **Route:** the firewall step of R04 only.
- **Source:** Dragos (14 June 2019), #1088.
- **Movement:**
  1. *Firewall, Reconnaissance.* Enterprise T1595 Active Scanning and Enterprise T1110.004 Credential Stuffing: "probing the networks of electric utility organizations", "attempting to gather information and enumerate network resources", and "attempted authentication with credentials and possible credential 'stuffing'". Verified.
  2. *Beyond:* "none ... has resulted in a known, successful intrusion". No step recorded.
- **Confidence:** verified for the perimeter step only.

### I10. Post Rock Rural Water District, Kansas (March 2019)
- **Route:** R07.
- **Sources:** US Attorney's Office, District of Kansas, indictment release (31 March 2021) and plea release (21 October 2021), #1093 and #1094.
- **Movement:**
  1. *Jump host (the plant's "remote login system"), Initial Access.* T0822 External Remote Services and T0859 Valid Accounts: a former employee, whose job had included "monitoring the plant after hours using a remote login system", used it after resigning. Verified.
  2. *HMI, Execution.* T0823 Graphical User Interface. The releases name the remote login system, not the screen behind it; likely.
  3. *PLC / process, Impact.* T0831 Manipulation of Control: "the remote log in system was used to shut down the plant and turn off one of its filters". Verified for the effect; the PLC as the device acted on is likely.
- **Scope note:** an ex-insider, but over a network remote-access path, not radio; that is why it is kept where Maroochy is not (§4).
- **Confidence:** likely.

### I11. Oldsmar, Florida (February 2021) — contested
- **Route:** R07.
- **Primary source:** CISA/FBI AA21-042A (11 February 2021), #1078. The actors "likely accessed the system by exploiting cybersecurity weaknesses, including poor password security, and an outdated operating system"; TeamViewer "may have been used" but "this cannot be confirmed"; they "used the SCADA system's software to increase the amount of sodium hydroxide". Steps as recorded then: jump host (remote desktop) T0822; HMI T0823; PLC setpoint T0836 Modify Parameter.
- **Later findings (secondary, news):** in 2023 the former city manager called it a "non-event" (Route Fifty, 21 March 2023, #1079), and WFTS reported that "An FBI spokesperson confirmed ... their investigation was not able to confirm the incident was initiated by a cyberintrusion" (11 April 2023, #1080). No official FBI or government document stating this was found. The sheriff's office said its investigation was still open.
- **Confidence:** unconfirmed. It does not back R07 by itself; I10 does.

### I12. Industroyer2 (Ukraine, April 2022)
- **Routes:** R03, R13.
- **Source:** ESET, "Industroyer2: Industroyer reloaded" (12 April 2022), #1063.
- **Movement:**
  1. *Jump host (a Windows host in the ICS network), Execution.* Enterprise T1053.005 Scheduled Task: `108_100.exe` was scheduled for 16:10 UTC on 8 April 2022. ESET does not know how the attackers entered or moved from IT to the ICS network. The jump-host mapping is likely.
  2. *Jump host → RTU (substation devices and protection relays), Impair Process Control.* T1692.001 Unauthorized Message: Command Message: "Industroyer2 only implements the IEC-104 protocol", with eight hard-coded device addresses. Verified.
  3. *HMI (ICS consoles), Inhibit Response Function (R13).* T0809 Data Destruction: CaddyWiper deployed "in the ICS network" and on "the machine where Industroyer2 was executed", to stop operators "from regaining control of the ICS consoles"; T0881 Service Stop for the Solaris wiper. Likely (ESET does not name the machines as HMIs).
- **Confidence:** likely.

### I13. Ukraine power disruption via MicroSCADA (October 2022)
- **Route:** R08.
- **Source:** Mandiant, "Sandworm Disrupts Power in Ukraine Using a Novel Attack Against Operational Technology" (9 November 2023), #1066.
- **Movement:**
  1. *Jump host (a hypervisor), Lateral Movement.* Entry to OT was "through a hypervisor that hosted a supervisory control and data acquisition (SCADA) management instance". How the hypervisor was reached is not known: no fitting technique.
  2. *HMI (the MicroSCADA management instance), Execution.* T0895 Autorun Image ("a.iso" mounted as a virtual CD-ROM set to autorun); T1701.004 Command and Scripting Interpreter: Visual Basic and T1701.002: Windows Command Shell (`lun.vbs`, `n.bat`); T0894 System Binary Proxy Execution (the native `scilc.exe`). Verified.
  3. *HMI → RTU, Impair Process Control / Impact.* T1692.001 Unauthorized Message: Command Message: the instance relays commands "to the substation RTUs"; Mandiant "believe[s] they were probably commands to open circuit breakers"; T0826 Loss of Availability, an unscheduled outage. The route is verified; the breaker commands are likely.
- **Not on the OT route:** CaddyWiper ran across the IT network two days later and "did not impact the hypervisor or the SCADA virtual machine".
- **Confidence:** verified for the route. The post's ATT&CK table was not read verbatim and is not used.

### I14. CyberAv3ngers against Unitronics PLCs (September–November 2023)
- **Route:** R10.
- **Source:** joint advisory AA23-335A (1 December 2023; the copy read is the 18 December 2024 update, from ic3.gov), #1073.
- **Movement:**
  1. *Firewall → PLC, Initial Access / Lateral Movement.* T0883 Internet Accessible Device and T1694.001 Default Credentials: internet-connected Unitronics Vision Series PLCs with integrated HMI, reached with default or no password on "the default TCP port 20256". Verified.
  2. *PLC, Lateral Movement / Persistence.* T0843 Program Download and T0889 Modify Program: "The actors erased the original ladder logic file on the device and downloaded their own". T0892 Change Credential: upload disabled and password-protected. Verified.
  3. *PLC's own screen, Impact.* T0815 Denial of View: a defacement splash page that "prevented operators from reading anything the display screen would normally show". Verified.
- **Scale:** "at least 75 devices, including at least 34 in the WWS Sector". The advisory's own IDs are Enterprise (T1110, T1078.001, T1565.001, T1531, T1499, T1491.001).
- **Confidence:** verified.

### I15. European wastewater facility (October 2023)
- **Route:** R11.
- **Source:** joint advisory AA25-343A (December 2025; read from ASD's copy, whose extracted text shows no date), #1075.
- **Movement:** the advisory names the incident and gives the actors' common method: T0883 Internet Accessible Device via "minimally secured, internet-facing virtual network computing (VNC) connections" to HMI devices, with T1694.001 Default Credentials and T0859 Valid Accounts; T0886 Remote Services (VNC); on the HMI, T0823 Graphical User Interface, "they manipulate available settings from the GUI"; then T0836 Modify Parameter, "arbitrary physical parameter and setpoint changes", and T0878 Alarm Suppression and T0892 Change Credential from its tables.
- **Confidence:** the incident is verified as reported; that it followed the common method step by step is likely, since the per-incident detail was not in the text read.

### I16. Two US dairy farms (November 2023)
- **Route:** R11. **Source:** AA25-343A, #1075. As I15: named in the advisory; steps from its common method. **Confidence:** likely.

### I17. US water and wastewater HMI manipulation (January 2024)
- **Route:** R11.
- **Sources:** joint fact sheet "Defending OT Operations Against Ongoing Pro-Russia Hacktivist Activity" (1 May 2024), #1074; Mandiant, *APT44: Unearthing Sandworm* (17 April 2024), #1076.
- **Movement:**
  1. *Firewall → HMI, Initial Access.* T0883 Internet Accessible Device, T0886 Remote Services, T1694.001 Default Credentials: "Leveraging VNC over Port 5900 to access HMIs by using default credentials and weak passwords". Verified.
  2. *HMI, Execution.* T0823 Graphical User Interface: "unauthorized user remotely manipulating HMIs". Verified.
  3. *HMI → PLC / process, Impair Process Control / Inhibit Response Function / Impact.* T0836 Modify Parameter ("maxed out set points"), T0878 Alarm Suppression ("turned off alarm mechanisms"), T0892 Change Credential ("changed administrative passwords to lock out the WWS operators"), T0831 Manipulation of Control: "water pumps and blower equipment to exceed their normal operating parameters" and "minor tank overflow events". Verified.
- **Mandiant's account:** videos of 17–18 January 2024 claimed "manipulation of human machine interfaces (HMI) controlling operational technology (OT) assets at Polish and U.S. water utilities", and a local official confirmed a "system malfunction" that overflowed a tank, attributed to "vendor software ... that keeps their water systems remotely accessible". Mandiant "cannot independently verify the above claimed intrusion activity or its links to APT44". The fact sheet and Mandiant may describe the same events; they are counted once.
- **Confidence:** verified.

### I18. FrostyGoop, Ukrainian district heating (January 2024)
- **Route:** R10.
- **Source:** Dragos, *FrostyGoop ICS Malware* intel brief (July 2024), #1082.
- **Movement:**
  1. *Firewall (an externally facing router), Initial Access.* T0819 Exploit Public-Facing Application: the adversaries "possibly gained access ... by exploiting an undetermined vulnerability in an externally facing router". The brief names no vendor and no CVE; the city is not named either. Likely.
  2. *Firewall → PLC (the ENCO heating controllers), Initial Access / Impair Process Control.* T0883 Internet Accessible Device ("TCP port 502 was Internet accessible", Dragos at medium confidence; the assets "were not adequately segmented"); T1692.001 Unauthorized Message: Command Message, Modbus writes (function codes 6 and 16) "sent ... directly to the district heating system controllers from adversary hosts". Verified.
  3. *PLC, Inhibit Response Function / Impact.* T1693.001 Modify Firmware: System Firmware, a downgrade to a version "that lacks monitoring capabilities"; T0829 Loss of View; T0826 Loss of Availability, two days without heating for about 600 buildings. Verified.
- **Confidence:** verified for the route (exposure at Dragos's medium confidence).

### I19. Volt Typhoon (2023–2024)
- **Route:** R04.
- **Source:** joint advisory AA24-038A (February 2024; read from ASD's copy, about 40 of 89 thousand characters verbatim), #1095.
- **Movement:**
  1. *Firewall, Initial Access.* T0819 Exploit Public-Facing Application (Enterprise T1190 in the advisory): "commonly exploit vulnerabilities in networking appliances such as those from Fortinet"; the example given is an unpatched FortiGate 300D. Verified.
  2. *Workstation ("a control system"), Lateral Movement.* T0859 Valid Accounts and T0886 Remote Services (Enterprise T1078, T1021.001 in the advisory): in one confirmed compromise, "Volt Typhoon actors moved laterally to a control system and were positioned to move to a second control system". The machine type of "a control system" is not stated; mapping it to a workstation is likely.
- **Confidence:** likely. The advisory describes access and positioning, not any change to a process.

### I20–I22. Canada: water facility, oil and gas tank gauge, grain-drying silo (2025)
- **Route:** R10, with a caveat.
- **Source:** Canadian Centre for Cyber Security, alert AL25-016 (29 October 2025), #1092.
- **Movement:** hacktivists are "increasingly exploiting internet-accessible ICS devices" (T0883). I20: a water facility's pressure values were tampered with, "resulting in degraded service" (T0836 Modify Parameter). I21: an oil and gas company's automated tank gauge was manipulated, "triggering false alarms" (T0836). I22: a grain-drying silo's temperature and humidity were manipulated, "resulting in potentially unsafe conditions" (T0836).
- **Caveat:** the alert names neither the device reached in each case nor the access method. The device could be a controller (R10) or an HMI (R11). They are filed under R10, the simpler route, at likely.
- **Confidence:** the incidents are verified as reported; the route is likely.

## 3. Capabilities that support a route but are not incidents

- **INCONTROLLER / PIPEDREAM (2022).** AA22-103A (#1061) describes tools that compromise a Windows engineering workstation (T0890 Exploitation for Privilege Escalation, through the ASRock driver CVE-2020-15368) and then reach Schneider and OMRON PLCs and OPC UA servers (T0846 Remote System Discovery; T0843 Program Download; T0814 Denial of Service; T1694.001 Default Credentials). Initial access is assumed, and the advisory describes no victim. It agrees with R02's shape but is not counted as an incident.
- **VPNFilter (2018).** Talos (#1084, #1085): malware on SOHO routers and NAS devices, "the majority of them ... connected directly to the internet", with a packet-sniffer module that logs Modbus traffic (T0842 Network Sniffing). Talos names no ICS victim. The Ukrainian chlorine station at Auly is known here only through Dark Reading (#1086); the SBU's own statement was not found. Not counted.

## 4. Screened out

| Incident | Reason |
|---|---|
| Colonial Pipeline 2021, Norsk Hydro 2019, NotPetya 2017 | IT-only: no movement through OT machine types (plan §3). Not researched further |
| Maroochy Shire 2000 | An insider over radio; the testbed has no radio link (plan §3) |
| Fuxnet 2024 | Sensor networks, outside the testbed's machine types (plan §3) |
| EKANS 2020 | Malware, not an incident: Dragos (#1087) lists the HMI and historian processes it kills but names no victim, and calls the one suggested link "circumstantial" |
| IOCONTROL 2023–2024 | The victims are fuel-management terminals, not a testbed machine type, and the text read does not say how they were reached (#1083) |
| Israel water facilities, April 2020 | The INCD alert could not be read (#1090); Kaspersky's account (#1089) says "there have been no official reports of confirmed intrusions" |
| Bremanger dam, Norway, April 2025 | No primary source found; only press and Wikipedia were read (#1096) |
| German steelworks 2014 | The BSI report's passage could not be reached (#1091) |
| Danish energy companies 2023 (SektorCERT) | Considered and not pursued: the free report was not read, so nothing is recorded about it |

## 5. Changes against plan §3

| Plan §3 row | Old position | New position |
|---|---|---|
| workstation → PLC → HMI | Stuxnet | Kept as R01. The HMI leg is likely, not verified: the dossier read does not say what operators saw |
| workstation → PLC | INCONTROLLER 2022 | Kept as R02, backed by Stuxnet. INCONTROLLER is a capability with no incident (§3) |
| jump host → RTU | Industroyer 2016, Industroyer2 2022 | Kept as R03, at likely: ESET names a Windows host in the ICS network, not a jump host |
| firewall → exposed workstation | Xenotime 2019, listed as needing the new connection | Kept as R04, firewall → workstation, on an **existing** connection (D30's firewall → Engineering WS-2 rule). Backed by Volt Typhoon (likely); XENOTIME backs only the firewall step |
| workstation → historian → workstation | Havex/Dragonfly 2014 | Kept as R05, at likely, backed by Dragonfly 2.0. Havex backs only the workstation entry; no source names a historian |
| jump host → switch → PLC | the backup conduit (P5) | **Dropped** (R06): no incident with a readable free primary source. VPNFilter is a capability with no named ICS victim. The testbed's P5 is unchanged (plan §1); see "Decisions needed" |
| jump host → HMI → PLC | Oldsmar 2021 (contested) | Kept as R07, at likely, backed by Post Rock (Kansas) 2019. Oldsmar stays unconfirmed |
| jump host → HMI → RTU | Ukraine 2015, Sandworm 2022 | Kept as R08, verified |
| jump host → workstation → PLC | TRITON 2017 | Kept as R09 |
| firewall → exposed PLC | Unitronics 2023, FrostyGoop 2024, Israeli water 2020, Bowman Dam 2013 | Kept as R10, backed by Unitronics 2023, FrostyGoop 2024 and Canada 2025. Israel 2020 screened out (unreadable). Bowman Dam moved to R12: the SCADA system was reached, no controller was |
| firewall → exposed HMI → PLC | BlackEnergy2 2014 | Kept as R11, backed by the 2023–2024 hacktivist incidents. **BlackEnergy2 corrected** to a new row, R12 |
| *(new)* firewall → exposed HMI | — | **Added** as R12: BlackEnergy2 and Bowman Dam stop at the HMI. Needs the new connection |
| jump host → HMI (wiper, ransomware, screen capture) | CaddyWiper 2022, EKANS 2020, Dragonfly 2.0 2017 | Kept as R13, at likely, backed by Ukraine 2015 (KillDisk), Industroyer2 (CaddyWiper) and Dragonfly 2.0. EKANS screened out (no incident) |
| firewall → historian → HMI | candidate | **Dropped** (R14): no documented incident found. It would also need a historian → HMI connection the testbed lacks |
| Count | at least 20 incidents, about 13 routes | 22 incidents (21 without Oldsmar), 12 routes |

## 6. Unreadable free sources (for you)

Each was tried on 30 November 2026. Where a copy elsewhere was read, it is named.

- ICS-CERT, IR-ALERT-H-16-056-01 (Ukraine 2015): https://cisa.gov/news-events/ics-alerts/ir-alert-h-16-056-01 — cisa.gov refused the automated fetch. Not needed: the E-ISAC/SANS report backs I05.
- AA23-335A on cisa.gov: https://cisa.gov/news-events/cybersecurity-advisories/aa23-335a — refused; the ic3.gov copy was read.
- AA25-343A PDF: https://media.defense.gov/2025/Dec/09/2003840175/-1/-1/0/JOINT_CSA_PRO-RUSSIA_HACKTIVISTS_CONDUCT_ATTACKS_AGAINST_CRITICAL_INFRASTRUCTURE.PDF — refused; ASD's copy was read, but its extracted text lacks the date and the co-sealer list.
- AA24-038A PDF: https://media.defense.gov/2024/Feb/07/2003389935/-1/-1/0/CSA-PRC-COMPROMISE-US-CRITICAL-INFRASTRUCTURE.PDF — refused; ASD's copy was read, partly.
- Israel National Cyber Directorate alert, April 2020: https://www.gov.il/he/departments/publications/reports/scadaalert — refused. Its incident is screened out.
- BSI, *Die Lage der IT-Sicherheit in Deutschland 2014*: https://epflicht.ulb.uni-bonn.de/download/pdf/234670 — the served text ends at p. 25, before §3.3.1 on the steelworks. Its incident is screened out.
- Bremanger dam: no primary source found. Press: https://securityaffairs.com/181143/hacktivism/norway-confirms-dam-intrusion-by-pro-russian-hackers.html ; Anadolu https://aa.com.tr/en/europe/norway-security-service-says-pro-russian-hackers-behind-dam-sabotage/3658521 refused (robots.txt).
- CERT-UA on Industroyer2: https://cert.gov.ua/article/39518 — not tried.
- Partly read (the fetch returned only part verbatim): the Stuxnet dossier's PLC chapters; AA22-083A after p. 17; the Ukraine 2015 report after p. 15; the ATT&CK table in Mandiant's 2022 post. Nothing in the catalogue rests on the unread parts except where a step says "summary only".

Reading any of these in a browser and supplying a printout, as was done for #386–#389, would let a later batch raise the steps that depend on them.
