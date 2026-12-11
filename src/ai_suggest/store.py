"""
The AI run history in a plant's own database, and the rules for putting a run's
answers on the cards (D56; docs/04-ai-suggestions-proposal.md §7).

data/schema.sql is frozen, so the three tables are defined here and created in a
plant's database only when it first uses Generate. The testbed's database never
gets them (D56 item 5).

The apply rules are D26's import rules (scripts/import_plausibility_scores.py),
carried over:
1. a confirmed card keeps the suggestion it was confirmed against; a newer
   answer stays in the history only;
2. a confirmed card with no suggestion (scored by hand) gets the AI's answer
   beside the reviewer's, which records what the AI would have said and changes
   none of the reviewer's answers;
3. a card whose facts changed since the answer was made (D30's context hash)
   gets nothing from it;
4. an open card the run could not score is left with no suggestion, so an older
   answer cannot pre-fill it. A card where the run stopped on a profile error (a
   refused key, an unknown model or a refused setting) was never answered by the
   model, so it keeps what it had, like the cards the run never reached (review
   finding A4).
A blind card (D26) is never touched; plants have none (D55).
"""
from __future__ import annotations

import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

from src.plausibility import KEYS, check_sequence
from src.plausibility.prompt import asset_context, context_hash

AI_COLS = [f"ai_suggested_{k}" for k in KEYS]

TABLES_SQL = f"""
CREATE TABLE IF NOT EXISTS ai_runs (
    run_id                  INTEGER PRIMARY KEY AUTOINCREMENT,
    started_at              TEXT NOT NULL,
    finished_at             TEXT,
    status                  TEXT NOT NULL CHECK (status IN ('running','done','failed','cancelled','interrupted')),
    scope                   TEXT NOT NULL CHECK (scope IN ('generate','retry')),
    profile_id              TEXT NOT NULL,
    profile_label           TEXT NOT NULL,
    profile_json            TEXT NOT NULL,   -- the profile as used; it never holds a key
    key_source              TEXT,            -- 'environment', 'secrets file' or NULL; never the key
    host                    TEXT NOT NULL,
    on_premises             INTEGER NOT NULL CHECK (on_premises IN (0,1)),
    model                   TEXT NOT NULL,
    model_reported          TEXT,
    system_prompt_sha256    TEXT NOT NULL,
    schema_sha256           TEXT,
    repo_commit             TEXT,
    cloud_warning_accepted  INTEGER NOT NULL DEFAULT 0 CHECK (cloud_warning_accepted IN (0,1)),
    n_cards                 INTEGER NOT NULL DEFAULT 0,
    n_done                  INTEGER NOT NULL DEFAULT 0,
    n_ok                    INTEGER NOT NULL DEFAULT 0,
    n_failed                INTEGER NOT NULL DEFAULT 0,
    n_applied               INTEGER NOT NULL DEFAULT 0,
    message                 TEXT
);
CREATE TABLE IF NOT EXISTS ai_run_items (
    run_id             INTEGER NOT NULL REFERENCES ai_runs(run_id),
    asset_id           INTEGER NOT NULL,
    asset_name         TEXT NOT NULL,
    context_sha256     TEXT NOT NULL,
    status             TEXT NOT NULL CHECK (status IN ('ok','failed')),
    {", ".join(f"{c} TEXT" for c in AI_COLS)},
    ai_reasoning       TEXT,
    notes              TEXT,
    error              TEXT,
    attempts           INTEGER,
    raw_output         TEXT,
    finish_reason      TEXT,
    elapsed_seconds    REAL,
    prompt_tokens      INTEGER,
    completion_tokens  INTEGER,
    model_reported     TEXT,
    generated_at       TEXT NOT NULL,
    applied            TEXT,
    PRIMARY KEY (run_id, asset_id)
);
CREATE TABLE IF NOT EXISTS ai_card_source (
    asset_id    INTEGER PRIMARY KEY,
    asset_name  TEXT NOT NULL,
    run_id      INTEGER NOT NULL REFERENCES ai_runs(run_id)
);
"""


