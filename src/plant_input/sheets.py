"""
The workbook: seven sheets, each a list of rows (dicts of column -> text or
None), read from and written to a folder of CSV files (specification §3).

The same structure travels as JSON between the Plant input screen and the API,
so the screen and the CSV files are two views of one thing.
"""
from __future__ import annotations

import csv
import hashlib
import io
from pathlib import Path

FR = [f"FR{i}" for i in range(1, 8)]

# Sheet -> (required columns, optional columns), in the order they are written.
SHEETS: dict[str, tuple[list[str], list[str]]] = {
    "zones": (["zone", "kind", "purdue_level"], FR),
    "conduits": (["zone_a", "zone_b"], ["description"]),
    "assets": (["name", "type", "zone"], ["purdue_level", "label", "process_share", "detectability", "is_physical"]),
    "connections": (["from", "to"], ["protocol", "outside", "weight"]),
    "plant_facts": (["fact"], []),
    "asset_profiles": (["name", "role", "runs", "routine_activity"], []),
    "paths": (["path", "description", "target", "step", "asset", "tactic"], ["technique_id", "technique_name"]),
}
MAP_SHEETS = ("zones", "conduits", "assets", "connections", "plant_facts")   # needed before `draft`
DRAFTED = ("asset_profiles", "paths")                                        # written by `draft`, needed by `build`


def columns(sheet: str) -> list[str]:
    req, opt = SHEETS[sheet]
    return req + opt


class SheetError(ValueError):
    """A sheet that cannot be read at all (bad encoding, no header row)."""


def not_utf8(sheet: str) -> str:
    return f"{sheet}.csv is not UTF-8. In Excel, save it as 'CSV UTF-8 (Comma delimited)'."


def check_text(text: str, sheet: str) -> None:
    """A sheet sent as text by the browser has already been decoded as UTF-8,
    which turns every byte it cannot read into U+FFFD. Refuse such text, as
    read_folder refuses the file itself (review finding F8)."""
    if "\ufffd" in text:
        raise SheetError(not_utf8(sheet) + " Some characters could not be read.")


def _clean(v):
    if v is None:
        return None
    v = str(v).strip()
    return v or None


def parse_csv(text: str, sheet: str) -> dict:
    """{'header': [...], 'rows': [...]} from one sheet's CSV text. Blank lines
    are skipped; every value is stripped, and a blank value becomes None.
    Also records, for the checks, any column named twice ('duplicate_columns')
    and the rows that hold more filled cells than the header has columns
    ('extra_cells', spreadsheet row numbers), which usually means a comma
    inside a value that has no quotes (review finding F13)."""
    if text.startswith("﻿"):
        text = text[1:]
    reader = csv.reader(io.StringIO(text))
    lines = [r for r in reader]
    lines = [r for r in lines if any(c.strip() for c in r)]
    if not lines:
        raise SheetError(f"{sheet}.csv has no header row")
    header = [h.strip() for h in lines[0]]
    named = [h for h in header if h]
    duplicate = sorted({h for h in named if named.count(h) > 1})
    rows, extra = [], []
    for i, r in enumerate(lines[1:]):
        if any(c.strip() for c in r[len(header):]):
            extra.append(i + 2)
        r = r + [""] * (len(header) - len(r))
        rows.append({h: _clean(v) for h, v in zip(header, r) if h})
    out = {"header": header, "rows": rows}
    if duplicate:
        out["duplicate_columns"] = duplicate
    if extra:
        out["extra_cells"] = extra
    return out


def read_folder(folder: Path) -> dict:
    """The workbook in `folder`: {sheet: {'header', 'rows'}} for every sheet
    present. A missing sheet is simply absent; the checks decide whether that
    matters. Also returns each file's SHA-256 under the key '_sha256'."""
    folder = Path(folder)
    wb, hashes = {}, {}
    for sheet in SHEETS:
        p = folder / f"{sheet}.csv"
        if not p.exists():
            continue
        raw = p.read_bytes()
        hashes[f"{sheet}.csv"] = hashlib.sha256(raw).hexdigest()
        try:
            text = raw.decode("utf-8")
        except UnicodeDecodeError:
            raise SheetError(not_utf8(sheet))
        wb[sheet] = parse_csv(text, sheet)
    wb["_sha256"] = hashes
    return wb


def to_csv(sheet: str, rows: list[dict], header: list[str] | None = None) -> str:
    """One sheet as CSV text, with a byte-order mark so that Excel reads UTF-8."""
    header = header or columns(sheet)
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(header)
    for r in rows:
        w.writerow(["" if r.get(h) is None else r.get(h) for h in header])
    return "﻿" + buf.getvalue()


def write_sheet(folder: Path, sheet: str, rows: list[dict], name: str | None = None,
                header: list[str] | None = None) -> Path:
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    p = folder / (name or f"{sheet}.csv")
    p.write_bytes(to_csv(sheet, rows, header).encode("utf-8"))
    return p


def rows(wb: dict, sheet: str) -> list[dict]:
    return wb.get(sheet, {}).get("rows", []) if sheet in wb else []


def from_json(obj: dict) -> dict:
    """The screen sends {sheet: [row, ...]}; give it the same shape as read_folder."""
    wb = {}
    for sheet in SHEETS:
        if sheet in obj and obj[sheet] is not None:
            rs = [{k: _clean(v) for k, v in r.items()} for r in obj[sheet]]
            wb[sheet] = {"header": columns(sheet), "rows": rs}
    return wb


def to_json(wb: dict) -> dict:
    return {sheet: [{c: r.get(c) for c in columns(sheet)} for r in rows(wb, sheet)]
            for sheet in SHEETS if sheet in wb}
