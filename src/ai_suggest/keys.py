"""
API keys for model profiles (D56; docs/04-ai-suggestions-proposal.md §3).

A profile names its key (for example GROQ_API_KEY); it never holds the key.
The key is looked up each time a request is made, so adding one needs no
restart:

1. the process environment;
2. a secrets file outside the repository, ~/.idecop/secrets.env (on Windows
   C:\\Users\\<you>\\.idecop\\secrets.env), or the file IDECOP_SECRETS_FILE names.
   It holds lines like GROQ_API_KEY=...

Nothing here returns a key to the browser. save() is write-only, and mask()
removes keys from any text that might be shown or stored.
"""
from __future__ import annotations

import os
import re
from pathlib import Path

NAME_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]{0,63}$")


class KeyError_(ValueError):
    """A key name or value that cannot be used."""


def secrets_path() -> Path:
    p = os.environ.get("IDECOP_SECRETS_FILE")
    return Path(p).expanduser() if p else Path.home() / ".idecop" / "secrets.env"


def _parse(text: str) -> dict:
    out = {}
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        name, value = line.split("=", 1)
        name, value = name.strip(), value.strip()
        if name.startswith("export "):
            name = name[len("export "):].strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in "'\"":
            value = value[1:-1]
        if NAME_RE.match(name) and value:
            out[name] = value
    return out


def read_file() -> dict:
    p = secrets_path()
    try:
        return _parse(p.read_text(encoding="utf-8"))
    except (FileNotFoundError, NotADirectoryError):
        return {}
    except OSError:
        return {}


def lookup(name: str) -> tuple[str | None, str | None]:
    """(key, where it was found): 'environment', 'secrets file', or (None, None)."""
    if not name:
        return None, None
    v = os.environ.get(name)
    if v and v.strip():
        return v.strip(), "environment"
    v = read_file().get(name)
    if v:
        return v, "secrets file"
    return None, None


def status(name: str) -> dict:
    """What the screen may show about a key: its name and where it was found, never its value."""
    if not name:
        return {"name": "", "needed": False, "found": False, "source": None}
    _, source = lookup(name)
    return {"name": name, "needed": True, "found": source is not None, "source": source}


def save(name: str, value: str) -> Path:
    """Write (or replace) one key in the secrets file. Write-only: nothing reads it back out."""
    name = (name or "").strip()
    value = (value or "").strip()
    if not NAME_RE.match(name):
        raise KeyError_("A key name uses letters, digits and underscores only, and does not start with a digit "
                        "(for example GROQ_API_KEY).")
    if not value:
        raise KeyError_("The key is empty.")
    if any(c in value for c in "\r\n\0") or len(value) > 4096:
        raise KeyError_("The key has a line break or is too long; paste the key alone.")
    p = secrets_path()
    p.parent.mkdir(parents=True, exist_ok=True)
    try:
        os.chmod(p.parent, 0o700)
    except OSError:
        pass
    lines = []
    if p.exists():
        for line in p.read_text(encoding="utf-8").splitlines():
            head = line.split("=", 1)[0].strip()
            if head.startswith("export "):
                head = head[len("export "):].strip()
            if head != name:
                lines.append(line)
    lines.append(f"{name}={value}")
    tmp = p.with_name(p.name + ".tmp")
    tmp.write_text("\n".join(lines) + "\n", encoding="utf-8")
    try:
        os.chmod(tmp, 0o600)
    except OSError:
        pass
    os.replace(tmp, p)
    return p


_SHAPES = re.compile(r"(?i)(bearer\s+)[A-Za-z0-9._\-]{8,}|\b(sk|gsk|csk|xai|AIza)[A-Za-z0-9_\-]{12,}")


def mask(text, extra=()) -> str:
    """The text with every known key, and anything shaped like one, replaced by ***."""
    if text is None:
        return ""
    s = str(text)
    known = [v for v in list(extra) + list(read_file().values()) if v and len(v) >= 6]
    for name in {n for n in os.environ if n.endswith(("_API_KEY", "_KEY", "_TOKEN"))}:
        v = os.environ.get(name) or ""
        if len(v) >= 6:
            known.append(v)
    for v in sorted(set(known), key=len, reverse=True):
        s = s.replace(v, "***")
    return _SHAPES.sub(lambda m: (m.group(1) or "") + "***", s)
