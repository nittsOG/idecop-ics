"""
One client for every OpenAI-compatible server (D56; docs/04-ai-suggestions-proposal.md
§4 and §6.3). Standard library only, because requirements.lock is frozen.

It sends POST {base_url}/chat/completions with the profile's settings and reads
choices[0].message.content. It retries only the connection (timeouts, refused
connections, HTTP 429 and 5xx), up to three times, waiting 2, 4 and 8 seconds or
the server's Retry-After (at most 60 s). A bad answer is not its business: the
frozen run() in src/plausibility/prompt.py retries that once, with the reason.
HTTP 400, 401, 403, 404 and 422 are not retried; they mean the profile is wrong.
"""
from __future__ import annotations

import json
import socket
import time
import urllib.error
import urllib.request

from . import keys
from .schema import response_format

RETRY_WAITS = (2, 4, 8)
MAX_WAIT = 60
USER_AGENT = "idecop-ics (AI suggestions, D56)"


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
    422: "The server could not use the request (422)",
}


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
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        raw = resp.read().decode("utf-8", "replace")
        return resp.status, dict(resp.headers), raw


def _retry_after(headers) -> float | None:
    try:
        v = float((headers or {}).get("Retry-After") or (headers or {}).get("retry-after"))
        return max(0.0, min(v, MAX_WAIT))
    except (TypeError, ValueError):
        return None


def chat(profile: dict, messages: list, *, schema: dict | None = None, sleep=time.sleep) -> dict:
    """One answer. Returns {content, finish_reason, refusal, model, usage, elapsed_seconds, attempts}."""
    key = _key(profile)
    url = profile["base_url"].rstrip("/") + "/chat/completions"
    body = build_request(profile, messages, schema)
    host = url.split("/")[2]
    last = None
    t0 = time.perf_counter()
    for attempt in range(len(RETRY_WAITS) + 1):
        wait = None
        try:
            status, headers, raw = _post(url, body, key, float(profile.get("timeout_s") or 120))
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
            last = TransportError(f"Cannot reach {host}: {keys.mask(reason)}")
        if attempt < len(RETRY_WAITS):
            sleep(wait if wait is not None else RETRY_WAITS[attempt])
    raise last or TransportError(f"Cannot reach {host}.")


TEST_SCHEMA = {"type": "object", "properties": {"ok": {"type": "boolean"}}, "required": ["ok"],
               "additionalProperties": False}
TEST_MESSAGES = [{"role": "system", "content": "You check that a connection works. Reply with JSON only."},
                 {"role": "user", "content": "Return the JSON object {\"ok\": true} and nothing else."}]


def test(profile: dict, sleep=time.sleep) -> dict:
    """The Test button: one small request that sends no plant data. Says, in plain
    words, whether the key was found, whether the server answered with this model,
    and which answer format it accepts. If the profile's format is refused, it
    tries the next one down and says so."""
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
            r = chat(trial, TEST_MESSAGES, schema=TEST_SCHEMA, sleep=sleep)
        except TransportError as e:
            if e.status in (400, 422) and mode != "prompt_only":
                steps.append({"step": mode, "ok": False, "detail": f"answer format {mode} refused: {e}"})
                continue
            steps.append({"step": "request", "ok": False, "detail": str(e)})
            return {"ok": False, "steps": steps, "suggest": None}
        text = (r["content"] or "").strip()
        good = '"ok"' in text and "true" in text.lower()
        steps.append({"step": "request", "ok": True,
                      "detail": f"answered by {r['model'] or profile['model']} in {r['elapsed_seconds']} s "
                                f"(finish: {r['finish_reason']})"})
        steps.append({"step": "format", "ok": good,
                      "detail": f"answer format {mode} accepted" + ("" if good else f"; the reply was: {text[:120]!r}")})
        suggest = mode if mode != profile.get("structured_output") else None
        return {"ok": good, "steps": steps, "suggest": suggest, "model_reported": r["model"]}
    return {"ok": False, "steps": steps, "suggest": None}
