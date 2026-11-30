"""
The network generator, 03-tuning-study.md §2 (D51 items 3 and 4).

Every random draw goes through a Draws object, in the order the specification
lists them. RandomDraws makes them with one random.Random; ForcedDraws answers
them from a script, so that the testbed (§2.5) is built by the same code path
as every generated network. A ForcedDraws that is asked a draw its script does
not hold raises, so a script cannot silently fall back to chance.
"""
from __future__ import annotations

import random

from . import PLAN, TYPES

GEN = PLAN["generator"]

# What each type is called in the database (§2.1), its Purdue level as the seed
# records it, and the base of its machine names. Names follow the testbed:
# the first machine of a type has the base name, later ones "-2", "-3"; PLCs are
# numbered PLC-01, PLC-02, ... and RTUs continue the PLC numbering, as PLC-03 (RTU).
ASSET_TYPE = {"Attacker": "Attacker", "Firewall": "Firewall", "Jump host": "Jump Server",
              "Historian": "Historian", "Engineering workstation": "Engineering Workstation",
              "HMI": "HMI", "PLC": "PLC", "RTU": "PLC", "Backup switch": "Switch"}
PURDUE = {"Attacker": "—", "Firewall": "3.5", "Jump host": "3.5", "Historian": "3.5",
          "Engineering workstation": "3", "HMI": "2-3", "PLC": "1-2", "RTU": "1-2", "Backup switch": "1-2"}
BASE_NAME = {"Firewall": "OT Firewall", "Jump host": "DMZ Jump Host", "Historian": "Historian",
             "Engineering workstation": "Engineering WS", "HMI": "HMI", "Backup switch": "Backup Control Switch"}

# Protocols by edge kind, as data/seed.sql records them (D30). The exposed-device
# edges (D51 item 4) carry none, as D30's firewall -> Engineering WS-2 carries none.
PROTOCOL = {
    ("Attacker", "Firewall"): None,
    ("Firewall", "Jump host"): "SSH over VPN",
    ("Firewall", "Historian"): "HTTPS",
    ("Firewall", "Engineering workstation"): None,
    ("Firewall", "HMI"): None,
    ("Firewall", "PLC"): None,
    ("Jump host", "Engineering workstation"): "RDP",
    ("Jump host", "HMI"): "HTTP",
    ("Jump host", "RTU"): "IEC-104",
    ("Jump host", "Backup switch"): "SSH",
    ("Engineering workstation", "Engineering workstation"): "SMB",
    ("Engineering workstation", "PLC"): "S7comm",
    ("HMI", "PLC"): "Modbus",
    ("HMI", "RTU"): "IEC-104",
    ("Backup switch", "PLC"): "Ethernet",
    ("HMI", "Historian"): "OPC UA",
    ("Engineering workstation", "Historian"): "HTTPS",
}


class Draws:
    """The draw interface. `label` names the draw, for ForcedDraws and for errors."""

    def count(self, label, lo: int, hi: int) -> int: raise NotImplementedError
    def coin(self, label, p: float) -> bool: raise NotImplementedError
    def pick(self, label, seq: list): raise NotImplementedError
    def shuffle(self, label, seq: list) -> None: raise NotImplementedError


class RandomDraws(Draws):
    """Draws from one random.Random, in the call order (§2: "uniform" is
    rng.randint for counts and rng.choice for picks; a coin is rng.random() < p)."""

    def __init__(self, rng: random.Random):
        self.rng = rng

    def count(self, label, lo, hi):
        return self.rng.randint(lo, hi)

    def coin(self, label, p):
        return self.rng.random() < p

    def pick(self, label, seq):
        return self.rng.choice(seq)

    def shuffle(self, label, seq):
        self.rng.shuffle(seq)


