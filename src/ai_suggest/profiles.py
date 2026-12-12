"""
Model profiles (D56; docs/04-ai-suggestions-proposal.md §2).

A profile is a named recipe for reaching one model through an OpenAI-compatible
server: the address, the model's name, the NAME of its key, and a few settings.
The list lives in data/ai/profiles.json (ignored by git; IDECOP_AI_PROFILES
names another file). On first use it starts as a copy of the committed
data/ai/profiles.example.json, with no profile active.
"""
from __future__ import annotations

import copy
import hashlib
import ipaddress
import json
import os
import re
import socket
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlsplit

from . import keys

REPO = Path(__file__).resolve().parents[2]
EXAMPLE_PATH = REPO / "data" / "ai" / "profiles.example.json"

ID_RE = re.compile(r"^[a-z0-9][a-z0-9_-]{0,47}$")
COSTS = ("free", "paid", "local")
STRUCTURED = ("json_schema", "json_object", "prompt_only")
TOKEN_PARAMS = ("max_tokens", "max_completion_tokens")
# Keys the request builds itself; extra_body may not replace them.
RESERVED = {"model", "messages", "stream", "response_format", "max_tokens", "max_completion_tokens",
            "temperature", "seed", "n", "api_key", "authorization", "headers"}

DEFAULTS = {
    "label": "", "base_url": "", "model": "", "api_key_env": "", "cost": "free", "on_premises": None,
    "structured_output": "json_schema", "temperature": 0, "seed": 20261211, "max_tokens": 3000,
    "token_param": "max_tokens", "timeout_s": 120, "extra_body": {}, "notes": "",
}
FIELDS = ("id",) + tuple(DEFAULTS)


class ProfileError(ValueError):
    """A profile that cannot be used, worded for a person."""


def profiles_path() -> Path:
    p = os.environ.get("IDECOP_AI_PROFILES")
    return Path(p).expanduser() if p else REPO / "data" / "ai" / "profiles.json"


def onprem_only() -> bool:
    return os.environ.get("IDECOP_AI_ONPREM_ONLY", "").strip().lower() in ("1", "true", "yes", "on")


def host_of(base_url: str) -> str:
    try:
        return urlsplit(base_url).hostname or ""
    except ValueError:
        return ""


def address_is_local(base_url: str) -> bool:
    """127.0.0.0/8, ::1 and localhost are this machine. Anything else, a LAN address
    included, counts as off this machine unless the profile says on_premises: true."""
    h = host_of(base_url).lower()
    if h == "localhost" or h.endswith(".localhost"):
        return True
    try:
        return ipaddress.ip_address(h).is_loopback
    except ValueError:
        return False


def declared_hosts() -> set[str]:
    """Hosts the deployment itself declares on-premises (IDECOP_AI_ONPREM_HOSTS, comma-separated),
    for a site whose own servers have public addresses. Set where the backend starts, not on a screen."""
    return {h.strip().lower() for h in os.environ.get("IDECOP_AI_ONPREM_HOSTS", "").split(",") if h.strip()}


def _inside(ip_text: str) -> bool:
    try:
        ip = ipaddress.ip_address(ip_text.split("%", 1)[0])
    except ValueError:
        return False
    if ip.version == 6 and ip.ipv4_mapped:
        ip = ip.ipv4_mapped
    return ip.is_loopback or ip.is_private or ip.is_link_local


_DNS: dict[str, tuple[float, bool]] = {}


def host_is_inside(host: str) -> bool:
    """A private, loopback or link-local address, or a name that resolves only to such
    addresses (looked up at most once a minute). A public address, or a name that cannot
    be resolved, is not."""
    h = (host or "").lower()
    if not h:
        return False
    try:
        ipaddress.ip_address(h.split("%", 1)[0])
        return _inside(h)
    except ValueError:
        pass
    hit = _DNS.get(h)
    if hit and time.monotonic() - hit[0] < 60:
        return hit[1]
    try:
        addrs = {info[4][0] for info in socket.getaddrinfo(h, None)}
        inside = bool(addrs) and all(_inside(a) for a in addrs)
    except (OSError, UnicodeError):
        inside = False
    _DNS[h] = (time.monotonic(), inside)
    return inside


def on_premises(p: dict) -> bool:
    """Whether a profile's server is on this computer or the plant's own network (D56 item 4).
    This computer's addresses, and hosts the deployment lists in IDECOP_AI_ONPREM_HOSTS, always are.
    A profile marked on-premises by hand counts only if its host is a private address or
    resolves only to private addresses, so a cloud service marked on-premises by mistake still
    needs the off-site tick and is still refused under IDECOP_AI_ONPREM_ONLY (review finding A2).
    A profile marked off-site is off-site."""
    flag = p.get("on_premises")
    if flag is False:
        return False
    url = p.get("base_url", "")
    if address_is_local(url) or host_of(url).lower() in declared_hosts():
        return True
    return bool(flag) and host_is_inside(host_of(url))


