"""
The fixed lists and the rules of the specification's §3-§4: asset types, zone
kinds, the SL-T defaults (D33, A37), and Filter 2 detectability by the rubric's
rule (02-detectability-rubric.md §2; D33, A43).
"""
from __future__ import annotations

import json
from fractions import Fraction

ZONE_KINDS = ("external", "dmz", "supervisory", "control", "other")

# Workbook type -> how the testbed's database stores it (src/tuning/generator.py,
# ASSET_TYPE) and the tuning study's name for it (src/tuning, TYPES), which the
# frozen route and profile code reads. `Other` is map-only (§3.3).
TYPES = {
    "Firewall": ("Firewall", "Firewall"),
    "Jump host": ("Jump Server", "Jump host"),
    "Historian": ("Historian", "Historian"),
    "Engineering workstation": ("Engineering Workstation", "Engineering workstation"),
    "HMI": ("HMI", "HMI"),
    "PLC": ("PLC", "PLC"),
    "RTU": ("PLC", "RTU"),
    "Switch": ("Switch", "Backup switch"),
    "Other": (None, "Other"),
}
CONTROLLERS = ("PLC", "RTU")
_TYPE_BY_LOWER = {t.lower(): t for t in TYPES}


def canonical_type(text):
    """The listed spelling of a type given in any case ('plc' -> 'PLC'), as the
    zone kind is read in any case (review finding F14); anything else as given."""
    return _TYPE_BY_LOWER.get((text or "").strip().lower(), text)
RESERVED_NAMES = ("Attacker", "Outside")

# SL-T defaults by zone kind: the testbed's declared vectors (data/seed.sql; D33, A37).
SLT_DEFAULT = {
    "dmz": [3, 3, 3, 2, 3, 2, 1],
    "supervisory": [3, 4, 3, 2, 3, 2, 3],
    "control": [4, 4, 4, 2, 3, 3, 4],
}

# Filter 2 (02-detectability-rubric.md §2): E by zone kind, 0.9 when exposed (D33, A43, G2-B);
# P_req and A by type, from the rubric's scored anchors (§3; D33, A43, G1-B).
EXPOSURE = {"dmz": 0.9, "supervisory": 0.5, "control": 0.2}
EXPOSED_E = 0.9
ANCHORS = {   # type: (P_req, A)
    "Firewall": (0.7, 0.7),
    "Jump host": (0.6, 0.5),
    "Historian": (0.5, 0.6),
    "Engineering workstation": (0.6, 0.6),
    "HMI": (0.7, 0.7),
    "PLC": (0.9, 0.9),
    "RTU": (0.9, 0.9),
    "Switch": (0.9, 0.7),
}
W_E, W_P, W_A = 0.4, 0.3, 0.3


def detectability(asset_type: str, zone_kind: str, exposed: bool):
    """(risk, factors) by the rule, or (None, reason) when the rule gives none."""
    if asset_type not in ANCHORS:
        return None, f"no Filter 2 anchor for type {asset_type}"
    if exposed:
        e = EXPOSED_E
    elif zone_kind in EXPOSURE:
        e = EXPOSURE[zone_kind]
    else:
        return None, f"no exposure value for a zone of kind {zone_kind}"
    p, a = ANCHORS[asset_type]
    return round(W_E * e + W_P * p + W_A * a, 2), {"E": e, "P_req": p, "A": a}


def sl_t_text(vec) -> str | None:
    """As the seed writes it: '[3,3,3,2,3,2,1]'."""
    return json.dumps(vec, separators=(",", ":")) if vec else None


def parse_share(text: str) -> float:
    """A number or a fraction such as 1/3. Raises ValueError."""
    if "/" in text:
        return float(Fraction(text.replace(" ", "")))
    return float(text)


def yes(text) -> bool:
    return (text or "").strip().lower() in ("yes", "y", "true", "1")


def yes_no_valid(text) -> bool:
    return text is None or text.strip().lower() in ("yes", "y", "true", "1", "no", "n", "false", "0")