def now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def connect(db: Path) -> sqlite3.Connection:
    conn = sqlite3.connect(db, timeout=30)
    conn.row_factory = sqlite3.Row
    return conn


def has_tables(conn) -> bool:
    return conn.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='ai_runs'").fetchone() is not None


def ensure_tables(conn) -> None:
    conn.executescript(TABLES_SQL)


def mark_interrupted(conn, active_ids=()) -> int:
    """A run left 'running' by a backend that stopped is marked interrupted."""
    if not has_tables(conn):
        return 0
    q = "UPDATE ai_runs SET status='interrupted', finished_at=?, message=? WHERE status='running'"
    args = [now(), "The backend stopped during this run; its answers were not put on the cards."]
    if active_ids:
        q += f" AND run_id NOT IN ({','.join('?' * len(active_ids))})"
        args += list(active_ids)
    n = conn.execute(q, args).rowcount
    conn.commit()
    return n


def cards_for(conn, scope: str) -> list[int]:
    """'generate': every card not yet confirmed, and every confirmed card that has no
    suggestion (rule 2). 'retry': every card that has no suggestion now. Blind cards never."""
    rows = conn.execute(f"""
        SELECT cl.asset_id, cl.human_confirmed, cl.blind_first, cl.ai_model,
               {", ".join("cl." + c for c in AI_COLS)}
        FROM candidate_locations cl JOIN assets a ON a.asset_id = cl.asset_id
        WHERE a.asset_type <> 'Attacker' ORDER BY cl.asset_id""").fetchall()
    out = []
    for r in rows:
        if r["blind_first"]:
            continue
        has = bool(r["ai_model"]) or any(r[c] for c in AI_COLS)
        if scope == "retry":
            if not has:
                out.append(r["asset_id"])
        elif not r["human_confirmed"] or not has:
            out.append(r["asset_id"])
    return out


def insert_run(conn, **fields) -> int:
    cols = ", ".join(fields)
    cur = conn.execute(f"INSERT INTO ai_runs ({cols}) VALUES ({', '.join('?' * len(fields))})", tuple(fields.values()))
    conn.commit()
    return cur.lastrowid


def update_run(conn, run_id: int, **fields) -> None:
    conn.execute(f"UPDATE ai_runs SET {', '.join(k + ' = ?' for k in fields)} WHERE run_id = ?",
                 (*fields.values(), run_id))
    conn.commit()


def insert_item(conn, run_id: int, item: dict) -> None:
    cols = ["run_id"] + list(item)
    conn.execute(f"INSERT OR REPLACE INTO ai_run_items ({', '.join(cols)}) VALUES ({', '.join('?' * len(cols))})",
                 (run_id, *item.values()))
    conn.commit()


