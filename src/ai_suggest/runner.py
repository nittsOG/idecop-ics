"""
A Generate run in the background (D56; docs/04-ai-suggestions-proposal.md §6.3, §7).

One run scores the chosen cards one at a time with the frozen run() of
src/plausibility/prompt.py, so the prompt, the parsing, the rubric rules and the
one retry for a bad answer are exactly the testbed's. The runner adds only what
a remote model needs:
- the frozen run() calls generate() outside its own try (prompt.py:364), so a
  connection error would end the whole run; here each card is scored by its own
  call to run(), and a connection error fails that card only, with the reason;
- a refused key, an unknown model or a refused setting stops the run after the
  card where it happened, so a wrong profile does not go through every card; that
  card keeps what it had, like the cards the run never reached (review finding A4);
- Cancel stops before the next request, also during the waits between retries
  (finding A11); a request already sent is let finish, and its card is left as it was.
When the run ends, its answers are put on the cards by store.apply_run(). Progress
records "scored" or "no usable answer" per card, never the answer itself.
"""
from __future__ import annotations

import hashlib
import json
import subprocess
import threading
from pathlib import Path

from src.plausibility.prompt import SYSTEM_PROMPT, asset_context, run as frozen_run

from . import keys, store
from .client import Cancelled, TransportError, chat
from .profiles import host_of, on_premises
from .schema import answer_schema, schema_sha256

REPO = Path(__file__).resolve().parents[2]
_lock = threading.Lock()
_active: dict[str, dict] = {}   # database path -> {"run_id", "cancel": Event, "thread"}


def repo_commit() -> str:
    try:
        out = subprocess.run(["git", "-C", str(REPO), "rev-parse", "--short=12", "HEAD"], capture_output=True,
                             text=True, timeout=5)
        return out.stdout.strip() or "unknown"
    except (OSError, subprocess.SubprocessError):
        return "unknown"


def active_run(db: Path) -> int | None:
    with _lock:
        a = _active.get(str(Path(db).resolve()))
        return a["run_id"] if a and a["thread"].is_alive() else None


def active_ids(db: Path) -> list[int]:
    r = active_run(db)
    return [r] if r else []


def cancel(db: Path, run_id: int) -> bool:
    with _lock:
        a = _active.get(str(Path(db).resolve()))
        if a and a["run_id"] == run_id and a["thread"].is_alive():
            a["cancel"].set()
            return True
    return False


def start(db: Path, profile: dict, scope: str, *, warning_accepted: bool = False, sleep=None) -> int:
    """Records the run, starts it in the background and returns its number at once."""
    db = Path(db).resolve()
    with _lock:
        a = _active.get(str(db))
        if a and a["thread"].is_alive():
            raise RuntimeError(f"Run {a['run_id']} is still going on this plant; wait for it or cancel it.")
        conn = store.connect(db)
        try:
            store.ensure_tables(conn)
            store.mark_interrupted(conn)
            cards = store.cards_for(conn, scope)
            if not cards:   # finding A12: no empty run in the history
                raise RuntimeError("Nothing to ask the AI: every card is confirmed and already has a suggestion."
                                   if scope == "generate" else
                                   "Every card already has a suggestion, so there is nothing to retry.")
            _, key_source = keys.lookup(profile.get("api_key_env") or "")
            run_id = store.insert_run(
                conn, started_at=store.now(), status="running", scope=scope, profile_id=profile["id"],
                profile_label=profile["label"], profile_json=json.dumps(profile, ensure_ascii=False, sort_keys=True),
                key_source=key_source, host=host_of(profile["base_url"]), on_premises=int(on_premises(profile)),
                model=profile["model"],
                system_prompt_sha256=hashlib.sha256(SYSTEM_PROMPT.encode("utf-8")).hexdigest(),
                schema_sha256=schema_sha256() if profile["structured_output"] == "json_schema" else None,
                repo_commit=repo_commit(), cloud_warning_accepted=int(bool(warning_accepted)), n_cards=len(cards))
        finally:
            conn.close()
        ev = threading.Event()
        t = threading.Thread(target=_work, args=(db, run_id, profile, cards, ev, sleep), daemon=True,
                             name=f"ai-run-{run_id}")
        _active[str(db)] = {"run_id": run_id, "cancel": ev, "thread": t}
        t.start()
        return run_id


