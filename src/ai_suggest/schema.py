"""
The answer's JSON Schema (D56; docs/04-ai-suggestions-proposal.md §6.1).

It describes exactly the frozen OUTPUT_SHAPE of src/plausibility/prompt.py, so a
server that enforces it can only return an answer of that shape. It is written
within the strictest rules found in the providers' own pages (sources.md #1108,
#1120, #1125): every object lists all its fields as required and allows no
others, nothing nullable except through anyOf below the root, no pattern,
format or length keywords. The prompt itself is unchanged; whatever comes back
still goes through the frozen parse_output() and derive().
"""
from __future__ import annotations

import copy
import hashlib
import json

LEVEL = {"type": "string", "enum": ["Yes", "Mostly Yes", "Mostly No", "No"]}
REASON = {"type": "string"}

CRITERION = {
    "type": "object",
    "properties": {"level": LEVEL, "reason": REASON},
    "required": ["level", "reason"],
    "additionalProperties": False,
}

PATH_ENTRY = {
    "type": "object",
    "properties": {
        "path": {"type": "string"},
        "pattern": {"type": "string", "enum": ["Sweep", "Seek", "Neither"]},
        "level": LEVEL,
        "reason": REASON,
    },
    "required": ["path", "pattern", "level", "reason"],
    "additionalProperties": False,
}

MALICE = {
    "type": "object",
    "properties": {"benign_activity": {"type": "string"}, "level": LEVEL, "reason": REASON},
    "required": ["benign_activity", "level", "reason"],
    "additionalProperties": False,
}

ANSWER_SCHEMA = {
    "type": "object",
    "properties": {
        "feasibility": CRITERION,
        "interaction": {"anyOf": [{"type": "array", "items": PATH_ENTRY}, {"type": "null"}]},
        "intelligence_yield": {"anyOf": [CRITERION, {"type": "null"}]},
        "malice_fidelity": {"anyOf": [MALICE, {"type": "null"}]},
    },
    "required": ["feasibility", "interaction", "intelligence_yield", "malice_fidelity"],
    "additionalProperties": False,
}

SCHEMA_NAME = "plausibility_answer"


def answer_schema() -> dict:
    return copy.deepcopy(ANSWER_SCHEMA)


def schema_sha256() -> str:
    return hashlib.sha256(json.dumps(ANSWER_SCHEMA, sort_keys=True).encode("utf-8")).hexdigest()


def response_format(mode: str, schema: dict | None = None, name: str = SCHEMA_NAME) -> dict | None:
    """The request's response_format for a profile's structured_output setting."""
    if mode == "json_schema":
        return {"type": "json_schema",
                "json_schema": {"name": name, "schema": schema or answer_schema(), "strict": True}}
    if mode == "json_object":
        return {"type": "json_object"}
    return None