class ForcedDraws(Draws):
    """Answers every draw from `script`, a dict keyed by label. A pick's answer is
    the machine's name (or, for any other sequence, the item itself)."""

    def __init__(self, script: dict):
        self.script = dict(script)
        self.asked = []

    def _get(self, label):
        if label not in self.script:
            raise KeyError(f"ForcedDraws: no scripted answer for draw {label!r}")
        self.asked.append(label)
        return self.script[label]

    def count(self, label, lo, hi):
        v = self._get(label)
        if not lo <= v <= hi:
            raise ValueError(f"{label}: {v} is outside {lo}-{hi}")
        return v

    def coin(self, label, p):
        return bool(self._get(label))

    def pick(self, label, seq):
        want = self._get(label)
        for item in seq:
            if item == want or (isinstance(item, dict) and item.get("name") == want):
                return item
        raise ValueError(f"{label}: {want!r} is not among the choices")

    def shuffle(self, label, seq):
        order = self._get(label)
        if sorted(order) != sorted(seq):
            raise ValueError(f"{label}: scripted order is not a permutation of the list")
        seq[:] = list(order)

    def unused(self):
        return sorted(set(self.script) - set(self.asked), key=str)


def network_rng(k: int) -> random.Random:
    """§2: study network k (1-80) uses random.Random(50000 + k); self-test and
    trial networks (k >= 90001) use random.Random(k)."""
    lo = PLAN["networks"]["selftest_seeds_from"]
    if k >= lo:
        return random.Random(k)
    if 1 <= k <= PLAN["networks"]["total"]:
        return random.Random(50000 + k)
    raise ValueError(f"network {k}: study networks are 1-{PLAN['networks']['total']}, self-tests {lo} on")


def _names(counts: dict) -> list[tuple[str, str]]:
    """(type, name) for every machine, in the machine order of §2.4."""
    out = [("Attacker", "Attacker")]
    n_plc = counts["PLC"]
    for t in TYPES:
        if t == "PLC":
            out += [(t, f"PLC-{i:02d}") for i in range(1, n_plc + 1)]
        elif t == "RTU":
            out += [(t, f"PLC-{n_plc + i:02d} (RTU)") for i in range(1, counts[t] + 1)]
        else:
            base = BASE_NAME[t]
            out += [(t, base if i == 1 else f"{base}-{i}") for i in range(1, counts[t] + 1)]
    return out


