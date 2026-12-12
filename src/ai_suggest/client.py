"""
One client for every OpenAI-compatible server (D56; docs/04-ai-suggestions-proposal.md
§4 and §6.3). Standard library only, because requirements.lock is frozen.

It sends POST {base_url}/chat/completions with the profile's settings and reads
choices[0].message.content. It retries only the connection (timeouts, refused
connections, HTTP 429 and 5xx), up to three times, waiting 2, 4 and 8 seconds or
the server's Retry-After (at most 60 s). A bad answer is not its business: the
frozen run() in src/plausibility/prompt.py retries that once, with the reason.
HTTP 400, 401, 403, 404 and 413 are not retried; they mean the profile is wrong.
A 422 fails that one answer only (Groq: "semantic errors or model hallucinations").
It never follows a redirect, so the key cannot be carried to another server, and it
never sends a key unencrypted to a server off this computer or the plant's network
(review findings A6, A7, A10).
"""
from __future__ import annotations

import json
import socket
import sqlite3
import time
import urllib.error
import urllib.request
from pathlib import Path

from . import keys
from .profiles import address_inside
from .schema import answer_schema, response_format

RETRY_WAITS = (2, 4, 8)
MAX_WAIT = 60
USER_AGENT = "idecop-ics (AI suggestions, D56)"


class Cancelled(Exception):
    """The run was cancelled between two requests."""


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    """A redirect becomes an HTTPError: urllib would otherwise copy the Authorization
    header to wherever the server points (review finding A6)."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


_OPENER = urllib.request.build_opener(_NoRedirect)


class TransportError(Exception):
    """The server could not be reached or refused the request.
    fatal=True means retrying the next card would fail the same way."""

    def __init__(self, message: str, status: int | None = None, fatal: bool = False):
        super().__init__(message)
        self.status = status
        self.fatal = fatal


PLAIN = {
    400: "The server refused a setting in this profile",
    401: "The server refused the key (401)",
    403: "The server refused access with this key (403)",
    404: "The server does not know this address or model (404)",
    413: "The request is larger than the server accepts (413); a smaller answer length or another model may help",
}
REDIRECTS = (301, 302, 303, 307, 308)


def build_request(profile: dict, messages: list, schema: dict | None = None) -> dict:
    body = {"model": profile["model"], "messages": messages, profile.get("token_param") or "max_tokens":
            profile["max_tokens"]}
    if profile.get("temperature") is not None:
        body["temperature"] = profile["temperature"]
    if profile.get("seed") is not None:
        body["seed"] = profile["seed"]
    rf = response_format(profile.get("structured_output", "prompt_only"), schema)
    if rf:
        body["response_format"] = rf
    for k, v in (profile.get("extra_body") or {}).items():
        body.setdefault(k, v)
    return body


def _key(profile: dict) -> str | None:
    name = profile.get("api_key_env") or ""
    if not name:
        return None
    value, _ = keys.lookup(name)
    if not value:
        raise TransportError(f"The key {name} was not found in the environment or in {keys.secrets_path()}. "
                             "Add it on the AI profiles screen (Save key) or set it, then try again.", fatal=True)
    return value


def _post(url: str, body: dict, key: str | None, timeout: float) -> tuple[int, dict, dict]:
    data = json.dumps(body).encode("utf-8")
    headers = {"Content-Type": "application/json", "Accept": "application/json", "User-Agent": USER_AGENT}
    if key:
        headers["Authorization"] = f"Bearer {key}"
    req = urllib.request.Request(url, data=data, headers=headers, method="POST")
    with _OPENER.open(req, timeout=timeout) as resp:
        raw = resp.read().decode("utf-8", "replace")
        return resp.status, dict(resp.headers), raw


def _retry_after(headers) -> float | None:
    try:
        v = float((headers or {}).get("Retry-After") or (headers or {}).get("retry-after"))
        return max(0.0, min(v, MAX_WAIT))
    except (TypeError, ValueError):
        return None


def chat(profile: dict, messages: list, *, schema: dict | None = None, sleep=time.sleep, stop=None) -> dict:
    """One answer. Returns {content, finish_reason, refusal, model, usage, elapsed_seconds, attempts}.
    stop() is asked before each try; when it says so, Cancelled is raised (review finding A11)."""
    key = _key(profile)
    url = profile["base_url"].rstrip("/") + "/chat/completions"
    body = build_request(profile, messages, schema)
    host = url.split("/")[2]
    if key and url.lower().startswith("http://") and not address_inside(url):
        raise TransportError(f"The key would travel unencrypted to {host}, which is not on this computer or the "
                             "plant's own network. Use the server's https:// address.", fatal=True)
    timeout = float(profile.get("timeout_s") or 120)
    last = None
    t0 = time.perf_counter()
    for attempt in range(len(RETRY_WAITS) + 1):
        if stop is not None and stop():
            raise Cancelled()
        wait = None
        try:
            status, headers, raw = _post(url, body, key, timeout)
            try:
                reply = json.loads(raw)
            except json.JSONDecodeError:
                raise TransportError(f"{host} sent a reply that is not JSON.", fatal=False) from None
            choices = reply.get("choices") or []
            if not choices or not isinstance(choices[0], dict):
                raise TransportError(f"{host} sent a reply without choices.", fatal=False)
            msg = choices[0].get("message") or {}
            content = msg.get("content")
            if isinstance(content, list):   # some servers send content parts
                content = "".join(part.get("text", "") for part in content if isinstance(part, dict))
            return {"content": content or "", "finish_reason": choices[0].get("finish_reason"),
                    "refusal": msg.get("refusal"), "model": reply.get("model"), "usage": reply.get("usage") or {},
                    "elapsed_seconds": round(time.perf_counter() - t0, 3), "attempts": attempt + 1}
        except urllib.error.HTTPError as e:
            detail = keys.mask(e.read().decode("utf-8", "replace")[:400], [key] if key else [])
            if e.code in REDIRECTS:
                where = keys.mask((e.headers or {}).get("Location") or "another address", [key] if key else [])
                raise TransportError(f"{host} redirected the request to {where}. Put the final address in the "
                                     "profile; the key was not sent there.", status=e.code, fatal=True) from None
            if e.code == 422:
                raise TransportError(f"{host} could not use this request (422), which can happen with one answer; "
                                     f"the run goes on: {detail}", status=422) from None
            if e.code in PLAIN:
                raise TransportError(f"{PLAIN[e.code]}: {detail}", status=e.code, fatal=True) from None
            last = (TransportError(f"{host}'s rate limit was reached (429), even after waiting: {detail}", status=429)
                    if e.code == 429 else TransportError(f"{host} answered {e.code}: {detail}", status=e.code))
            if e.code != 429 and e.code < 500:
                raise TransportError(f"{host} answered {e.code}: {detail}", status=e.code, fatal=True) from None
            wait = _retry_after(e.headers)
        except TransportError as e:
            last = e
        except (urllib.error.URLError, socket.timeout, TimeoutError, ConnectionError, OSError) as e:
            reason = getattr(e, "reason", e)
            if isinstance(e, TimeoutError) or isinstance(reason, TimeoutError):
                last = TransportError(f"{host} did not answer within {timeout:g} s, the profile's timeout; a slow "
                                      "or busy model may need a longer one")
            elif isinstance(e, ConnectionRefusedError) or isinstance(reason, ConnectionRefusedError):
                last = TransportError(f"Cannot reach {host}: nothing is answering there. Is the model server "
                                      "running (for a local model, is Ollama or LM Studio started)?")
            else:
                last = TransportError(f"Cannot reach {host}: {keys.mask(reason)}")
        if attempt < len(RETRY_WAITS):
            sleep(wait if wait is not None else RETRY_WAITS[attempt])
    raise last or TransportError(f"Cannot reach {host}.")


# Test sends the real answer schema and settings, with a made-up answer to copy and no
# plant data, so a server that would refuse Generate's request fails Test too (finding A5).
TEST_ANSWER = ('{"feasibility": {"level": "Yes", "reason": "connection check"}, "interaction": [], '
               '"intelligence_yield": null, "malice_fidelity": null}')
TEST_MESSAGES = [{"role": "system", "content": "You check that a connection works. Reply with JSON only."},
                 {"role": "user", "content": "This is a connection check, not a real asset. Return exactly this JSON "
                                             "object and nothing else: " + TEST_ANSWER}]


def _test_answer_ok(text: str) -> bool:
    """The reply passes the frozen parse and rubric checks, as a card's answer must."""
    from src.plausibility.prompt import derive, parse_output
    try:
        derive(parse_output(text), {"paths": []})
        return True
    except Exception:
        return False