def address_inside(base_url: str) -> bool:
    """Whether the address itself is this computer, a private network address or a host the
    deployment lists, whatever the profile's own flag says. Plain http:// may carry a key
    only to such an address (review finding A7)."""
    h = host_of(base_url).lower()
    return address_is_local(base_url) or h in declared_hosts() or host_is_inside(h)


def on_premises_note(p: dict) -> str | None:
    """Why a profile marked on-premises by hand still counts as off-site, in plain words."""
    if p.get("on_premises") is True and not on_premises(p):
        return (f"Marked on-premises, but {host_of(p.get('base_url', ''))} is not a private network address, "
                "so it counts as off-site. A site whose own servers have public addresses lists them in "
                "IDECOP_AI_ONPREM_HOSTS where the backend starts.")
    return None


def _num(value, name, lo, hi, integer=False, allow_none=False):
    if value is None or value == "":
        if allow_none:
            return None
        raise ProfileError(f"{name} is missing.")
    try:
        v = int(value) if integer else float(value)
        if integer and float(value) != int(value):
            raise ValueError
    except (TypeError, ValueError):
        raise ProfileError(f"{name} must be a {'whole ' if integer else ''}number.") from None
    if not lo <= v <= hi:
        raise ProfileError(f"{name} must be between {lo} and {hi}.")
    return v


def validate(raw: dict) -> dict:
    """The profile, cleaned and complete, or ProfileError with a plain reason."""
    if not isinstance(raw, dict):
        raise ProfileError("A profile must be an object.")
    unknown = set(raw) - set(FIELDS) - {"key", "on_premises_effective", "on_premises_note", "host", "last_test"}
    if unknown:
        raise ProfileError(f"Unknown field(s): {', '.join(sorted(unknown))}.")
    p = copy.deepcopy(DEFAULTS)
    p.update({k: v for k, v in raw.items() if k in FIELDS})
    p["id"] = str(raw.get("id") or "").strip()
    if not ID_RE.match(p["id"]):
        raise ProfileError("The short name uses lower-case letters, digits, - and _ (up to 48), "
                           "for example groq-gpt-oss-120b.")
    p["label"] = str(p["label"] or "").strip() or p["id"]
    if len(p["label"]) > 80:
        raise ProfileError("The label is longer than 80 characters.")
    url = str(p["base_url"] or "").strip().rstrip("/")
    try:
        parts = urlsplit(url)
    except ValueError:
        raise ProfileError("The server address is not a valid URL.") from None
    if parts.scheme not in ("http", "https") or not parts.hostname:
        raise ProfileError("The server address must start with http:// or https:// and name a host, "
                           "for example https://api.groq.com/openai/v1.")
    if parts.username or parts.password:
        raise ProfileError("The server address must not contain a user name or password; "
                           "put the key's name in the key field instead.")
    if parts.query or parts.fragment:
        raise ProfileError("The server address must not contain ?… or #…; a key never goes in the address.")
    p["base_url"] = url
    p["model"] = str(p["model"] or "").strip()
    if not p["model"] or len(p["model"]) > 200:
        raise ProfileError("The model name is missing.")
    p["api_key_env"] = str(p["api_key_env"] or "").strip()
    if p["api_key_env"] and not keys.NAME_RE.match(p["api_key_env"]):
        raise ProfileError("The key's name uses letters, digits and underscores only, for example GROQ_API_KEY. "
                           "Put the key itself in the secrets file or the Save key box, never here.")
    if p["cost"] not in COSTS:
        raise ProfileError(f"Cost must be one of {', '.join(COSTS)}.")
    if p["on_premises"] not in (None, True, False):
        raise ProfileError("On-premises must be true, false or empty (worked out from the address).")
    if p["structured_output"] not in STRUCTURED:
        raise ProfileError(f"Answer format must be one of {', '.join(STRUCTURED)}.")
    if p["token_param"] not in TOKEN_PARAMS:
        raise ProfileError(f"The length setting's name must be one of {', '.join(TOKEN_PARAMS)}.")
    p["temperature"] = _num(p["temperature"], "Temperature", 0, 2, allow_none=True)
    p["seed"] = _num(p["seed"], "Seed", 0, 2**31 - 1, integer=True, allow_none=True)
    p["max_tokens"] = _num(p["max_tokens"], "Answer length (max tokens)", 100, 64000, integer=True)
    p["timeout_s"] = _num(p["timeout_s"], "Timeout (seconds)", 5, 1800, integer=True)
    if not isinstance(p["extra_body"], dict):
        raise ProfileError("Extra settings must be a JSON object, for example {\"reasoning_effort\": \"medium\"}.")
    clash = {k for k in p["extra_body"] if str(k).lower() in RESERVED}
    if clash:
        raise ProfileError(f"Extra settings cannot set {', '.join(sorted(clash))}; use the profile's own fields.")
    if len(json.dumps(p["extra_body"])) > 4000:
        raise ProfileError("Extra settings are too long.")
    p["notes"] = str(p["notes"] or "")[:500]
    # Profiles hold no secrets (proposal §3): refuse a key pasted into any of their own fields,
    # which would otherwise reach the profile file, the browser and each run's record (finding A8).
    for field, text in (("server address", p["base_url"]), ("model name", p["model"]), ("label", p["label"]),
                        ("extra settings", json.dumps(p["extra_body"])), ("notes", p["notes"])):
        if keys.looks_like_key(text):
            raise ProfileError(f"The {field} seems to hold an API key. A profile holds only the key's name "
                               "(for example GROQ_API_KEY); save the key itself with Save key.")
    return {k: p[k] for k in FIELDS}