def apply_run(conn, run_id: int, leave=()) -> dict:
    """Put a finished run's answers on the cards, by the four rules above, in one transaction.
    `leave` names cards where the run stopped on a profile error; they are left as they were.
    The transaction takes the write lock before its first read (BEGIN IMMEDIATE), so a card
    confirmed meanwhile on Screen 3 waits for it instead of making it fail (finding A3)."""
    leave = set(leave or ())
    counts = {"applied": 0, "filled": 0, "kept": 0, "changed": 0, "cleared": 0, "not_applied": 0}
    items = conn.execute("SELECT * FROM ai_run_items WHERE run_id = ? ORDER BY asset_id", (run_id,)).fetchall()
    run = conn.execute("SELECT * FROM ai_runs WHERE run_id = ?", (run_id,)).fetchone()
    tag = f"{run['model_reported'] or run['model']} via {run['profile_id']} (run {run_id})"
    try:
        conn.commit()
        conn.execute("BEGIN IMMEDIATE")
        for it in items:
            aid = it["asset_id"]
            card = conn.execute("SELECT * FROM candidate_locations WHERE asset_id = ?", (aid,)).fetchone()
            name = conn.execute("SELECT name FROM assets WHERE asset_id = ?", (aid,)).fetchone()
            if aid in leave:
                verdict, key = ("not applied: the run stopped here on a profile error before the model answered, "
                                "so the card keeps what it had"), "not_applied"
            elif card is None or name is None or name[0] != it["asset_name"]:
                verdict, key = "not applied: the card no longer exists", "changed"
            elif card["blind_first"]:
                verdict, key = "not applied: blind card", "not_applied"
            elif context_hash(asset_context(conn, aid)) != it["context_sha256"]:
                verdict, key = "not applied: the card's facts changed during the run", "changed"
            else:
                has = bool(card["ai_model"]) or any(card[c] for c in AI_COLS)
                if card["human_confirmed"] and has:
                    verdict, key = "kept: you had confirmed this card against an earlier suggestion", "kept"
                elif it["status"] == "ok":
                    levels = check_sequence({k: it[f"ai_suggested_{k}"] for k in KEYS})
                    conn.execute(f"""UPDATE candidate_locations SET {", ".join(c + " = ?" for c in AI_COLS)},
                                     ai_reasoning = ?, ai_model = ? WHERE asset_id = ?""",
                                 (*levels, it["ai_reasoning"], tag, aid))
                    conn.execute("INSERT OR REPLACE INTO ai_card_source (asset_id, asset_name, run_id) VALUES (?,?,?)",
                                 (aid, it["asset_name"], run_id))
                    if card["human_confirmed"]:
                        verdict, key = "filled beside your answers (card scored by hand)", "filled"
                    else:
                        verdict, key = "applied", "applied"
                elif not card["human_confirmed"]:
                    conn.execute(f"""UPDATE candidate_locations SET {", ".join(c + " = NULL" for c in AI_COLS)},
                                     ai_reasoning = NULL, ai_model = NULL WHERE asset_id = ?""", (aid,))
                    conn.execute("DELETE FROM ai_card_source WHERE asset_id = ?", (aid,))
                    verdict, key = "cleared: no usable answer, so no suggestion is shown", "cleared"
                else:
                    verdict, key = "not applied: no usable answer", "not_applied"
            counts[key] += 1
            conn.execute("UPDATE ai_run_items SET applied = ? WHERE run_id = ? AND asset_id = ?", (verdict, run_id, aid))
        conn.execute("UPDATE ai_runs SET n_applied = ? WHERE run_id = ?", (counts["applied"] + counts["filled"], run_id))
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    return counts


RUN_PUBLIC = ("run_id", "started_at", "finished_at", "status", "scope", "profile_id", "profile_label", "host",
              "on_premises", "model", "model_reported", "cloud_warning_accepted", "n_cards", "n_done", "n_ok",
              "n_failed", "n_applied", "message", "key_source", "repo_commit")


def list_runs(conn) -> list[dict]:
    if not has_tables(conn):
        return []
    return [{k: r[k] for k in RUN_PUBLIC}
            for r in conn.execute("SELECT * FROM ai_runs ORDER BY run_id DESC").fetchall()]


def get_run(conn, run_id: int, with_items: bool = True) -> dict | None:
    if not has_tables(conn):
        return None
    r = conn.execute("SELECT * FROM ai_runs WHERE run_id = ?", (run_id,)).fetchone()
    if r is None:
        return None
    out = {k: r[k] for k in RUN_PUBLIC}
    if with_items:
        out["items"] = [{k: it[k] for k in ("asset_id", "asset_name", "status", "error", "notes", "attempts",
                                            "finish_reason", "elapsed_seconds", "applied", "generated_at")}
                        for it in conn.execute("SELECT * FROM ai_run_items WHERE run_id = ? ORDER BY asset_id",
                                               (run_id,)).fetchall()]
    return out