def build_topology(draws: Draws) -> dict:
    """Machines and connections, §2.1-§2.4, in the specification's draw order.

    Returns a dict: machines (list of dicts in asset_id order, asset_id from 1),
    edges (list of (source_id, target_id, protocol), in rule order) and exposed
    (asset_ids of exposed machines)."""
    counts = {}
    for t in TYPES:
        lo, hi = GEN["machines"][t]
        counts[t] = draws.count(("count", t), lo, hi)

    machines = []
    for i, (t, name) in enumerate(_names(counts), 1):
        machines.append({"asset_id": i, "name": name, "type": t, "zone": GEN["zones"][t],
                         "asset_type": ASSET_TYPE[t], "purdue_level": PURDUE[t]})
    by_type = {t: [m for m in machines if m["type"] == t] for t in ("Attacker",) + TYPES}
    F = by_type["Firewall"][0]
    J, Hs, W = by_type["Jump host"], by_type["Historian"], by_type["Engineering workstation"]
    H, P, R, S = by_type["HMI"], by_type["PLC"], by_type["RTU"], by_type["Backup switch"]

    edges, exposed = [], set()

    def edge(a, b):
        edges.append((a["asset_id"], b["asset_id"], PROTOCOL[(a["type"], b["type"])]))

    # 1. Attacker -> firewall.
    edge(by_type["Attacker"][0], F)
    # 2. Firewall -> every jump host; firewall -> every historian.
    for j in J:
        edge(F, j)
    for h in Hs:
        edge(F, h)
    # 3. Leftover workstation rule.
    if draws.coin(("leftover",), GEN["p_leftover_workstation_rule"]):
        w = draws.pick(("leftover_pick",), W)
        edge(F, w)
        exposed.add(w["asset_id"])
    # 4. Exposed-device rule (D51 item 4): HMI, then independently PLC.
    if draws.coin(("exposed_hmi",), GEN["p_exposed_hmi"]):
        h = draws.pick(("exposed_hmi_pick",), H)
        edge(F, h)
        exposed.add(h["asset_id"])
    if draws.coin(("exposed_plc",), GEN["p_exposed_plc"]):
        p = draws.pick(("exposed_plc_pick",), P)
        edge(F, p)
        exposed.add(p["asset_id"])
    # 5. Each jump host -> each workstation with probability 1/2; at least one.
    for j in J:
        got = [w for w in W if draws.coin(("jw", j["name"], w["name"]), GEN["p_jumphost_workstation_pair"])]
        if not got:
            got = [draws.pick(("jw_fallback", j["name"]), W)]
        for w in got:
            edge(j, w)
    # 6. Each jump host -> every HMI, every RTU, every switch.
    for j in J:
        for x in H + R + S:
            edge(j, x)
    # 7. Workstations in a chain.
    for a, b in zip(W, W[1:]):
        edge(a, b)
    # 8. Each PLC is programmed by one workstation.
    for p in P:
        edge(draws.pick(("programs", p["name"]), W), p)
    # 9. Each controller (PLCs, then RTUs) is polled by one HMI.
    for c in P + R:
        edge(draws.pick(("polls", c["name"]), H), c)
    # 10. Every switch -> every PLC.
    for s in S:
        for p in P:
            edge(s, p)
    # 11. Each HMI forwards to one historian.
    for h in H:
        edge(h, draws.pick(("forwards", h["name"]), Hs))
    # 12. Each historian is queried by one workstation.
    for h in Hs:
        edge(draws.pick(("queried_by", h["name"]), W), h)

    det = GEN["detectability"]
    n_controllers = len(P) + len(R)
    for m in machines:
        m["exposed"] = m["asset_id"] in exposed
        if m["type"] == "Attacker":
            m["detectability"] = None
        else:
            d = det[m["type"]]
            m["detectability"] = d if not isinstance(d, dict) else d["exposed" if m["exposed"] else "unexposed"]
        # Damage (D33): equal shares of the simulated process over the controllers.
        m["process_share"] = 1.0 / n_controllers if m["type"] in ("PLC", "RTU") else None
    return {"counts": counts, "machines": machines, "edges": edges, "exposed": sorted(exposed)}


# §2.5: the testbed's draws. Counts (1, 1, 1, 2, 1, 2, 1, 1); the leftover rule to the
# second workstation; neither exposed device; the jump host to the first workstation
# only; the testbed's picks in rules 8-12.
TESTBED_SCRIPT = {
    ("count", "Firewall"): 1, ("count", "Jump host"): 1, ("count", "Historian"): 1,
    ("count", "Engineering workstation"): 2, ("count", "HMI"): 1, ("count", "PLC"): 2,
    ("count", "RTU"): 1, ("count", "Backup switch"): 1,
    ("leftover",): True, ("leftover_pick",): "Engineering WS-2",
    ("exposed_hmi",): False, ("exposed_plc",): False,
    ("jw", "DMZ Jump Host", "Engineering WS"): True, ("jw", "DMZ Jump Host", "Engineering WS-2"): False,
    ("programs", "PLC-01"): "Engineering WS", ("programs", "PLC-02"): "Engineering WS-2",
    ("polls", "PLC-01"): "HMI", ("polls", "PLC-02"): "HMI", ("polls", "PLC-03 (RTU)"): "HMI",
    ("forwards", "HMI"): "Historian",
    ("queried_by", "Historian"): "Engineering WS",
}


def testbed_topology() -> tuple[dict, ForcedDraws]:
    d = ForcedDraws(TESTBED_SCRIPT)
    return build_topology(d), d


def generate(k: int) -> dict:
    """Network k: topology, then paths (§4), from one generator, in that order."""
    from .routes import choose_paths
    draws = RandomDraws(network_rng(k))
    net = build_topology(draws)
    net["k"] = k
    net.update(choose_paths(net, draws))
    return net
