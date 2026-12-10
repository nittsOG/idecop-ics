"""
Stage 2's route-rule paths, 03-tuning-study.md §10 (D51 item 11 (k)). Batch B2b.

For each test network, as many paths as the network has written paths, drawn
with random.Random(52000 + k) uniformly from the loop-free routes at most one
hop longer than the shortest, on the undirected graph without the Attacker
node, from an entry machine (the firewall, a jump host or a workstation) to a
controller (PLC or RTU) or a historian, with no machine repeated. One step per
machine; the target is the last.

Choices the specification leaves open, declared in D52:
- the routes are pooled over every entry-target pair and drawn without
  replacement (rng.sample over the pool in sorted order), so every route is
  equally likely and no path repeats on a network, as no written path does;
- "at most one hop longer than the shortest" is per entry-target pair;
- a network with fewer routes than paths wanted keeps them all, and the
  shortfall is reported.
The paths carry no tactic or technique: Stage 2 is scored by measures only
(its candidates are the path rule, (p)), and no packet is made from them.
Nothing here computes a measure (plan §9).
"""
from __future__ import annotations

import random

import networkx as nx

ENTRY_TYPES = ("Firewall", "Jump host", "Engineering workstation")
TARGET_TYPES = ("PLC", "RTU", "Historian")
SEED_BASE = 52000


def route_graph(rec: dict) -> nx.Graph:
    """The recorded connections without direction, and without the Attacker node."""
    keep = {m["asset_id"] for m in rec["machines"] if m["type"] != "Attacker"}
    u = nx.Graph()
    u.add_nodes_from(sorted(keep))
    u.add_edges_from((a, b) for a, b, _ in rec["edges"] if a in keep and b in keep)
    return u


def routes(rec: dict) -> list[tuple[int, ...]]:
    u = route_graph(rec)
    entries = [m["asset_id"] for m in rec["machines"] if m["type"] in ENTRY_TYPES]
    targets = [m["asset_id"] for m in rec["machines"] if m["type"] in TARGET_TYPES]
    pool = set()
    for e in entries:
        for t in targets:
            if e == t or not nx.has_path(u, e, t):
                continue
            d = nx.shortest_path_length(u, e, t)
            pool.update(tuple(r) for r in nx.all_simple_paths(u, e, t, cutoff=d + 1))
    return sorted(pool)


def stage2_paths(rec: dict, selftest: bool = False) -> dict:
    """Study network k: random.Random(52000 + k). Self-test networks (k >= 90101,
    selftest=True, for the self-tests and timing only): random.Random(k)."""
    k = rec["k"]
    if selftest:
        if k < 90101:
            raise ValueError(f"self-test Stage 2 paths use seeds from 90101, not {k}")
        rng = random.Random(k)
    elif 1 <= k <= 80:
        rng = random.Random(SEED_BASE + k)
    else:
        raise ValueError(f"Stage 2 is drawn for study networks only, not {k}")
    pool = routes(rec)
    n = len(rec["paths"])
    drawn = rng.sample(pool, min(n, len(pool)))
    paths = [{"name": f"S{i}", "asset_sequence": list(r), "length": len(r), "target": r[-1]}
             for i, r in enumerate(drawn, 1)]
    return {"k": k, "paths_wanted": n, "routes_available": len(pool), "shortfall": n - len(paths), "paths": paths}