def card_sources(conn) -> dict:
    """For each card: where its suggestion came from, and whether a newer answer
    was kept out because the card was already confirmed."""
    if not has_tables(conn):
        return {}
    out = {}
    for r in conn.execute("""
            SELECT s.asset_id, s.run_id, r.profile_id, r.profile_label, r.model, r.model_reported, r.host,
                   r.on_premises, json_extract(r.profile_json, '$.cost') AS cost, i.generated_at
            FROM ai_card_source s JOIN ai_runs r ON r.run_id = s.run_id
            JOIN candidate_locations cl ON cl.asset_id = s.asset_id AND cl.ai_model IS NOT NULL
            LEFT JOIN ai_run_items i ON i.run_id = s.run_id AND i.asset_name = s.asset_name"""):
        # A source is named only while the card still shows a suggestion: if the
        # suggestion was cleared by any other route, no stale source is shown.
        out[r["asset_id"]] = {"run_id": r["run_id"], "profile_id": r["profile_id"], "profile_label": r["profile_label"],
                              "model": r["model_reported"] or r["model"], "host": r["host"],
                              "on_premises": bool(r["on_premises"]), "cost": r["cost"],
                              "generated_at": r["generated_at"]}
    # A newer answer kept out of a confirmed card: matched by the asset's name, since a
    # rebuild can renumber assets, and named only while the card is still confirmed, since
    # a rebuild reopens a card whose facts changed (review finding A13).
    for r in conn.execute("""SELECT a.asset_id, MAX(i.run_id) AS run_id
                             FROM ai_run_items i JOIN assets a ON a.name = i.asset_name
                             JOIN candidate_locations cl ON cl.asset_id = a.asset_id AND cl.human_confirmed = 1
                             WHERE i.status = 'ok' AND i.applied LIKE 'kept:%' GROUP BY a.asset_id"""):
        src = out.get(r["asset_id"])
        if src is None or r["run_id"] > src["run_id"]:
            out.setdefault(r["asset_id"], {})["newer_run_id"] = r["run_id"]
    return out


def export_run(conn, run_id: int, folder: Path) -> Path:
    """The run as JSON lines: the run first, then one line per card with its raw output."""
    r = conn.execute("SELECT * FROM ai_runs WHERE run_id = ?", (run_id,)).fetchone()
    if r is None:
        raise LookupError(f"No AI run {run_id}")
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / f"run-{run_id}.jsonl"
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps({"run": dict(r)}, ensure_ascii=False) + "\n")
        for it in conn.execute("SELECT * FROM ai_run_items WHERE run_id = ? ORDER BY asset_id", (run_id,)):
            f.write(json.dumps(dict(it), ensure_ascii=False) + "\n")
    return path


def carry_history(old_db: Path, new_db: Path, kept_names) -> dict:
    """After a rebuild: copy the run history, and keep each card's source for the
    cards whose answers carry_review() kept (by asset name)."""
    old, new = connect(old_db), connect(new_db)
    try:
        if not has_tables(old):
            return {"runs": 0, "sources": 0}
        ensure_tables(new)
        mark_interrupted(old)
        for table in ("ai_runs", "ai_run_items"):
            rows = old.execute(f"SELECT * FROM {table}").fetchall()
            if rows:
                cols = rows[0].keys()
                new.executemany(f"INSERT OR REPLACE INTO {table} ({', '.join(cols)}) VALUES ({', '.join('?' * len(cols))})",
                                [tuple(r) for r in rows])
        new_ids = {n: i for i, n in new.execute("SELECT asset_id, name FROM assets")}
        kept = set(kept_names or ())
        n = 0
        for s in old.execute("SELECT asset_name, run_id FROM ai_card_source"):
            if s["asset_name"] in kept and s["asset_name"] in new_ids:
                new.execute("INSERT OR REPLACE INTO ai_card_source (asset_id, asset_name, run_id) VALUES (?,?,?)",
                            (new_ids[s["asset_name"]], s["asset_name"], s["run_id"]))
                n += 1
        new.commit()
        return {"runs": old.execute("SELECT COUNT(*) FROM ai_runs").fetchone()[0], "sources": n}
    finally:
        old.close()
        new.close()
