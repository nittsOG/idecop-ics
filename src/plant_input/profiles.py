"""
Profile drafts for a plant (§4.8): a plant-specific copy of the tuning study's
frozen templates (src/tuning/profiles.py, profiles()), with the same texts.

Why a copy (review finding F2, docs/04-plant-input-review.md). The frozen
templates were written for the tuning study's generated networks, which never
hold more than three workstations or three PLCs and always have a workstation
reached from a jump host. On a plant outside that shape the frozen function
raises, and every draft came out blank; and where an asset lacks a machine its
template names, the sentence keeps an empty gap ("Modbus polling by  every
second"). This copy changes only that:
- ordinals go past "third" ("a fourth engineering workstation", then "further");
- a field whose template names a kind of machine the plant does not give that
  asset (no jump host, no HMI polling a PLC, no historian, ...) is left blank,
  as §4.8 says for an asset the templates do not cover, and named in `missing`.
Every text it does write is the frozen template's text. The self-test checks
that it equals the frozen profiles() exactly, with nothing missing, on the
testbed and on all 80 study networks. src/tuning/profiles.py is not changed.
"""
from __future__ import annotations

from src.tuning.profiles import ref, cap, join, _jump_phrase, _EXPOSED

_ORDINAL = {1: "second", 2: "third", 3: "fourth", 4: "fifth", 5: "sixth", 6: "seventh", 7: "eighth",
            8: "ninth", 9: "tenth"}


def _ordinal(i: int) -> str:
    return _ORDINAL.get(i, "further")


def plant_profiles(net) -> tuple[dict[int, dict], dict[int, list[str]]]:
    """({asset_id: {role, runs, routine_activity}}, {asset_id: [fields left blank]})
    for every machine but the Attacker. A field left blank is None."""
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
    out, missing = {}, {}

    def put(m, role, runs, routine, blank=()):
        """Store one asset's texts; the fields in `blank` name a machine the plant lacks."""
        texts = {"role": role, "runs": runs, "routine_activity": routine}
        for k in blank:
            texts[k] = None
        if blank:
            missing[m["asset_id"]] = list(blank)
        out[m["asset_id"]] = texts

    for f in of("Firewall"):
        runs = ("pfSense. It filters traffic between External and the OT DMZ, terminates the remote-access VPN, "
                "and has a web management interface.")
        for i, m in enumerate(exposed):
            runs += (f" {'One' if i == 0 else 'Another'} rule, left over from an earlier setup, lets connections "
                     f"from outside reach {ref(m['name'])} directly; no scheduled traffic uses it.")
        routine = (
            "Unsolicited scans and connection attempts from the internet, all day. VPN logins by engineers on "
            "working days and by vendors in maintenance windows, passed on to "
            f"{join(ref(n) for n in names(J))}. Office users' HTTPS requests passing through to "
            f"{join(ref(n) for n in names(Hs))}, in working hours. Rare configuration changes, made at the "
            "firewall's own console.")
        put(f, "The perimeter firewall between the External zone and the OT DMZ. Its rules are that conduit.",
            runs, routine, blank=() if J and Hs else ("routine_activity",))

    for j in J:
        tools = ["a remote-desktop client", "a web browser"]
        if S:
            tools.append("an SSH client")
        if R:
            tools.append("an IEC-104 maintenance tool")
        ws = outs(j, 'Engineering workstation')
        routine = ("Engineers' remote logins over the VPN through the OT Firewall on working days, and vendors' "
                   f"logins in maintenance windows. Onward remote-desktop sessions to "
                   f"{join(ref(n) for n in ws)}, and dashboard views of "
                   f"{join(ref(n) for n in names(H))}.")
        if R:
            routine += f" The RTU vendor's scheduled IEC-104 maintenance sessions to {join(names(R))}."
        if S:
            routine += (" Rare switch configuration sessions, and the quarterly failover test through "
                        f"{join(ref(n) for n in names(S))}.")
        routine += " Monthly software updates passing through to the plant."
        put(j, ("The plant's entry point for remote work. Engineers and vendors log in here first, then open "
                "sessions into the plant. It also relays software updates into the plant."),
            ("Linux with minimal services: an SSH server for logins, and the tools for onward sessions ("
             + join(tools) + ")."),
            routine, blank=() if ws and H else ("routine_activity",))

    for h in Hs:
        parts = []
        src = ins(h, "HMI")
        if src:
            parts.append(f"Process values arriving from {join(ref(n) for n in src)} every few seconds.")
        ws = ins(h, 'Engineering workstation')
        parts.append(f"Engineers querying trends from {join(ref(n) for n in ws)}, "
                     "in working hours.")
        parts.append("Office users viewing reports through the firewall, in working hours.")
        parts.append(f"A nightly archive job on {ref(h['name'])} itself.")
        put(h, "Stores the plant's process data over time and serves it to engineers and office users.",
            "A time-series database, with a web interface for trends and reports and a data-collection interface.",
            " ".join(parts), blank=() if ws else ("routine_activity",))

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
            role = f"A {_ordinal(i)} engineering workstation in the same zone, " + (
                f"used for {join(prog)}." if prog else "used for engineering work; it programs no controller.")
            runs = f"Windows 10/11 with the same PLC engineering software as {ref(W[0]['name'])}."
            if hist:
                what = (f"{ref(hist[0])}'s trends" if len(hist) == 1
                        else f"the trends of {join(ref(n) for n in hist)}")
                runs += f" Engineers query {what} from it over HTTPS."
        jumps_in = ins(w, "Jump host")
        if not jumps_in and not reached:
            # The template compares this workstation with one reached from a jump host,
            # and the plant has none: leave the routine activity to be written.
            put(w, role, runs, None, blank=("routine_activity",))
            continue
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
        put(w, role, runs, routine)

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
        blank = (() if fwd else ("runs",)) + (() if J else ("routine_activity",))
        put(h, "The operators' screens. They show process values and let operators change setpoints.",
            ("A Node-RED dashboard, served over HTTP. It forwards process values to "
             f"{join(ref(n) for n in fwd)} every few seconds, over OPC UA."),
            routine, blank=blank)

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
        put(p, ("Controls part of the simulated process." if i == 0 else
                f"A {_ordinal(i)} controller of the same kind as {P[0]['name']}, controlling another part of "
                "the simulated process."),
            "OpenPLC.", routine, blank=() if hmi and ws and (J or not S) else ("routine_activity",))

    for r in R:
        hmi = ins(r, "HMI")
        put(r, ("A remote terminal unit at a substation-type site. It reports measurements and operates circuit "
                "breakers on command."),
            "IEC-104 outstation firmware.",
            (f"{cap(join(ref(n) for n in hmi))}'s IEC-104 polling and the RTU's own spontaneous reports, around "
             "the clock. Clock-synchronisation commands from its master, which IEC-104 includes. The RTU "
             f"vendor's scheduled maintenance sessions through {_jump_phrase(J)}."),
            blank=() if hmi and J else ("routine_activity",))

    for s in S:
        put(s, f"A managed switch giving a second network route into the Control LAN, to {join(names(P))}.",
            "Managed-switch firmware with an SSH management interface.",
            (f"Rare administrator configuration sessions through {_jump_phrase(J)}. It carries traffic only in "
             f"the quarterly failover test, when an engineer on {join((ref(n) for n in names(J)), 'or')} "
             f"connects through it to {join(names(P))}."),
            blank=(() if P else ("role",)) + (() if J and P else ("routine_activity",)))
    return out, missing
