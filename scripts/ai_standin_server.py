"""
A stand-in model server for the AI suggestion checks (D56). It speaks the
OpenAI-compatible chat API that src/ai_suggest/client.py uses, and answers every
card with a fixed, rule-abiding answer built from the prompt, so the checks run
without a GPU, a network or a key. It is not a model and its answers mean
nothing; they exist only to exercise the plumbing.

    python scripts/ai_standin_server.py --port 8765 [--key KEY]

POST /v1/chat/completions   an answer, or the next scripted failure
POST /control               {"queue": ["429", "500", "401", "422", "badjson", "length", "refusal",
                             "reject_schema", "reject_anyof", "redirect"], "delay": seconds,
                             "key": "expected key or null"}
GET  /requests              the requests received so far (bodies; the Authorization header masked)
GET|POST /v1/elsewhere      where "redirect" points; records whether a key arrived there

Used by scripts/ai_suggest_selftest.py (in process) and
scripts/ai_suggest_browser_check.cjs (as a separate process).
"""
from __future__ import annotations

import argparse
import json
import re
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

STATE = {"queue": [], "delay": 0.0, "key": None, "requests": [], "elsewhere": [], "lock": threading.Lock()}


def answer_for(user_text: str) -> dict:
    """A fixed answer that obeys the rubric's order, built from the card's own prompt."""
    m = re.search(r"^Asset: (.+?) — (.+?), zone", user_text, flags=re.M)
    asset_type = m.group(2) if m else ""
    if "Firewall" in asset_type:
        return {"feasibility": {"level": "No", "reason": "Stand-in: a firewall is not imitated here."},
                "interaction": None, "intelligence_yield": None, "malice_fidelity": None}
    paths = []
    if "Attack paths through this asset: none" not in user_text:
        head = user_text.split("Attack paths through this asset", 1)[-1]
        for line in head.splitlines()[1:]:
            if line.startswith("Score this asset"):
                break
            if line and not line.startswith(" ") and " — " in line:
                paths.append(line.split(" — ", 1)[0].strip())
    if not paths:
        return {"feasibility": {"level": "Yes", "reason": "Stand-in: a decoy of this type can exist here."},
                "interaction": [], "intelligence_yield": None, "malice_fidelity": None}
    return {"feasibility": {"level": "Yes", "reason": "Stand-in: a decoy of this type can exist here."},
            "interaction": [{"path": p, "pattern": "Seek", "level": "Mostly Yes",
                             "reason": "Stand-in: the attacker looks for this kind of asset."} for p in paths],
            "intelligence_yield": {"level": "Mostly Yes", "reason": "Stand-in: contact shows the attacker's aim."},
            "malice_fidelity": {"benign_activity": "Stand-in: routine polling", "level": "Yes",
                                "reason": "Stand-in: nothing routine touches a decoy."}}


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def _send(self, code, obj, headers=None):
        data = json.dumps(obj).encode("utf-8")
        try:
            self.send_response(code)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(data)))
            for k, v in (headers or {}).items():
                self.send_header(k, v)
            self.end_headers()
            self.wfile.write(data)
        except (BrokenPipeError, ConnectionResetError):
            pass   # the client gave up waiting (a timeout check); nothing to report

    def _elsewhere(self):
        with STATE["lock"]:
            STATE["elsewhere"].append({"method": self.command, "auth": bool(self.headers.get("Authorization"))})
        return self._send(200, {"choices": [{"message": {"content": "{}"}, "finish_reason": "stop"}]})

    def do_GET(self):
        if self.path.rstrip("/") == "/v1/elsewhere":
            return self._elsewhere()
        if self.path == "/requests":
            with STATE["lock"]:
                return self._send(200, {"requests": STATE["requests"]})
        if self.path.rstrip("/") == "/v1/models":
            return self._send(200, {"data": [{"id": "stand-in"}]})
        self._send(404, {"error": "not found"})

    def do_POST(self):
        n = int(self.headers.get("Content-Length") or 0)
        body = json.loads(self.rfile.read(n) or b"{}")
        if self.path == "/control":
            with STATE["lock"]:
                STATE["queue"] = list(body.get("queue", []))
                STATE["delay"] = float(body.get("delay", 0))
                if "key" in body:
                    STATE["key"] = body["key"]
                if body.get("clear_requests"):
                    STATE["requests"] = []
            return self._send(200, {"ok": True})
        if self.path.rstrip("/") == "/v1/elsewhere":
            return self._elsewhere()
        if self.path.rstrip("/") != "/v1/chat/completions":
            return self._send(404, {"error": "not found"})
        auth = self.headers.get("Authorization") or ""
        with STATE["lock"]:
            STATE["requests"].append({"body": body, "auth": "Bearer ***" if auth else ""})
            mode = STATE["queue"].pop(0) if STATE["queue"] else "ok"
            delay, key = STATE["delay"], STATE["key"]
        if delay:
            time.sleep(delay)
        if key and auth != f"Bearer {key}":
            return self._send(401, {"error": {"message": "Invalid API Key"}})
        if mode == "429":
            return self._send(429, {"error": {"message": "rate limited"}}, {"Retry-After": "0"})
        if mode == "500":
            return self._send(500, {"error": {"message": "server error"}})
        if mode == "401":
            return self._send(401, {"error": {"message": "Invalid API Key"}})
        if mode == "422":
            return self._send(422, {"error": {"message": "could not be followed"}})
        if mode == "redirect":
            port = self.server.server_address[1]
            return self._send(302, {}, {"Location": f"http://127.0.0.1:{port}/v1/elsewhere"})
        rf = body.get("response_format") or {}
        if mode == "reject_schema" and rf.get("type") == "json_schema":
            return self._send(400, {"error": {"message": "response_format json_schema is not supported"}})
        if mode == "reject_anyof" and rf.get("type") == "json_schema" and "anyOf" in json.dumps(rf):
            return self._send(400, {"error": {"message": "anyOf is not supported in this schema mode"}})
        msgs = body.get("messages") or []
        user = next((m["content"] for m in msgs if m.get("role") == "user"), "")
        if '{"ok": true}' in user:
            content, finish = '{"ok": true}', "stop"
        elif mode == "badjson":
            content, finish = "I think this asset is fine.", "stop"
        elif mode == "length":
            content, finish = json.dumps(answer_for(user))[:40], "length"
        else:
            content, finish = json.dumps(answer_for(user)), "stop"
        msg = {"role": "assistant", "content": content}
        if mode == "refusal":
            msg = {"role": "assistant", "content": None, "refusal": "I can't help with that."}
            finish = "stop"
        return self._send(200, {"id": "standin", "object": "chat.completion", "model": body.get("model"),
                                "choices": [{"index": 0, "message": msg, "finish_reason": finish}],
                                "usage": {"prompt_tokens": 300 if mode == "shortctx" else len(json.dumps(msgs)) // 4,
                                          "completion_tokens": len(content or "") // 4}})


def serve(port: int = 0, key: str | None = None) -> ThreadingHTTPServer:
    STATE["key"] = key
    srv = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=8765)
    ap.add_argument("--key", default=None)
    a = ap.parse_args()
    STATE["key"] = a.key
    srv = ThreadingHTTPServer(("127.0.0.1", a.port), Handler)
    print(f"stand-in model server on http://127.0.0.1:{a.port}/v1", flush=True)
    srv.serve_forever()
