"""
Operating-profile templates by machine type (plan §2 (j1), decided by the user:
option A, templates from the testbed's own profile texts, no tokens).

Each template is the testbed's text for that type (data/seed.sql,
asset_profiles), with the names of the machines it mentions filled in from the
network's connections. On the testbed's own topology every template gives the
seed's text exactly; the self-test checks this. Where a generated network has a
case the testbed does not (two jump hosts, an HMI that polls no controller, an
exposed HMI or PLC), the template says it in the testbed's own words; those
choices change only the text on the cards, and are listed in the B2a handoff.
"""
from __future__ import annotations

from .generator import BASE_NAME

PLANT_FACTS = (
    "Operators watch the HMI around the clock. Engineers work weekday day shifts. Vendors connect only in "
    "maintenance windows agreed in advance.",
    "The plant runs no network scans of its own: its network monitoring is passive.",
    "External stands for the company's office network and, beyond it, the internet. The Attacker node is the "
    "only modelled asset there.",
)

_BASES = set(BASE_NAME.values())
_ORDINAL = {1: "second", 2: "third"}
_EXPOSED = (" A firewall rule, left over from an earlier setup, lets connections from outside reach this {what} "
            "directly; no scheduled traffic uses it.")


def ref(name: str) -> str:
    """'the DMZ Jump Host', 'the Historian', but 'PLC-01' and 'Engineering WS-2'."""
    return f"the {name}" if name in _BASES else name


def cap(s: str) -> str:
    return s[:1].upper() + s[1:]


def join(items, conj="and") -> str:
    items = list(items)
    if len(items) <= 1:
        return "".join(items)
    return ", ".join(items[:-1]) + f" {conj} " + items[-1]


def _jump_phrase(jumps) -> str:
    return "the jump host" if len(jumps) == 1 else "the jump hosts"


