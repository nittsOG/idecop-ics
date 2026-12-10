"""
The checks of the specification's §5, and the resolved plant they lead to.

analyse(workbook, stage) returns every issue found, each an error (the
importer refuses) or a warning (it goes on), and, when there is no error, the
plant with every rule of §4 applied. `stage` is "draft" (the map sheets only:
zones, conduits, assets, connections, plant facts) or "build" (all seven).

The refusals mirror what Phase D's loaders and the schema already refuse
(src/graph_model: load_graph's conduit rule, load_attack_paths' two-step and
target rules; data/schema.sql's NOT NULL and UNIQUE columns), so a workbook
that passes builds a database those loaders accept.
"""
from __future__ import annotations

from dataclasses import dataclass, field, asdict

from . import rules as R
from .sheets import FR, SHEETS, MAP_SHEETS, DRAFTED, rows


@dataclass
class Issue:
    level: str            # "error" or "warning"
    sheet: str | None
    row: int | None       # the spreadsheet row: the header is row 1
    message: str
    ref: dict = field(default_factory=dict)   # what the screen marks: {"asset": ...}, {"connection": [a, b]}, ...

    def text(self) -> str:
        where = f"{self.sheet}.csv" + (f" row {self.row}" if self.row else "") if self.sheet else "workbook"
        return f"{self.level.upper()}: {where}: {self.message}"


@dataclass
class Plant:
    zones: list[dict]
    conduits: list[dict]
    assets: list[dict]          # the Attacker first, then the workbook's rows
    edges: list[dict]
    facts: list[str]
    profiles: dict              # asset name -> {role, runs, routine_activity}
    paths: list[dict]           # [{name, description, target, steps: [{asset, tactic, technique_id, technique_name}]}]
    defaults: list[dict]        # every value the rules filled in (§4), for the build report


class _Collector:
    def __init__(self):
        self.issues: list[Issue] = []

    def err(self, sheet, row, msg, **ref):
        self.issues.append(Issue("error", sheet, row, msg, ref))

    def warn(self, sheet, row, msg, **ref):
        self.issues.append(Issue("warning", sheet, row, msg, ref))

    @property
    def failed(self):
        return any(i.level == "error" for i in self.issues)


def _num(c, sheet, rown, col, text, lo, hi, parse=float):
    try:
        v = parse(text)
    except (ValueError, ZeroDivisionError):
        c.err(sheet, rown, f"{col} '{text}' is not a number")
        return None
    if not (lo <= v <= hi):
        c.err(sheet, rown, f"{col} {text} is outside {lo}–{hi}")
        return None
    return v