# A working connection is not yet a working model: a model can copy the check's answer and
# still fail a real card (too small, or a local server whose context length cuts the long
# prompt short). So Test then asks for one real card, through the same frozen run() that
# Generate uses. The card comes from the demo plant (testbed), built in memory from the
# committed data/schema.sql and data/seed.sql; none of a loaded plant's data is sent.
REPO = Path(__file__).resolve().parents[2]
_SAMPLE: dict | None = None


def sample_card() -> dict:
    """The demo plant's shortest card that lies on an attack path (the same one every time)."""
    global _SAMPLE
    if _SAMPLE is None:
        from src.plausibility.prompt import asset_context, assets_to_score, messages
        conn = sqlite3.connect(":memory:")
        try:
            conn.executescript((REPO / "data" / "schema.sql").read_text(encoding="utf-8"))
            conn.executescript((REPO / "data" / "seed.sql").read_text(encoding="utf-8"))
            cards = [asset_context(conn, aid) for aid in assets_to_score(conn)]
        finally:
            conn.close()
        on_path = [c for c in cards if c["paths"]] or cards
        _SAMPLE = min(on_path, key=lambda c: (len(messages(c)[1]["content"]), c["asset_id"]))
    return _SAMPLE


def _sample_step(profile: dict, mode: str, sleep) -> tuple[dict, list]:
    """Score the sample card as Generate would. Returns the step and any warnings."""
    from src.plausibility.prompt import messages, run as frozen_run
    ctx = sample_card()
    trial = {**profile, "structured_output": mode}
    schema = answer_schema() if mode == "json_schema" else None
    meta = []

    def generate(msgs):
        r = chat(trial, msgs, schema=schema, sleep=sleep)
        meta.append(r)
        return r["content"] if not r.get("refusal") else ""

    name = f"a sample card ({ctx['name']}, from the demo plant)"
    try:
        rows, raw = frozen_run([ctx], generate, "test", "test", "test", log=lambda *_: None)
    except TransportError as e:
        return {"step": "card", "ok": False, "detail": f"{name}: {e}"}, []
    seconds = round(sum(m.get("elapsed_seconds") or 0 for m in meta), 1)
    last = meta[-1] if meta else {}
    warnings = []
    chars = sum(len(m["content"]) for m in messages(ctx))
    read = (last.get("usage") or {}).get("prompt_tokens")
    if read and read < chars / 8:   # about 4 characters a token; half of that is far too few
        warnings.append({"step": "context", "ok": False, "warning": True,
                         "detail": f"the server read only {read} tokens of a prompt of about {chars // 4}; it may be "
                                   "cutting the prompt short. Raise the server's context length (for a local server, "
                                   "in its own settings), then test again"})
    if rows[0]["parse_status"] == "ok":
        levels = ", ".join(f"{label} {rows[0][col]}" for label, col in (
            ("feasibility", "ai_suggested_decoy_exists"), ("interaction", "ai_suggested_attacker_reach"),
            ("yield", "ai_suggested_useful_signal"), ("malice fidelity", "ai_suggested_reliable_indicator"))
            if rows[0][col])
        return {"step": "card", "ok": True, "seconds": seconds,
                "detail": f"{name} answered in {seconds:g} s, in a form Generate can use ({levels})"}, warnings
    why = raw[0].get("error") or "the answer could not be used"
    if last.get("finish_reason") == "length":
        why = f"the answer was cut off at {profile['max_tokens']} tokens; raise Answer length ({why})"
    elif last.get("refusal"):
        why = "the model declined to answer"
    return {"step": "card", "ok": False, "seconds": seconds,
            "detail": f"{name}: no usable answer after {len(meta)} tries: {keys.mask(str(why))[:300]}"}, warnings