def _work(db: Path, run_id: int, profile: dict, cards: list[int], cancel_ev: threading.Event, sleep) -> None:
    conn = store.connect(db)
    schema = answer_schema() if profile["structured_output"] == "json_schema" else None
    tag = f"{profile['model']} via {profile['id']} (run {run_id})"
    n_ok = n_failed = n_done = 0
    status, message, reported = "done", None, None
    leave = []   # cards a profile error stopped at: they keep what they had (finding A4)
    cancelled = ("cancelled", "Cancelled before every card was scored; the scored ones were kept.")

    def nap(seconds):
        # The waits between retries end at once on Cancel (finding A11); tests pass their own sleep.
        if sleep is not None:
            sleep(seconds)
        else:
            cancel_ev.wait(seconds)

    try:
        for aid in cards:
            if cancel_ev.is_set():
                status, message = cancelled
                break
            ctx = asset_context(conn, aid)
            meta = []

            def generate(messages, _meta=meta):
                r = chat(profile, messages, schema=schema, sleep=nap, stop=cancel_ev.is_set)
                _meta.append(r)
                return r["content"] if not r.get("refusal") else ""

            fatal = None
            try:
                rows, raw = frozen_run([ctx], generate, tag, run_commit(conn, run_id), store.now(), log=lambda *_: None)
                row, rec = rows[0], raw[0]
                error = rec["error"] if row["parse_status"] != "ok" else None
                last = meta[-1] if meta else {}
                if error and last.get("finish_reason") == "length":
                    error = (f"the answer was cut off at {profile['max_tokens']} tokens; raise the answer length "
                             f"in the profile ({error})")
                elif error and last.get("refusal"):
                    error = f"the model declined to answer: {keys.mask(last['refusal'])[:200]}"
                item = {"asset_id": aid, "asset_name": ctx["name"], "context_sha256": row["context_sha256"],
                        "status": "ok" if row["parse_status"] == "ok" else "failed",
                        **{c: row[c] or None for c in store.AI_COLS},
                        "ai_reasoning": row["ai_reasoning"] or None,
                        "notes": row["notes"] if row["parse_status"] == "ok" else None,
                        "error": error, "attempts": rec["attempts"],
                        "raw_output": json.dumps([m["content"] for m in meta], ensure_ascii=False),
                        "finish_reason": last.get("finish_reason"),
                        "elapsed_seconds": round(sum(m.get("elapsed_seconds") or 0 for m in meta), 3),
                        "prompt_tokens": sum((m.get("usage") or {}).get("prompt_tokens") or 0 for m in meta) or None,
                        "completion_tokens": sum((m.get("usage") or {}).get("completion_tokens") or 0 for m in meta) or None,
                        "model_reported": last.get("model"), "generated_at": store.now()}
                reported = reported or last.get("model")
            except TransportError as e:
                from src.plausibility.prompt import context_hash
                item = {"asset_id": aid, "asset_name": ctx["name"], "context_sha256": context_hash(ctx),
                        "status": "failed", **{c: None for c in store.AI_COLS}, "ai_reasoning": None, "notes": None,
                        "error": keys.mask(str(e)), "attempts": len(meta) + 1,
                        "raw_output": json.dumps([m["content"] for m in meta], ensure_ascii=False),
                        "finish_reason": None, "elapsed_seconds": None, "prompt_tokens": None,
                        "completion_tokens": None, "model_reported": None, "generated_at": store.now()}
                if e.fatal:
                    fatal = keys.mask(str(e))
                    leave.append(aid)
            except Cancelled:
                status, message = cancelled
                break
            store.insert_item(conn, run_id, item)
            n_done += 1
            n_ok += item["status"] == "ok"
            n_failed += item["status"] != "ok"
            store.update_run(conn, run_id, n_done=n_done, n_ok=n_ok, n_failed=n_failed,
                             model_reported=reported)
            if fatal:
                status, message = "failed", f"Stopped after {ctx['name']}: {fatal}"
                break
        counts = store.apply_run(conn, run_id, leave=leave)
        if message is None:
            message = (f"{n_ok} of {len(cards)} card(s) scored"
                       + (f", {n_failed} without a usable answer" if n_failed else "")
                       + f"; {counts['applied'] + counts['filled']} put on the cards"
                       + (f", {counts['kept']} kept as confirmed" if counts["kept"] else "")
                       + (f", {counts['changed']} skipped because their facts changed" if counts["changed"] else ""))
        else:
            message += f" {counts['applied'] + counts['filled']} answer(s) were put on the cards."
        store.update_run(conn, run_id, status=status, finished_at=store.now(), message=message)
    except Exception as e:   # never leave a run 'running'
        try:
            store.update_run(conn, run_id, status="failed", finished_at=store.now(),
                             message=keys.mask(f"The run stopped on an error: {type(e).__name__}: {e}")[:500])
        except Exception:
            pass
    finally:
        conn.close()


def run_commit(conn, run_id: int) -> str:
    r = conn.execute("SELECT repo_commit FROM ai_runs WHERE run_id = ?", (run_id,)).fetchone()
    return (r[0] if r else None) or "unknown"


def wait(db: Path, timeout: float = 600) -> None:
    """For tests and scripts: wait for the plant's current run to end."""
    with _lock:
        a = _active.get(str(Path(db).resolve()))
    if a:
        a["thread"].join(timeout)