def analyse(wb: dict, stage: str = "build") -> tuple[list[Issue], Plant | None]:
    c = _Collector()
    needed = MAP_SHEETS + (DRAFTED if stage == "build" else ())

    # ---- sheets and columns
    for sheet in needed:
        if sheet not in wb:
            hint = " Run `draft` to get a draft of it." if sheet in DRAFTED else ""
            c.err(sheet, None, f"the sheet {sheet}.csv is missing.{hint}")
    for sheet in SHEETS:
        if sheet not in wb:
            continue
        req, opt = SHEETS[sheet]
        header = wb[sheet].get("header") or []
        for col in req:
            if col not in header:
                c.err(sheet, 1, f"the column '{col}' is missing")
        for col in header:
            if col and col not in req + opt:
                c.warn(sheet, 1, f"the column '{col}' is not used and is ignored")
        for col in wb[sheet].get("duplicate_columns", []):   # review finding F13
            c.err(sheet, 1, f"the column '{col}' is named twice")
        for n in wb[sheet].get("extra_cells", []):
            c.warn(sheet, n, "the row has more cells than the header, and the extra cells are ignored "
                             "(a value with a comma in it needs quotes)")
    if c.failed:
        return c.issues, None

    # ---- zones
    zones, zone_of = [], {}
    for i, r in enumerate(rows(wb, "zones")):
        n = i + 2
        name, kind, pl = r.get("zone"), (r.get("kind") or "").lower() or None, r.get("purdue_level")
        if not name:
            c.err("zones", n, "the zone has no name")
            continue
        if name in zone_of:
            c.err("zones", n, f"the zone '{name}' is listed twice", zone=name)
            continue
        if kind not in R.ZONE_KINDS:
            c.err("zones", n, f"kind must be one of {', '.join(R.ZONE_KINDS)}", zone=name)
        if not pl:
            c.err("zones", n, "purdue_level is blank (write — if none applies)", zone=name)
        frs = [r.get(f) for f in FR]
        vec = None
        if any(frs):
            if not all(frs):
                c.err("zones", n, "give all seven of FR1–FR7, or none", zone=name)
            else:
                try:
                    vec = [int(x) for x in frs]
                except ValueError:
                    c.err("zones", n, "FR1–FR7 must be whole numbers 1–4", zone=name)
                    vec = None
                if vec and not all(1 <= v <= 4 for v in vec):
                    c.err("zones", n, "FR1–FR7 must be whole numbers 1–4", zone=name)
                    vec = None
            if kind == "external" and all(frs):
                c.warn("zones", n, "the external zone's SL-T is not used: it holds only the Attacker node", zone=name)
        z = {"name": name, "kind": kind, "purdue_level": pl, "fr": vec, "row": n}
        zones.append(z)
        zone_of[name] = z
    externals = [z for z in zones if z["kind"] == "external"]
    if len(externals) != 1:
        c.err("zones", None, f"exactly one zone must have kind 'external' (found {len(externals)})")

    # ---- assets
    assets, asset_of = [], {}
    for i, r in enumerate(rows(wb, "assets")):
        n = i + 2
        name, typ, zone = r.get("name"), r.get("type"), r.get("zone")
        if not name:
            c.err("assets", n, "the asset has no name")
            continue
        if name in R.RESERVED_NAMES:
            c.err("assets", n, f"'{name}' is reserved: the importer adds the Attacker node itself", asset=name)
            continue
        if name in asset_of:
            c.err("assets", n, f"the asset '{name}' is listed twice", asset=name)
            continue
        typ = R.canonical_type(typ)          # any case, stored as listed (review finding F14)
        if typ not in R.TYPES:
            c.err("assets", n, f"type must be one of: {', '.join(R.TYPES)}", asset=name)
        elif typ == "Other" and (r.get("label") or "").strip().lower() == "attacker":
            # Review finding F10: an Other asset's label becomes its stored type, and 'Attacker'
            # is the Attacker node's type, which the explanation and the prompt leave out.
            c.err("assets", n, f"the label '{r.get('label')}' is reserved for the Attacker node", asset=name)
        if not zone or zone not in zone_of:
            c.err("assets", n, f"the zone '{zone}' is not in zones.csv", asset=name)
        elif zone_of[zone]["kind"] == "external":
            c.err("assets", n, "no asset may be listed in the external zone: the Attacker node goes there", asset=name)
        share = det = None
        if r.get("process_share"):
            share = _num(c, "assets", n, "process_share", r["process_share"], 0.0, 1.0, R.parse_share)
        if r.get("detectability"):
            det = _num(c, "assets", n, "detectability", r["detectability"], 0.0, 1.0)
        phys = r.get("is_physical")
        if phys is not None and phys not in ("0", "1"):
            c.err("assets", n, "is_physical must be 1 or 0", asset=name)
        a = {"name": name, "type": typ, "zone": zone, "purdue_level": r.get("purdue_level"), "label": r.get("label"),
             "process_share": share, "share_given": r.get("process_share") is not None,
             "detectability_given": det, "is_physical": int(phys) if phys in ("0", "1") else 1, "row": n}
        assets.append(a)
        asset_of[name] = a

    # ---- conduits
    conduits, pairs = [], set()
    for i, r in enumerate(rows(wb, "conduits")):
        n = i + 2
        a, b = r.get("zone_a"), r.get("zone_b")
        bad = False
        for z in (a, b):
            if not z or z not in zone_of:
                c.err("conduits", n, f"the zone '{z}' is not in zones.csv")
                bad = True
        if bad:
            continue
        if a == b:
            c.err("conduits", n, "a conduit joins two different zones")
            continue
        key = frozenset((a, b))
        if key in pairs:
            c.err("conduits", n, f"the conduit {a} – {b} is listed twice", conduit=[a, b])
            continue
        pairs.add(key)
        conduits.append({"zone_a": a, "zone_b": b, "description": r.get("description"), "row": n, "used": False})

    # ---- connections
    edges, seen = [], set()
    perimeter = set()
    conn_rows = rows(wb, "connections")
    for r in conn_rows:
        if r.get("from") == "Outside" and r.get("to") in asset_of and asset_of[r["to"]]["type"] == "Firewall":
            perimeter.add(r["to"])
    for i, r in enumerate(conn_rows):
        n = i + 2
        src, dst = r.get("from"), r.get("to")
        ok = True
        if not src:
            c.err("connections", n, "'from' is blank", connection=[src, dst])
            ok = False
        elif src != "Outside" and src not in asset_of:
            c.err("connections", n, f"'{src}' is not in assets.csv", connection=[src, dst])
            ok = False
        if not dst:
            c.err("connections", n, "'to' is blank", connection=[src, dst])
            ok = False
        elif dst == "Outside":
            c.err("connections", n, "Outside may only be a 'from'", connection=[src, dst])
            ok = False
        elif dst not in asset_of:
            c.err("connections", n, f"'{dst}' is not in assets.csv", connection=[src, dst])
            ok = False
        if not ok:
            continue
        if src == dst:
            c.err("connections", n, "a connection joins two different assets", connection=[src, dst])
            continue
        if (src, dst) in seen:
            c.err("connections", n, f"the connection {src} → {dst} is listed twice", connection=[src, dst])
            continue
        seen.add((src, dst))
        if src == "Outside" and asset_of[dst]["type"] != "Firewall":
            c.err("connections", n, "a connection from Outside must end at a Firewall; mark direct exposure with "
                                    "'outside = yes' on that firewall's connection", connection=[src, dst])
            continue
        if not R.yes_no_valid(r.get("outside")):
            c.err("connections", n, "outside must be yes or blank", connection=[src, dst])
        outside = R.yes(r.get("outside"))
        if outside and src not in perimeter:
            c.err("connections", n, "outside = yes needs a perimeter firewall as 'from' (a Firewall that a "
                                    "connection from Outside reaches)", connection=[src, dst])
        if outside and zone_of.get(asset_of[dst]["zone"], {}).get("kind") == "dmz":
            c.warn("connections", n, f"outside = yes has no effect on {dst}: an asset in a DMZ takes the DMZ's "
                                     "exposure already (D33, A43)", connection=[src, dst])
            outside = False
        w = 1.0
        if r.get("weight"):
            w = _num(c, "connections", n, "weight", r["weight"], 0.0, float("inf"))
        za = externals[0]["name"] if src == "Outside" and externals else asset_of.get(src, {}).get("zone")
        zb = asset_of[dst]["zone"]
        if za and zb and za != zb:
            key = frozenset((za, zb))
            if key not in pairs:
                c.err("connections", n, f"it crosses from zone {za} to zone {zb}, which have no conduit. "
                                        f"Add to conduits.csv: {za},{zb}", connection=[src, dst],
                      missing_conduit=[za, zb])
            else:
                for cd in conduits:
                    if frozenset((cd["zone_a"], cd["zone_b"])) == key:
                        cd["used"] = True
        edges.append({"from": "Attacker" if src == "Outside" else src, "to": dst, "protocol": r.get("protocol"),
                      "weight": w, "outside": outside, "row": n})

    if "connections" in wb and conn_rows and not perimeter:   # review finding F11
        c.warn("connections", None, "no connection comes from Outside, so the Attacker node has no way in and no "
                                    "firewall is a perimeter firewall. Add a row: Outside, then the perimeter firewall")
    if "assets" in wb and not assets and not c.failed:
        c.err("assets", None, "assets.csv lists no assets")
    if "connections" in wb and not edges and not c.failed:
        c.err("connections", None, "connections.csv lists no connections")

    # ---- plant facts
    facts = [r.get("fact") for r in rows(wb, "plant_facts") if r.get("fact")]
    if "plant_facts" in wb and not facts:
        c.err("plant_facts", None, "give at least one plant fact (the template lists five questions)")

    # ---- profiles (build stage)
    profiles = {}
    if stage == "build":
        for i, r in enumerate(rows(wb, "asset_profiles")):
            n = i + 2
            name = r.get("name")
            if not name:
                c.err("asset_profiles", n, "the profile's name is blank")
                continue
            if name not in asset_of:
                c.err("asset_profiles", n, f"'{name}' is not in assets.csv", asset=name)
                continue
            if name in profiles:
                c.err("asset_profiles", n, f"'{name}' has two profiles", asset=name)
                continue
            blank = [k for k in ("role", "runs", "routine_activity") if not r.get(k)]
            if blank:
                c.err("asset_profiles", n, f"{', '.join(blank)} blank: every field needs text", asset=name)
            profiles[name] = {k: r.get(k) for k in ("role", "runs", "routine_activity")}
        for a in assets:
            if a["name"] not in profiles:
                c.err("asset_profiles", None, f"'{a['name']}' has no profile", asset=a["name"])

    # ---- paths (build stage)
    paths = []
    if stage == "build":
        order, by = [], {}
        for i, r in enumerate(rows(wb, "paths")):
            n = i + 2
            p = r.get("path")
            if not p:
                c.err("paths", n, "the step has no path name")
                continue
            if p not in by:
                order.append(p)
                by[p] = {"name": p, "description": r.get("description"), "target": r.get("target"), "steps": [], "row": n}
            P = by[p]
            if r.get("description") != P["description"] or r.get("target") != P["target"]:
                c.err("paths", n, f"{p}: description and target must be the same on every row of the path", path=p)
            try:
                step = int(r.get("step") or "")
            except ValueError:
                c.err("paths", n, f"{p}: step must be a whole number", path=p)
                continue
            if not r.get("asset"):
                c.err("paths", n, f"{p}: step {step} has no asset", path=p)
                continue
            if r.get("asset") == "Attacker":
                c.err("paths", n, f"{p}: the Attacker node cannot be a step; a path starts at the first plant asset "
                                  "it reaches, as P1–P5 do", path=p)
                continue
            if r.get("asset") not in asset_of:
                c.err("paths", n, f"{p}: '{r.get('asset')}' is not in assets.csv", path=p)
                continue
            if not r.get("tactic"):
                c.err("paths", n, f"{p}: every step needs a tactic", path=p)
            P["steps"].append({"step": step, "asset": r["asset"], "tactic": r.get("tactic"),
                               "technique_id": r.get("technique_id"), "technique_name": r.get("technique_name"), "row": n})
        if "paths" in wb and not order:
            c.err("paths", None, "give at least one attack path (run `draft` to generate them)")
        adj = {frozenset((e["from"], e["to"])) for e in edges}
        for p in order:
            P = by[p]
            nums = [s["step"] for s in P["steps"]]
            if len(nums) != len(set(nums)):
                c.err("paths", P["row"], f"{p}: two rows have the same step number", path=p)
            P["steps"].sort(key=lambda s: s["step"])
            seq = [s["asset"] for s in P["steps"]]
            if len(seq) < 2:
                c.err("paths", P["row"], f"{p}: a path needs at least two steps (D33)", path=p)
            if P["target"] not in seq:
                c.err("paths", P["row"], f"{p}: its target '{P['target']}' is not one of its steps (D33, A36)", path=p)
            for x, y in zip(seq, seq[1:]):
                if x != y and frozenset((x, y)) not in adj:
                    c.warn("paths", P["row"], f"{p}: the move {x} → {y} uses no recorded connection (D30)", path=p)
            paths.append(P)

    # ---- warnings on the map
    touched = {e["from"] for e in edges} | {e["to"] for e in edges}
    for a in assets:
        if a["name"] not in touched:
            c.warn("assets", a["row"], f"'{a['name']}' has no connection", asset=a["name"])
    for cd in conduits:
        if not cd["used"]:
            c.warn("conduits", cd["row"], f"no connection crosses the conduit {cd['zone_a']} – {cd['zone_b']}",
                   conduit=[cd["zone_a"], cd["zone_b"]])

    if c.failed:
        return c.issues, None
    return c.issues, _resolve(c, zones, conduits, assets, edges, facts, profiles, paths, externals[0])