def settings_hash(p: dict) -> str:
    """Fingerprint of a profile's settings: a test counts only for the settings it tested."""
    clean = validate(p)
    return hashlib.sha256(json.dumps(clean, sort_keys=True).encode("utf-8")).hexdigest()[:16]


TEST_FRESH_SECONDS = 15 * 60   # Make active reuses a passing test this recent, of the same settings


def last_test(data: dict, p: dict) -> dict | None:
    """The profile's last Test (from Test or Make active), and whether it still applies."""
    t = (data.get("tests") or {}).get(p["id"])
    if not t:
        return None
    return {**t, "current": t.get("settings") == settings_hash(p)}


def record_test(p: dict, result: dict) -> dict:
    """Keep a Test's outcome beside the profile list, so the screens can show it."""
    first_bad = next((s for s in result.get("steps", []) if not s.get("ok") and not s.get("warning")), None)
    entry = {"ok": bool(result.get("ok")), "at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
             "settings": settings_hash(p), "summary": (first_bad or {}).get("detail") if first_bad else None,
             "seconds_per_card": result.get("seconds_per_card"), "model_reported": result.get("model_reported"),
             "warnings": [s["detail"] for s in result.get("steps", []) if s.get("warning")]}
    data = load()
    if any(x["id"] == p["id"] for x in data["profiles"]):
        data.setdefault("tests", {})[p["id"]] = entry
        save(data)
    return entry


def is_fresh_pass(entry: dict | None) -> bool:
    if not entry or not entry.get("ok") or not entry.get("current"):
        return False
    try:
        age = (datetime.now(timezone.utc) - datetime.fromisoformat(entry["at"])).total_seconds()
    except (KeyError, ValueError):
        return False
    return 0 <= age <= TEST_FRESH_SECONDS


def public(p: dict, data: dict | None = None) -> dict:
    """A profile as the screen sees it: no key, but whether one was found and where, and its last test."""
    lt = last_test(data, p) if data is not None else None
    if lt:
        lt = {k: v for k, v in lt.items() if k != "settings"}
    return {**p, "host": host_of(p["base_url"]), "on_premises_effective": on_premises(p),
            "on_premises_note": on_premises_note(p), "key": keys.status(p.get("api_key_env", "")),
            "last_test": lt}


def _initial() -> dict:
    try:
        data = json.loads(EXAMPLE_PATH.read_text(encoding="utf-8"))
        profiles = [validate(x) for x in data.get("profiles", [])]
    except (OSError, ValueError):
        profiles = []
    return {"active": None, "profiles": profiles, "tests": {}}


def load() -> dict:
    path = profiles_path()
    if not path.exists():
        return _initial()
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as e:
        raise ProfileError(f"{path} could not be read ({e}). Fix or delete it.") from None
    profiles, seen = [], set()
    for x in data.get("profiles", []):
        p = validate(x)
        if p["id"] in seen:
            raise ProfileError(f"{path} has two profiles named {p['id']}.")
        seen.add(p["id"])
        profiles.append(p)
    active = data.get("active")
    tests = data.get("tests") if isinstance(data.get("tests"), dict) else {}
    return {"active": active if active in seen else None, "profiles": profiles,
            "tests": {k: v for k, v in tests.items() if k in seen and isinstance(v, dict)}}


def save(data: dict) -> None:
    path = profiles_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    out = {"active": data.get("active"), "profiles": [validate(p) for p in data["profiles"]]}
    ids = {p["id"] for p in out["profiles"]}
    tests = {k: v for k, v in (data.get("tests") or {}).items() if k in ids}
    if tests:
        out["tests"] = tests
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    os.replace(tmp, path)


def get(data: dict, pid: str) -> dict:
    for p in data["profiles"]:
        if p["id"] == pid:
            return p
    raise LookupError(f"No AI profile named {pid}.")


def active(data: dict | None = None) -> dict | None:
    data = data or load()
    return next((p for p in data["profiles"] if p["id"] == data.get("active")), None)