def profiles(net) -> dict[int, dict]:
    """{asset_id: {role, runs, routine_activity}} for every machine but the Attacker."""
    ms = {m["asset_id"]: m for m in net["machines"]}
    of = lambda t: [m for m in net["machines"] if m["type"] == t]  # noqa: E731
    out_e, in_e = {}, {}
    for a, b, _ in net["edges"]:
        out_e.setdefault(a, []).append(b)
        in_e.setdefault(b, []).append(a)
    outs = lambda m, t: [ms[x]["name"] for x in sorted(out_e.get(m["asset_id"], [])) if ms[x]["type"] == t]  # noqa: E731
    ins = lambda m, t: [ms[x]["name"] for x in sorted(in_e.get(m["asset_id"], [])) if ms[x]["type"] == t]  # noqa: E731
    names = lambda ml: [m["name"] for m in ml]  # noqa: E731

    J, Hs, W = of("Jump host"), of("Historian"), of("Engineering workstation")
    H, P, R, S = of("HMI"), of("PLC"), of("RTU"), of("Backup switch")
    exposed = [m for m in net["machines"] if m["exposed"]]
    out = {}

    for f in of("Firewall"):
        runs = ("pfSense. It filters traffic between External and the OT DMZ, terminates the remote-access VPN, "
                "and has a web management interface.")
        for i, m in enumerate(exposed):
            runs += (f" {'One' if i == 0 else 'Another'} rule, left over from an earlier setup, lets connections "
                     f"from outside reach {ref(m['name'])} directly; no scheduled traffic uses it.")
        out[f["asset_id"]] = {
            "role": "The perimeter firewall between the External zone and the OT DMZ. Its rules are that conduit.",
            "runs": runs,
            "routine_activity": (
                "Unsolicited scans and connection attempts from the internet, all day. VPN logins by engineers on "
                "working days and by vendors in maintenance windows, passed on to "
                f"{join(ref(n) for n in names(J))}. Office users' HTTPS requests passing through to "
                f"{join(ref(n) for n in names(Hs))}, in working hours. Rare configuration changes, made at the "
                "firewall's own console.")}

    for j in J:
        tools = ["a remote-desktop client", "a web browser"]
        if S:
            tools.append("an SSH client")
        if R:
            tools.append("an IEC-104 maintenance tool")
        routine = ("Engineers' remote logins over the VPN through the OT Firewall on working days, and vendors' "
                   f"logins in maintenance windows. Onward remote-desktop sessions to "
                   f"{join(ref(n) for n in outs(j, 'Engineering workstation'))}, and dashboard views of "
                   f"{join(ref(n) for n in names(H))}.")
        if R:
            routine += f" The RTU vendor's scheduled IEC-104 maintenance sessions to {join(names(R))}."
        if S:
            routine += (" Rare switch configuration sessions, and the quarterly failover test through "
                        f"{join(ref(n) for n in names(S))}.")
        routine += " Monthly software updates passing through to the plant."
        out[j["asset_id"]] = {
            "role": ("The plant's entry point for remote work. Engineers and vendors log in here first, then open "
                     "sessions into the plant. It also relays software updates into the plant."),
            "runs": ("Linux with minimal services: an SSH server for logins, and the tools for onward sessions ("
                     + join(tools) + ")."),
            "routine_activity": routine}

    for h in Hs:
        parts = []
        src = ins(h, "HMI")
        if src:
            parts.append(f"Process values arriving from {join(ref(n) for n in src)} every few seconds.")
        parts.append(f"Engineers querying trends from {join(ref(n) for n in ins(h, 'Engineering workstation'))}, "
                     "in working hours.")
        parts.append("Office users viewing reports through the firewall, in working hours.")
        parts.append(f"A nightly archive job on {ref(h['name'])} itself.")
        out[h["asset_id"]] = {
            "role": "Stores the plant's process data over time and serves it to engineers and office users.",
            "runs": "A time-series database, with a web interface for trends and reports and a data-collection interface.",
            "routine_activity": " ".join(parts)}

    reached = [w for w in W if ins(w, "Jump host")]
    for i, w in enumerate(W):
        prog = outs(w, "PLC")
        hist = outs(w, "Historian")
        chain = [x["name"] for x in W[max(i - 1, 0):i + 2] if x is not w]
        if i == 0:
            role = "Where engineers write PLC programs."
            if prog:
                role = (f"Where engineers write PLC programs, download them to {join(prog)} and change "
                        f"{'its' if len(prog) == 1 else 'their'} parameters.")
            runs = "Windows 10/11 with PLC engineering software."
            shared = f"Its project files are shared with {join(ref(n) for n in chain)}" if chain else ""
            query = ""
            if hist:
                what = (f"{ref(hist[0])}'s trends" if len(hist) == 1
                        else f"the trends of {join(ref(n) for n in hist)}")
                query = f"engineers query {what} from it over HTTPS"
            if shared and query:
                runs += f" {shared}, and {query}."
            elif shared or query:
                runs += f" {cap(shared or query)}."
        else:
            role = f"A {_ORDINAL[i]} engineering workstation in the same zone, " + (
                f"used for {join(prog)}." if prog else "used for engineering work; it programs no controller.")
            runs = f"Windows 10/11 with the same PLC engineering software as {ref(W[0]['name'])}."
            if hist:
                what = (f"{ref(hist[0])}'s trends" if len(hist) == 1
                        else f"the trends of {join(ref(n) for n in hist)}")
                runs += f" Engineers query {what} from it over HTTPS."
        jumps_in = ins(w, "Jump host")
        if jumps_in:
            routine = "Engineers' logins, local and remote, on working days."
        else:
            other = ref(reached[0]["name"])
            routine = f"Engineers' local logins on working days, less often than on {other}" + (
                f", mainly when {join(prog)} {'needs' if len(prog) == 1 else 'need'} changes." if prog else ".")
        if prog:
            routine += f" Program downloads and parameter changes to {join(prog)}, in maintenance windows."
            routine += (f" A weekly backup of {prog[0]}'s program, uploaded to this workstation." if len(prog) == 1
                        else f" A weekly backup of the programs of {join(prog)}, uploaded to this workstation.")
        if jumps_in:
            routine += (" Monthly operating-system and engineering-software updates, brought in through "
                        f"{join(ref(n) for n in jumps_in)}.")
        else:
            src = W[i - 1] if i > 0 else W[i + 1]
            routine += (" Project files and monthly operating-system and engineering-software updates, copied "
                        f"from {ref(src['name'])}.")
        if w["exposed"]:
            routine += _EXPOSED.format(what="workstation")
        out[w["asset_id"]] = {"role": role, "runs": runs, "routine_activity": routine}

    for h in H:
        fwd = outs(h, "Historian")
        pl, rt = outs(h, "PLC"), outs(h, "RTU")
        routine = f"Operators at the console around the clock. Engineers viewing the dashboard through {_jump_phrase(J)}."
        if pl and rt:
            routine += f" Replies to its own polling of {join(pl)} every second over Modbus, and of {join(rt)} over IEC-104."
        elif pl:
            routine += f" Replies to its own polling of {join(pl)} every second over Modbus."
        elif rt:
            routine += f" Replies to its own polling of {join(rt)} over IEC-104."
        if h["exposed"]:
            routine += _EXPOSED.format(what="HMI")
        out[h["asset_id"]] = {
            "role": "The operators' screens. They show process values and let operators change setpoints.",
            "runs": ("A Node-RED dashboard, served over HTTP. It forwards process values to "
                     f"{join(ref(n) for n in fwd)} every few seconds, over OPC UA."),
            "routine_activity": routine}

    for i, p in enumerate(P):
        hmi, ws = ins(p, "HMI"), ins(p, "Engineering workstation")
        routine = (f"Modbus polling by {join(ref(n) for n in hmi)} every second, around the clock. Program downloads "
                   f"and parameter changes from {join(ref(n) for n in ws)}, in maintenance windows. A weekly upload "
                   f"of its program to {join(ref(n) for n in ws)}, as a backup.")
        if S:
            routine += (f" Traffic through {join(ref(n) for n in names(S))} only in the quarterly failover test, "
                        f"from {join((ref(n) for n in names(J)), 'or')}.")
        if p["exposed"]:
            routine += _EXPOSED.format(what="PLC")
        out[p["asset_id"]] = {
            "role": ("Controls part of the simulated process." if i == 0 else
                     f"A {_ORDINAL[i]} controller of the same kind as {P[0]['name']}, controlling another part of "
                     "the simulated process."),
            "runs": "OpenPLC.",
            "routine_activity": routine}

    for r in R:
        hmi = ins(r, "HMI")
        out[r["asset_id"]] = {
            "role": ("A remote terminal unit at a substation-type site. It reports measurements and operates circuit "
                     "breakers on command."),
            "runs": "IEC-104 outstation firmware.",
            "routine_activity": (
                f"{cap(join(ref(n) for n in hmi))}'s IEC-104 polling and the RTU's own spontaneous reports, around "
                "the clock. Clock-synchronisation commands from its master, which IEC-104 includes. The RTU "
                f"vendor's scheduled maintenance sessions through {_jump_phrase(J)}.")}

    for s in S:
        out[s["asset_id"]] = {
            "role": f"A managed switch giving a second network route into the Control LAN, to {join(names(P))}.",
            "runs": "Managed-switch firmware with an SSH management interface.",
            "routine_activity": (
                f"Rare administrator configuration sessions through {_jump_phrase(J)}. It carries traffic only in "
                f"the quarterly failover test, when an engineer on {join((ref(n) for n in names(J)), 'or')} "
                f"connects through it to {join(names(P))}.")}
    return out