def _resolve(c, zones, conduits, assets, edges, facts, profiles, paths, external) -> Plant:
    """Apply §4's rules to a workbook that passed the checks."""
    defaults = []
    zkind = {z["name"]: z["kind"] for z in zones}

    # §4.3 SL-T
    for z in zones:
        z["sl_t"] = z["fr"]
        z["sl_t_default"] = False
        if z["fr"] is None and z["kind"] in R.SLT_DEFAULT:
            z["sl_t"] = list(R.SLT_DEFAULT[z["kind"]])
            z["sl_t_default"] = True
            defaults.append({"what": "SL-T", "zone": z["name"], "value": z["sl_t"],
                             "rule": f"the testbed's declared vector for a {z['kind']} zone (D33, A37)"})
        if z["kind"] == "external":
            z["sl_t"] = None
    used_zones = {a["zone"] for a in assets}
    for z in zones:
        if z["kind"] == "other" and z["sl_t"] is None and z["name"] in used_zones:
            c.warn("zones", z["row"], f"the zone '{z['name']}' has no SL-T, so SL is 0 for its assets", zone=z["name"])

    # §4.5 exposure
    exposed = {e["to"] for e in edges if e["outside"]}

    # §4.4 process share
    any_share = any(a["share_given"] for a in assets)
    ctrl = [a for a in assets if a["type"] in R.CONTROLLERS]
    if not any_share and ctrl:
        for a in ctrl:
            a["process_share"] = 1 / len(ctrl)
        defaults.append({"what": "process share", "value": f"1/{len(ctrl)} for each of "
                         + ", ".join(a["name"] for a in ctrl), "rule": "equal shares over the PLCs and RTUs (D33)"})
    elif any_share:
        for a in ctrl:
            if not a["process_share"]:
                c.warn("assets", a["row"], f"'{a['name']}' is a controller with no process share", asset=a["name"])
        total = sum(a["process_share"] or 0.0 for a in assets)
        if abs(total - 1.0) > 1e-9:
            c.warn("assets", None, f"the process shares add up to {total:.3f}, not 1")

    out_assets = [{"name": "Attacker", "type": "Attacker", "db_type": "Attacker", "zone": external["name"],
                   "purdue_level": external["purdue_level"], "is_physical": 1, "process_share": None,
                   "exposed": False, "detectability": None, "det_source": None, "det_factors": None}]
    for a in assets:
        db_type = R.TYPES[a["type"]][0] or (a["label"] or "Other")
        pl = a["purdue_level"]
        if not pl:
            pl = next(z["purdue_level"] for z in zones if z["name"] == a["zone"])
            defaults.append({"what": "Purdue level", "asset": a["name"], "value": pl, "rule": "the zone's (§4.2)"})
        is_exp = a["name"] in exposed
        if a["type"] == "Other":
            # §3.3, §4.9, §9: an Other asset is never a decoy site, even with a score of its own
            # (review finding F3).
            det, src, factors = None, None, None
            why = "an Other asset is never a decoy site (§3.3)"
            if a["detectability_given"] is not None:
                why += "; its detectability value is ignored"
            c.warn("assets", a["row"], f"'{a['name']}' is not a decoy candidate: {why}", asset=a["name"])
        elif a["detectability_given"] is not None:
            # The analyst's own score (§4.6). Listed in the report's detectability list with
            # source 'given'; it is a value the plant gave, not a default (review finding F17).
            det, src, factors = a["detectability_given"], "given", None
        else:
            det, factors = R.detectability(a["type"], zkind[a["zone"]], is_exp)
            src = "rule" if det is not None else None
            if det is None:
                c.warn("assets", a["row"], f"'{a['name']}' is not a decoy candidate: {factors}", asset=a["name"])
                factors = None
        out_assets.append({"name": a["name"], "type": a["type"], "db_type": db_type, "zone": a["zone"],
                           "purdue_level": pl, "is_physical": a["is_physical"],
                           "process_share": a["process_share"] if a["process_share"] else None,
                           "exposed": is_exp, "detectability": det, "det_source": src, "det_factors": factors,
                           "label": a["label"]})
    return Plant(zones=zones, conduits=conduits, assets=out_assets, edges=edges, facts=facts,
                 profiles=profiles, paths=paths, defaults=defaults)


def issues_json(issues: list[Issue]) -> list[dict]:
    return [asdict(i) for i in issues]
