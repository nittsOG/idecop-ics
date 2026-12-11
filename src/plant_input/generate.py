"""
generate — the drafts of the specification's §4.7 and §4.8: attack paths from
the catalogue's 12 routes, and operating-profile drafts from the testbed's
texts by type. Both reuse the tuning study's frozen code unchanged
(src/tuning/routes.py, src/tuning/profiles.py).
"""
from __future__ import annotations

import random

from .checks import Plant
from .rules import TYPES

DEFAULT_MAX_PATHS = 30      # §4.7 (D55 item 5)
PATH_SEED = 20261210        # §4.7 (D55 item 5)


def route_net(plant: Plant) -> dict:
    """The plant in the shape the frozen route and profile code reads: machines
    (asset_id in database order, the tuning study's type name, exposure) and
    edges as (source, target, protocol)."""
    ids = {a["name"]: i for i, a in enumerate(plant.assets, start=1)}
    machines = [{"asset_id": ids[a["name"]], "name": a["name"],
                 "type": "Attacker" if a["type"] == "Attacker" else TYPES[a["type"]][1],
                 "exposed": a["exposed"]} for a in plant.assets]
    edges = [(ids[e["from"]], ids[e["to"]], e["protocol"]) for e in plant.edges]
    return {"machines": machines, "edges": edges, "names": {v: k for k, v in ids.items()}}


def select(pls: dict, route_ids, n: int, draws) -> list[tuple[str, tuple]]:
    """03-tuning-study.md §4's round-robin with a cap of n: the fitting routes
    shuffled, each taking one placement per turn, preferring machines its earlier
    paths did not use. The same calls, in the same order, as the frozen
    choose_paths makes on its Draws, so that at the study's n the two agree
    (the self-test checks this)."""
    fitting = [r for r in route_ids if pls[r]]
    draws.shuffle(("route_order",), fitting)
    used = {r: set() for r in fitting}
    seen = {r: set() for r in fitting}
    out = []
    while len(out) < n:
        progressed = False
        for r in fitting:
            if len(out) >= n:
                break
            avail = [c for c in pls[r] if c not in used[r]]
            if not avail:
                continue
            fresh = [c for c in avail if not set(c) & seen[r]]
            combo = draws.pick(("placement", r, len(used[r])), fresh or avail)
            used[r].add(combo)
            seen[r] |= set(combo)
            out.append((r, combo))
            progressed = True
        if not progressed:
            break
    return out


def generate_paths(plant: Plant, max_paths: int = DEFAULT_MAX_PATHS, seed: int = PATH_SEED) -> dict:
    """§4.7: every fitting placement if there are at most max_paths of them,
    otherwise max_paths by the round-robin, shuffled with random.Random(seed)."""
    from src.tuning.routes import ROUTE_IDS, placements, instantiate
    from src.tuning.generator import RandomDraws
    net = route_net(plant)
    pls = {r: placements(net, r) for r in ROUTE_IDS}
    total = sum(len(v) for v in pls.values())
    if total <= max_paths:
        chosen = [(r, c) for r in ROUTE_IDS for c in pls[r]]
        how = f"all {total} fitting placements (at most {max_paths})"
    else:
        chosen = select(pls, ROUTE_IDS, max_paths, RandomDraws(random.Random(seed)))
        how = f"{max_paths} of {total} fitting placements, by the round-robin with random.Random({seed})"
    names = net["names"]
    rows = []
    for k, (r, combo) in enumerate(chosen, start=1):
        p = instantiate(net, r, combo, f"T{k}")
        for s, st in enumerate(p["steps"], start=1):
            rows.append({"path": p["name"], "description": p["description"], "target": names[p["target"]],
                         "step": str(s), "asset": names[st["asset_id"]], "tactic": st["tactic"],
                         "technique_id": st["technique_id"], "technique_name": st["technique_name"], "route": r})
    return {"rows": rows, "how": how, "placements_available": {r: len(pls[r]) for r in ROUTE_IDS},
            "routes_fitting": [r for r in ROUTE_IDS if pls[r]], "max_paths": max_paths, "seed": seed}


# The connection kinds the profile templates describe: the generator's protocol
# table (src/tuning/generator.py, PROTOCOL), by the tuning study's type names.
def _known_kinds():
    from src.tuning.generator import PROTOCOL
    return set(PROTOCOL)


def draft_profiles(plant: Plant) -> dict:
    """§4.8: a draft of each asset's role, software and routine activity from the
    tuning study's templates, with the plant's names filled in. The templates
    see only the eight types and the connection kinds they know; an asset they
    cannot describe gets a blank draft, and a field whose template names a
    machine the plant does not give that asset is left blank (profiles.py,
    the plant-specific copy of the frozen templates; review finding F2).
    Every draft describes the testbed's products and must be edited."""
    from .profiles import plant_profiles
    net = route_net(plant)
    kinds = _known_kinds()
    tname = {m["asset_id"]: m["type"] for m in net["machines"]}
    known_types = {t for t, _ in kinds} | {t for _, t in kinds}
    keep = [m for m in net["machines"] if m["type"] in known_types]
    keep_ids = {m["asset_id"] for m in keep}
    edges, skipped = [], []
    for a, b, p in net["edges"]:
        if a in keep_ids and b in keep_ids and (tname[a], tname[b]) in kinds:
            edges.append((a, b, p))
        else:
            skipped.append(f"{net['names'][a]} → {net['names'][b]}")
    notes = []
    try:
        texts, gaps = plant_profiles({"machines": keep, "edges": edges})
    except Exception as e:      # a topology even the guarded copy cannot describe
        texts, gaps = {}, {}
        notes.append(f"The sample texts could not describe this plant ({type(e).__name__}), so every draft is "
                     "blank: write the profiles yourself.")
    if skipped:
        notes.append("The sample texts do not cover these connections, so the drafts leave them out: "
                     + "; ".join(skipped) + ".")
    rows = []
    for a in plant.assets[1:]:
        aid = next(m["asset_id"] for m in net["machines"] if m["name"] == a["name"])
        t = texts.get(aid)
        rows.append({"name": a["name"], "role": t and t.get("role"), "runs": t and t.get("runs"),
                     "routine_activity": t and t.get("routine_activity")})
    blank = [r["name"] for r in rows if not (r["role"] or r["runs"] or r["routine_activity"])]
    if blank:
        notes.append("No sample text fits these assets, so write their profiles yourself: " + ", ".join(blank) + ".")
    label = {"role": "role", "runs": "what it runs", "routine_activity": "routine activity"}
    partly = [f"{net['names'][aid]} ({', '.join(label[k] for k in ks)})" for aid, ks in gaps.items()]
    if partly:
        notes.append("Some fields were left empty because their sample text mentions a machine this asset has no "
                     "link to in this plant. Write these yourself: " + "; ".join(partly) + ".")
    return {"rows": rows, "notes": notes}
