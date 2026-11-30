"""
Routes and paths per network, 03-tuning-study.md §3-§4 (D51 items 5 and 6).

A route is a sequence of machine letters (plan.json "routes"). Within one route
the same letter is the same machine: R01's W, W, P, P, H uses one workstation
for steps 1-2 and one PLC for steps 3-4, as P1 does, and R05's W, Hs, W returns
to the same workstation, as P4 does. Consecutive steps on different machines
are a move, and a move must use a recorded connection, in either direction
(D30). A letter with "_exposed" needs an exposed machine of that type.

A placement is one assignment of the network's machines to a route's letters
that fits. Placements are listed in machine order (itertools.product over the
machines of each letter, each in asset_id order), so a draw over them is
reproducible.
"""
from __future__ import annotations

from itertools import product

from . import LETTERS, PLAN

ROUTES = {k: v for k, v in PLAN["routes"].items() if k.startswith("R") and isinstance(v, dict)}
ROUTE_IDS = tuple(sorted(ROUTES))
assert ROUTE_IDS == ("R01", "R02", "R03", "R04", "R05", "R07", "R08", "R09", "R10", "R11", "R12", "R13")

# P1-P4's step templates, copied from data/seed.sql (tactic, technique_id,
# technique_name). The self-test checks them against the testbed database.
TEMPLATES = {
    "P1": [("Initial Access", "T1091", "Replication Through Removable Media"),
           ("Execution", "T1203", "Exploitation for Client Execution"),
           ("Lateral Movement", None, "Program download to PLC"),
           ("Impair Process Control", "T0836", "Modify Parameter"),
           ("Impact", "T0832", "Manipulation of View")],
    "P2": [("Initial Access", "T0822", "External Remote Services"),
           ("Execution", None, "IEC-104 protocol-specific module"),
           ("Impair Process Control", "T0836", "Modify Parameter"),
           ("Impair Process Control", "T0806", "Brute Force I/O")],
    "P3": [("Initial Access", None, "External scan / perimeter probe"),
           ("Discovery", None, "Network and remote system enumeration")],
    "P4": [("Initial Access", "T0862", "Supply Chain Compromise"),
           ("Collection", "T0811", "Data from Information Repositories"),
           ("Collection", "T0811", "Data from Information Repositories")],
}

# Path descriptions shown on the cards. R01, R03, R04 and R05 take the testbed
# paths' descriptions (data/seed.sql); the others name the route and its backing
# incidents from 03-attack-catalogue.md §1. Text only: no term of F and no
# measure reads a description.
DESCRIPTIONS = {
    "R01": "Stuxnet-class: engineering-workflow-mediated physical sabotage",
    "R02": "Workstation to PLC: a program download from an engineering workstation (Stuxnet 2010)",
    "R03": "Industroyer2-class: protocol-specific direct grid impact",
    "R04": "Reconnaissance-only: early-detection stress test",
    "R05": "Dragonfly-class: ICS data collection for later operations",
    "R07": "Jump host to HMI to PLC: remote access to an HMI, then process changes (Post Rock 2019; Oldsmar 2021)",
    "R08": "Jump host to HMI to RTU: remote access to an HMI, then commands to field devices (Ukraine 2015; Ukraine 2022)",
    "R09": "Jump host to workstation to PLC: through an engineering workstation to a controller (TRITON 2017)",
    "R10": "Internet-exposed PLC: direct access through the perimeter (Unitronics 2023; FrostyGoop 2024)",
    "R11": "Internet-exposed HMI, then a PLC it polls (US water 2024; European wastewater 2023; US dairy farms 2023)",
    "R12": "Internet-exposed HMI: compromise of the HMI itself (BlackEnergy2 2011-2014; Bowman Avenue Dam 2013)",
    "R13": "Jump host to HMI: wiper or screen capture on an HMI (Ukraine 2015; Industroyer2 2022; Dragonfly 2.0 2017)",
}


def _slots(steps):
    """Distinct letters in order of first appearance, and each step's slot."""
    slots, idx = [], []
    for s in steps:
        if s not in slots:
            slots.append(s)
        idx.append(slots.index(s))
    return slots, idx