def test(profile: dict, sleep=time.sleep) -> dict:
    """The Test button (and Make active, which runs it first): a small check with no plant
    data, then one sample card from the demo plant (sample_card above). Says, in plain
    words, whether the key was found, whether the server answered with this model,
    and which answer format it accepts, with the real answer schema and the profile's
    own settings. If the profile's format is refused, it tries the next one down and
    says so."""
    steps = []
    name = profile.get("api_key_env") or ""
    if name:
        _, source = keys.lookup(name)
        steps.append({"step": "key", "ok": source is not None,
                      "detail": f"{name} found ({source})" if source else
                      f"{name} not found in the environment or in {keys.secrets_path()}"})
        if source is None:
            return {"ok": False, "steps": steps, "suggest": None}
    else:
        steps.append({"step": "key", "ok": True, "detail": "no key needed (local server)"})
    order = ["json_schema", "json_object", "prompt_only"]
    start = order.index(profile.get("structured_output", "json_schema"))
    for mode in order[start:]:
        trial = {**profile, "structured_output": mode, "max_tokens": min(int(profile["max_tokens"]), 2000),
                 "timeout_s": min(int(profile.get("timeout_s") or 60), 120)}
        try:
            r = chat(trial, TEST_MESSAGES, schema=answer_schema(), sleep=sleep)
        except TransportError as e:
            if e.status in (400, 422) and mode != "prompt_only":
                steps.append({"step": mode, "ok": False, "detail": f"answer format {mode} refused: {e}"})
                continue
            steps.append({"step": "request", "ok": False, "detail": str(e)})
            return {"ok": False, "steps": steps, "suggest": None}
        text = (r["content"] or "").strip()
        good = _test_answer_ok(text)
        steps.append({"step": "request", "ok": True,
                      "detail": f"answered by {r['model'] or profile['model']} in {r['elapsed_seconds']} s "
                                f"(finish: {r['finish_reason']})"})
        steps.append({"step": "format", "ok": good,
                      "detail": f"answer format {mode} accepted" + ("" if good else f"; the reply was: {text[:120]!r}")})
        suggest = mode if mode != profile.get("structured_output") else None
        if not good:
            return {"ok": False, "steps": steps, "suggest": suggest, "model_reported": r["model"]}
        card, warnings = _sample_step(profile, mode, sleep)
        steps.append(card)
        steps.extend(warnings)
        return {"ok": card["ok"], "steps": steps, "suggest": suggest, "model_reported": r["model"],
                "seconds_per_card": card.get("seconds") if card["ok"] else None}
    return {"ok": False, "steps": steps, "suggest": None}