def _candidates(net, letter):
    base, _, qual = letter.partition("_")
    t = LETTERS[base]
    ms = [m for m in net["machines"] if m["type"] == t]
    if qual == "exposed":
        ms = [m for m in ms if m["exposed"]]
    elif qual:
        raise ValueError(f"unknown letter qualifier in {letter!r}")
    return [m["asset_id"] for m in ms]


def adjacency(net) -> set[frozenset]:
    return {frozenset((a, b)) for a, b, _ in net["edges"]}


def placements(net, route_id) -> list[tuple[int, ...]]:
    """Every placement of the route on the network, as asset_ids per slot."""
    r = ROUTES[route_id]
    slots, idx = _slots(r["steps"])
    adj = adjacency(net)
    out = []
    for combo in product(*[_candidates(net, s) for s in slots]):
        if len(set(combo)) != len(combo):
            continue
        seq = [combo[i] for i in idx]
        if all(a == b or frozenset((a, b)) in adj for a, b in zip(seq, seq[1:])):
            out.append(combo)
    return out


def _labels(net, route_id, seq):
    """Step labels: P1-P4's templates for R01, R03, R04, R05; otherwise Initial
    Access first, Lateral Movement between, and Impact (HMI or historian last)
    or Impair Process Control (controller last) for the last step, with no
    technique (D51 item 6)."""
    tmpl = ROUTES[route_id].get("template")
    if tmpl:
        return TEMPLATES[tmpl]
    types = {m["asset_id"]: m["type"] for m in net["machines"]}
    last = types[seq[-1]]
    if last in ("PLC", "RTU"):
        final = "Impair Process Control"
    elif last in ("HMI", "Historian"):
        final = "Impact"
    else:
        raise ValueError(f"{route_id}: no declared last-step label for a {last}")
    n = len(seq)
    return [("Initial Access" if i == 0 else final if i == n - 1 else "Lateral Movement", None, None)
            for i in range(n)]


def instantiate(net, route_id, combo, name) -> dict:
    """One path: the route's steps on the placement's machines, with its target."""
    r = ROUTES[route_id]
    slots, idx = _slots(r["steps"])
    seq = [combo[i] for i in idx]
    labels = _labels(net, route_id, seq)
    assert len(labels) == len(seq), route_id
    target = combo[slots.index(r["target"])]
    return {"name": name, "route": route_id, "description": DESCRIPTIONS[route_id], "target": target,
            "steps": [{"asset_id": a, "tactic": t, "technique_id": tid, "technique_name": tn}
                      for a, (t, tid, tn) in zip(seq, labels)]}


def paths_wanted(net) -> int:
    p = PLAN["paths"]
    n_machines = sum(1 for m in net["machines"] if m["type"] != "Attacker")
    return p["per_network_if_machines_at_least_15"] if n_machines >= p["machines_threshold"] else p["per_network"]


def choose_paths(net, draws) -> dict:
    """§4: shuffle the routes that fit, then go round them, each taking one path
    per turn, until n paths or no placement is left."""
    n = paths_wanted(net)
    pls = {r: placements(net, r) for r in ROUTE_IDS}
    fitting = [r for r in ROUTE_IDS if pls[r]]
    draws.shuffle(("route_order",), fitting)
    used = {r: set() for r in fitting}
    seen_machines = {r: set() for r in fitting}
    paths = []
    while len(paths) < n:
        progressed = False
        for r in fitting:
            if len(paths) >= n:
                break
            avail = [c for c in pls[r] if c not in used[r]]
            if not avail:
                continue
            fresh = [c for c in avail if not set(c) & seen_machines[r]]
            combo = draws.pick(("placement", r, len(used[r])), fresh or avail)
            used[r].add(combo)
            seen_machines[r] |= set(combo)
            paths.append(instantiate(net, r, combo, f"T{len(paths) + 1}"))
            progressed = True
        if not progressed:
            break
    return {"paths": paths, "paths_wanted": n, "shortfall": n - len(paths),
            "routes_fitting": sorted(fitting), "route_order": fitting,
            "placements_available": {r: len(pls[r]) for r in ROUTE_IDS}}
