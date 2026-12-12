"""
Self-test of AI suggestions through model profiles (D56; docs/04-ai-suggestions-proposal.md).

    uv run python scripts/ai_suggest_selftest.py

Runs against a stand-in model server (scripts/ai_standin_server.py) on this
computer, so it needs no network, no GPU and no key. It needs the testbed's
database (data/deception_placement.db, built by scripts/setup.py). It writes
only to a temporary folder (profiles and secrets files there, through
IDECOP_AI_PROFILES and IDECOP_SECRETS_FILE) and to temporary plants under
data/plants/, which it removes. It changes no frozen file, computes no
evaluation measure, and never touches the testbed's AI columns.
"""
from __future__ import annotations

import hashlib
import json
import os
import shutil
import sqlite3
import stat
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

TMP = Path(tempfile.mkdtemp(prefix="ai-selftest-"))
os.environ["IDECOP_AI_PROFILES"] = str(TMP / "profiles.json")
os.environ["IDECOP_SECRETS_FILE"] = str(TMP / "secrets.env")
os.environ.pop("IDECOP_AI_ONPREM_ONLY", None)
os.environ.pop("STANDIN_KEY", None)

import ai_standin_server as standin  # noqa: E402
from fastapi import HTTPException  # noqa: E402

import src.api.main as api  # noqa: E402
from src.ai_suggest import client, keys, profiles, runner, schema, store  # noqa: E402
from src.plant_input import PLANTS_DIR, TESTBED_DB  # noqa: E402
from src.plant_input import workflow as wf  # noqa: E402
from src.plausibility import KEYS  # noqa: E402
from src.plausibility.prompt import SYSTEM_PROMPT, asset_context, messages  # noqa: E402

passed = []


def ok(cond, what):
    if not cond:
        raise SystemExit(f"FAIL  {what}")
    passed.append(what)
    print(f"ok  {what}")


def refused(fn, *args, code=None, **kw):
    try:
        fn(*args, **kw)
    except HTTPException as e:
        return e.status_code if code is None else e.status_code == code
    return False


def control(**kw):
    standin.STATE.update({"queue": kw.get("queue", []), "delay": kw.get("delay", 0.0)})
    if "key" in kw:
        standin.STATE["key"] = kw["key"]


NOSLEEP = lambda s: None  # noqa: E731
DUMMY, REAL, REVIEW = "example-ai-selftest", "ai-selftest-real", "example-ai-selftest-review"
ACCEPT = "example-ai-selftest-accept"
SECRET = "sk-selftest-SECRET-0123456789abcdef"


def build_plant(name):
    f = PLANTS_DIR / name
    shutil.rmtree(f, ignore_errors=True)
    shutil.copytree(PLANTS_DIR / "example-90001", f, ignore=shutil.ignore_patterns("*.db", "ai-runs", "*.json"))
    out = wf.build_folder(f)
    assert out["ok"], out
    return f / "plant.db"


def cards(db):
    c = store.connect(db)
    try:
        return {r["asset_id"]: dict(r) for r in c.execute("SELECT cl.*, a.name, a.asset_type FROM candidate_locations cl "
                                                           "JOIN assets a ON a.asset_id = cl.asset_id")}
    finally:
        c.close()


def frozen_hashes():
    m = json.loads((ROOT / "data" / "freeze" / "manifest.json").read_text())
    files = m.get("files", m)
    return {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in files}


def asgi(method, path, headers):
    """One request through the whole app, middleware included, without a server."""
    import asyncio
    sent = []

    async def receive():
        return {"type": "http.request", "body": b"", "more_body": False}

    async def send(m):
        sent.append(m)
    scope = {"type": "http", "asgi": {"version": "3.0"}, "http_version": "1.1", "method": method, "path": path,
             "raw_path": path.encode(), "query_string": b"", "root_path": "", "scheme": "http",
             "headers": [(k.lower().encode(), v.encode()) for k, v in headers.items()],
             "server": ("127.0.0.1", 8000), "client": ("127.0.0.1", 50000)}
    asyncio.run(api.app(scope, receive, send))
    return next(m["status"] for m in sent if m["type"] == "http.response.start")


def review_checks(base):
    """One check or more per finding of docs/04-ai-suggestions-review.md that changed code."""
    import threading
    import time
    from src.plausibility.prompt import context_hash
    # A1: only this computer's own screens
    ok(asgi("GET", "/ai/status", {"host": "rebind.example.net:8000"}) == 403
       and asgi("GET", "/ai/status", {"host": "127.0.0.1:8000"}) == 200
       and asgi("GET", "/health", {"host": "localhost:8000"}) == 200,
       "A1: a request addressed to another name (DNS rebinding) is refused; 127.0.0.1 and localhost answer")
    ok(asgi("POST", "/ai/profiles/none-such/activate", {"host": "127.0.0.1:8000", "origin": "https://other.example"}) == 403
       and asgi("POST", "/ai/profiles/none-such/activate", {"host": "127.0.0.1:8000", "origin": "http://localhost:5173"}) == 404
       and asgi("POST", "/ai/profiles/none-such/activate", {"host": "127.0.0.1:8000"}) == 404,
       "A1: a change sent from another web page is refused; the app's own page and scripts are not")
    # A2: on-premises means a private address
    g = profiles.validate({"id": "g", "base_url": "https://8.8.8.8/v1", "model": "m", "on_premises": True})
    ok(not profiles.on_premises(g) and "counts as off-site" in profiles.public(g)["on_premises_note"],
       "A2: a public server marked on-premises still counts as off-site, and the screen says why")
    os.environ["IDECOP_AI_ONPREM_HOSTS"] = "8.8.8.8"
    ok(profiles.on_premises(g) and profiles.public(g)["on_premises_note"] is None,
       "A2: a host the deployment lists in IDECOP_AI_ONPREM_HOSTS counts as on-premises")
    del os.environ["IDECOP_AI_ONPREM_HOSTS"]
    ok(profiles.on_premises(profiles.validate({"id": "l", "base_url": "http://10.1.2.3:8000/v1", "model": "m",
                                                "on_premises": True})), "A2: a private address marked on-premises is")
    # A8: no key in a profile's own fields
    for field, val in (("extra_body", {"api_token": "gsk_" + "a1B2c3D4e5F6g7H8i9J0"}), ("notes", "key " + SECRET),
                       ("base_url", "https://api.example.com/sk-" + "proj1234567890abcdef/v1")):
        try:
            profiles.validate({"id": "k", "base_url": "https://api.example.com/v1", "model": "m", field: val})
            ok(False, f"A8: a key pasted into the {field} is refused")
        except profiles.ProfileError as e:
            ok("API key" in str(e) and SECRET not in str(e), f"A8: a key pasted into the {field} is refused")
    # A9: secrets files written by Windows tools
    sec = TMP / "secrets.env"
    keep = sec.read_bytes()
    for enc in ("utf-8-sig", "utf-16"):
        sec.write_bytes("A9_KEY=a9-value-123456\r\n".encode(enc))
        ok(keys.lookup("A9_KEY") == ("a9-value-123456", "secrets file"), f"A9: a secrets file saved as {enc} is read")
    sec.write_bytes(b"\x80\x81 A9_KEY=x")
    st = keys.status("A9_KEY")
    ok(not st["found"] and "not readable text" in st["problem"], "A9: an unreadable secrets file is named, not a crash")
    try:
        keys.save("A9_KEY", "v-123456789")
        ok(False, "A9: Save key leaves an unreadable secrets file alone")
    except keys.KeyError_:
        ok(sec.read_bytes() == b"\x80\x81 A9_KEY=x", "A9: Save key leaves an unreadable secrets file alone")
    sec.write_bytes(keep)

    prof = profiles.validate({"id": "rv", "base_url": base, "model": "m", "api_key_env": "STANDIN_KEY"})
    control(key=SECRET)
    # A6: no redirect
    standin.STATE["elsewhere"].clear()
    control(queue=["redirect"], key=SECRET)
    try:
        client.chat(prof, [{"role": "user", "content": "x"}], sleep=NOSLEEP)
        ok(False, "A6: a redirect is not followed")
    except client.TransportError as e:
        ok(e.fatal and "redirected" in str(e) and not standin.STATE["elsewhere"],
           "A6: a redirect is not followed, so the key never reaches another address")
    # A7: no key over plain http off this computer
    n = len(standin.STATE["requests"])
    try:
        client.chat({**prof, "base_url": "http://api.example.invalid/v1"}, [{"role": "user", "content": "x"}], sleep=NOSLEEP)
        ok(False, "A7: a key is never sent unencrypted off this computer")
    except client.TransportError as e:
        ok(e.fatal and "unencrypted" in str(e) and len(standin.STATE["requests"]) == n,
           "A7: a key is never sent unencrypted off this computer")
    # A10: 422 fails one answer; a timeout says so
    control(queue=["422"], key=SECRET)
    try:
        client.chat(prof, [{"role": "user", "content": "x"}], sleep=NOSLEEP)
        ok(False, "A10: a 422 fails that answer only")
    except client.TransportError as e:
        ok(not e.fatal and e.status == 422, "A10: a 422 fails that answer only, and the run goes on")
    control(delay=0.6, key=SECRET)
    try:
        client.chat({**prof, "timeout_s": 0.2}, [{"role": "user", "content": "x"}], sleep=NOSLEEP)
        ok(False, "A10: a timeout is worded as a timeout")
    except client.TransportError as e:
        ok("did not answer within 0.2 s" in str(e), "A10: a timeout is worded as a timeout, not as an unreachable server")
    control(key=SECRET)
    # A5: Test uses the real answer schema
    control(queue=["reject_anyof"], key=SECRET)
    n0 = len(standin.STATE["requests"])
    t = client.test(prof, sleep=NOSLEEP)
    sent = [r["body"] for r in standin.STATE["requests"][n0:]]
    ok(t["suggest"] == "json_object" and "anyOf" in json.dumps(sent[0].get("response_format")),
       "A5: Test sends the real answer schema, so a server that refuses it is caught by Test, not by Generate")

    # Plant-level findings, on a plant of their own
    db = build_plant(REVIEW)
    api.set_database(api.DatabasePayload(plant=REVIEW))
    api.ai_add_profile(api.AiProfilePayload(profile={"id": "rv-run", "label": "Review", "base_url": base, "model": "m",
                                                     "api_key_env": "STANDIN_KEY", "on_premises": False}))
    api.ai_activate_profile("rv-run")
    rid = api.ai_start_run(api.AiRunPayload())["run_id"]
    runner.wait(db)
    first = min(cards(db))
    had = cards(db)[first]["ai_model"]
    # A4: a refused key keeps the first card's suggestion
    control(key="another-key")
    rid2 = api.ai_start_run(api.AiRunPayload())["run_id"]
    runner.wait(db)
    it = {i["asset_id"]: i for i in api.ai_get_run(rid2)["items"]}
    ok(cards(db)[first]["ai_model"] == had and it[first]["applied"].startswith("not applied: the run stopped here"),
       "A4: a run stopped by a refused key leaves the first card's earlier suggestion as it was")
    control(key=SECRET)
    # A11: Cancel ends the waits between retries at once
    control(queue=["500"] * 40, key=SECRET)
    t0 = time.monotonic()
    rid3 = runner.start(db, profiles.get(profiles.load(), "rv-run"), "generate")
    time.sleep(0.5)
    api.ai_cancel_run(rid3)
    runner.wait(db, timeout=30)
    r3 = api.ai_get_run(rid3)
    ok(r3["status"] == "cancelled" and time.monotonic() - t0 < 5 and cards(db)[first]["ai_model"] == had,
       "A11: Cancel stops a run during its waits at once, and the card in progress keeps its suggestion")
    control(key=SECRET)
    # A3: a card confirmed while a run puts its answers on the cards
    gate, inside = threading.Event(), threading.Event()
    real = store.context_hash

    def held(ctx):
        inside.set()
        gate.wait(5)
        return real(ctx)
    store.context_hash = held
    try:
        rid4 = api.ai_start_run(api.AiRunPayload())["run_id"]
        inside.wait(20)
        other = sorted(cards(db))[3]
        res = {}
        th = threading.Thread(target=lambda: res.update(c=api.confirm_candidate(
            other, api.ConfirmPayload(decoy_exists="no", reason="scored by hand during the run"))))
        th.start()
        time.sleep(0.4)
        gate.set()
        th.join(20)
        runner.wait(db)
    finally:
        store.context_hash = real
    r4 = api.ai_get_run(rid4)
    ok(r4["status"] == "done" and r4["n_applied"] > 0 and res.get("c", {}).get("human_confirmed") == 1,
       "A3: a card confirmed while a run's answers go onto the cards waits its turn, and the run is not lost")
    # A12: nothing to ask
    for a, c in cards(db).items():
        if not c["human_confirmed"]:
            api.confirm_candidate(a, api.ConfirmPayload(
                decoy_exists=c["ai_suggested_decoy_exists"], attacker_reach=c["ai_suggested_attacker_reach"],
                useful_signal=c["ai_suggested_useful_signal"],
                reliable_indicator=c["ai_suggested_reliable_indicator"], reason="accepted"))
    n_runs = len(api.ai_list_runs()["runs"])
    try:
        api.ai_start_run(api.AiRunPayload())
        ok(False, "A12: a run with nothing to ask is refused")
    except HTTPException as e:
        ok(e.status_code == 409 and "Nothing to ask" in e.detail and len(api.ai_list_runs()["runs"]) == n_runs,
           "A12: a run with nothing to ask is refused in plain words and not recorded")
    # A13: the newer-answer note follows the card and only while it is confirmed
    conn = store.connect(db)
    name = conn.execute("SELECT name FROM assets WHERE asset_id = ?", (first,)).fetchone()[0]
    rk = store.insert_run(conn, started_at=store.now(), status="done", scope="generate", profile_id="x", profile_label="x",
                          profile_json="{}", host="h", on_premises=1, model="m", system_prompt_sha256="0", n_cards=1)
    store.insert_item(conn, rk, {"asset_id": first, "asset_name": name, "context_sha256": context_hash(asset_context(conn, first)),
                                 "status": "ok", **{c: None for c in store.AI_COLS}, "ai_suggested_decoy_exists": "no",
                                 "generated_at": store.now()})
    store.apply_run(conn, rk)
    conn.close()
    ok({c["asset_id"]: c for c in api.list_candidates()}[first]["ai_source"].get("newer_run_id") == rk,
       "A13: a confirmed card says a newer answer was kept out")
    f = PLANTS_DIR / REVIEW / "asset_profiles.csv"
    import csv
    import io
    rows = list(csv.DictReader(io.StringIO(f.read_text(encoding="utf-8-sig"))))
    for row in rows:
        if row["name"] == name:
            row["role"] += " (changed by the self-test)"
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=list(rows[0]), lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
    f.write_text(buf.getvalue(), encoding="utf-8")
    assert wf.build_folder(PLANTS_DIR / REVIEW, overwrite=True)["ok"]
    after = {c["asset_id"]: c for c in api.list_candidates()}
    reopened = after[first]   # only its profile text changed, so its number is the same
    ok(not reopened["human_confirmed"] and not (reopened["ai_source"] or {}).get("newer_run_id"),
       "A13: after a rebuild reopens the card, it no longer says it was confirmed")
    # A14: no confirmation against a suggestion the screen never showed
    cs = cards(db)
    target = next(a for a, c in cs.items() if not c["human_confirmed"])
    ok(refused(api.confirm_candidate, target, api.ConfirmPayload(decoy_exists="no", reason="r",
                                                                 ai_model_seen="an older suggestion"), code=409),
       "A14: a card whose suggestion changed since the screen loaded is refused, not confirmed")
    out = api.confirm_candidate(target, api.ConfirmPayload(decoy_exists="no", reason="r",
                                                           ai_model_seen=cs[target]["ai_model"]))
    ok(out["human_confirmed"] == 1, "A14: with the suggestion it showed, the card is confirmed as before")
    # A15, A16, A17 on a plant that is not an example
    build_plant(REAL)
    api.set_database(api.DatabasePayload(plant=REAL))
    try:
        api.ai_start_run(api.AiRunPayload(accept_cloud_warning=True, cloud_host="api.other.example"))
        ok(False, "A15: a tick given for another host is not accepted")
    except HTTPException as e:
        ok(e.status_code == 409 and e.detail["code"] == "cloud_warning" and "Tick the box again" in e.detail["message"],
           "A15: a tick given for another host is not accepted")
    os.environ["IDECOP_AI_ONPREM_ONLY"] = "1"
    ok(refused(api.ai_activate_profile, "rv-run", code=409), "A16: under IDECOP_AI_ONPREM_ONLY an off-site profile cannot be made active")
    del os.environ["IDECOP_AI_ONPREM_ONLY"]
    os.environ["A17_KEY"] = "from-the-environment-1"
    ok(api.ai_save_key(api.AiKeyPayload(name="A17_KEY", value="from-the-box-123"))["environment_wins"] is True
       and api.ai_save_key(api.AiKeyPayload(name="A17_OTHER", value="from-the-box-456"))["environment_wins"] is False,
       "A17: Save key says when the environment's key of that name is used first")
    del os.environ["A17_KEY"]
    blob = db.read_bytes() + (PLANTS_DIR / REAL / "plant.db").read_bytes()
    ok(SECRET.encode() not in blob, "the key is still nowhere in either plant's database")


def main():
    srv = standin.serve(0)
    port = srv.server_address[1]
    base = f"http://127.0.0.1:{port}/v1"
    testbed_before = hashlib.sha256(TESTBED_DB.read_bytes()).hexdigest()
    frozen_before = frozen_hashes()
    before_db = api.DB_PATH
    try:
        # ---- 1. profiles
        ex = profiles.load()
        ok(ex["active"] is None and [p["id"] for p in ex["profiles"]][:2] == ["groq-gpt-oss-120b", "cerebras-gpt-oss-120b"],
           "the example profiles load, Groq's gpt-oss-120b first, none active")
        g = ex["profiles"][0]
        ok(g["base_url"] == "https://api.groq.com/openai/v1" and g["model"] == "openai/gpt-oss-120b"
           and g["structured_output"] == "json_schema" and g["api_key_env"] == "GROQ_API_KEY",
           "the recommended profile is D56's: Groq, openai/gpt-oss-120b, strict JSON schema, key by name")
        good = {"id": "t1", "label": "T", "base_url": base, "model": "m"}
        for bad, why in [({**good, "id": "Bad Id"}, "a short name with spaces"),
                         ({**good, "base_url": "https://user:pw@api.example.com/v1"}, "a password in the address"),
                         ({**good, "base_url": "https://api.example.com/v1?key=abc"}, "a key in the address"),
                         ({**good, "base_url": "ftp://x/v1"}, "a non-HTTP address"),
                         ({**good, "api_key_env": "sk-live-123"}, "a key pasted where its name belongs"),
                         ({**good, "extra_body": {"model": "x"}}, "extra settings that replace the model"),
                         ({**good, "max_tokens": 10}, "an answer length below 100"),
                         ({**good, "surprise": 1}, "an unknown field")]:
            try:
                profiles.validate(bad)
                ok(False, f"a profile with {why} is refused")
            except profiles.ProfileError:
                ok(True, f"a profile with {why} is refused")
        ok(profiles.on_premises(profiles.validate(good)), "127.0.0.1 counts as on-premises")
        ok(not profiles.on_premises(profiles.validate({**good, "base_url": "https://api.groq.com/openai/v1"})),
           "a cloud address does not")
        ok(not profiles.on_premises(profiles.validate({**good, "base_url": "http://192.168.80.1:11434/v1"}))
           and profiles.on_premises(profiles.validate({**good, "base_url": "http://192.168.80.1:11434/v1",
                                                       "on_premises": True})),
           "a LAN server counts as on-premises only when the profile says so")

        # ---- 2. keys
        keys.save("STANDIN_KEY", "from-file-value-1")
        ok(keys.lookup("STANDIN_KEY") == ("from-file-value-1", "secrets file"), "a key is found in the secrets file")
        os.environ["STANDIN_KEY"] = "from-env-value-2"
        ok(keys.lookup("STANDIN_KEY") == ("from-env-value-2", "environment"), "the environment comes before the file")
        del os.environ["STANDIN_KEY"]
        keys.save("STANDIN_KEY", SECRET)
        text = (TMP / "secrets.env").read_text()
        ok(text.count("STANDIN_KEY=") == 1 and SECRET in text, "saving a key again replaces it")
        if os.name == "posix":
            ok(stat.S_IMODE((TMP / "secrets.env").stat().st_mode) == 0o600, "the secrets file is readable by its owner only")
        ok(keys.status("STANDIN_KEY") == {"name": "STANDIN_KEY", "needed": True, "found": True, "source": "secrets file",
                                          "problem": None},
           "the key's status names where it is, never its value")
        ok(SECRET not in keys.mask(f"Bearer {SECRET} and {SECRET}") and "***" in keys.mask(f"x {SECRET}"),
           "keys are masked out of any text")
        try:
            keys.save("BAD NAME", "x")
            ok(False, "a key name with a space is refused")
        except keys.KeyError_:
            ok(True, "a key name with a space is refused")

        # ---- 3. the answer schema
        def walk(node, path="root"):
            if isinstance(node, dict):
                if node.get("type") == "object":
                    assert node.get("additionalProperties") is False, path
                    assert sorted(node["required"]) == sorted(node["properties"]), path
                for bad in ("pattern", "format", "minItems", "maxItems", "nullable", "oneOf", "allOf"):
                    assert bad not in node, (path, bad)
                for k, v in node.items():
                    if k == "properties":   # property names are data, not keywords
                        for name, sub in v.items():
                            walk(sub, f"{path}.properties.{name}")
                    else:
                        walk(v, f"{path}.{k}")
            elif isinstance(node, list):
                for i, v in enumerate(node):
                    walk(v, f"{path}[{i}]")
        walk(schema.ANSWER_SCHEMA)
        ok(True, "the answer schema keeps the strict rules: every field required, no extras, no unsupported keyword")
        ok(set(schema.ANSWER_SCHEMA["properties"]) == {"feasibility", "interaction", "intelligence_yield",
                                                        "malice_fidelity"},
           "the schema has exactly the frozen OUTPUT_SHAPE's four criteria")

        # ---- 4. the client
        prof = profiles.validate({**good, "api_key_env": "STANDIN_KEY", "temperature": 0, "seed": 7,
                                  "token_param": "max_completion_tokens",
                                  "extra_body": {"reasoning_effort": "medium"}})
        control(key=SECRET)
        standin.STATE["requests"].clear()
        r = client.chat(prof, [{"role": "user", "content": "Return the JSON object {\"ok\": true} and nothing else."}],
                        sleep=NOSLEEP)
        body = standin.STATE["requests"][-1]["body"]
        ok(body["response_format"]["type"] == "json_schema" and body["response_format"]["json_schema"]["strict"] is True,
           "the request asks for the strict JSON schema")
        ok(body["temperature"] == 0 and body["seed"] == 7 and body["max_completion_tokens"] == prof["max_tokens"]
           and "max_tokens" not in body and body["reasoning_effort"] == "medium",
           "temperature, seed, the length setting's name and extra settings are sent as the profile says")
        ok(r["content"] == '{"ok": true}', "the key goes in the Authorization header and the answer is read")
        control(queue=["429", "500"])
        r = client.chat(prof, [{"role": "user", "content": "Return the JSON object {\"ok\": true} and nothing else."}],
                        sleep=NOSLEEP)
        ok(r["attempts"] == 3, "429 and 500 are retried, and the third try answers")
        control(queue=["429"] * 4)
        try:
            client.chat(prof, [{"role": "user", "content": "x"}], sleep=NOSLEEP)
            ok(False, "a rate limit that lasts is reported in plain words")
        except client.TransportError as e:
            ok(not e.fatal and "rate limit was reached" in str(e), "a rate limit that lasts is reported in plain words, "
               "and the run goes on to the next card")
        control(queue=["401"])
        try:
            client.chat(prof, [{"role": "user", "content": "x"}], sleep=NOSLEEP)
            ok(False, "a refused key stops at once")
        except client.TransportError as e:
            ok(e.fatal and e.status == 401 and SECRET not in str(e), "a refused key stops at once, without the key in the message")
        po = {**prof, "structured_output": "prompt_only"}
        client.chat(po, [{"role": "user", "content": "Return the JSON object {\"ok\": true} and nothing else."}],
                    sleep=NOSLEEP)
        ok("response_format" not in standin.STATE["requests"][-1]["body"], "prompt_only sends no answer format")
        missing = {**prof, "api_key_env": "NO_SUCH_KEY_X"}
        try:
            client.chat(missing, [{"role": "user", "content": "x"}], sleep=NOSLEEP)
            ok(False, "a missing key is reported before any request")
        except client.TransportError as e:
            ok(e.fatal and "NO_SUCH_KEY_X" in str(e), "a missing key is reported before any request")

        # ---- 5. Test
        t = client.test(prof, sleep=NOSLEEP)
        ok(t["ok"] and t["suggest"] is None, "Test passes on a working profile")
        control(queue=["reject_schema"])
        t = client.test(prof, sleep=NOSLEEP)
        ok(t["ok"] and t["suggest"] == "json_object", "Test falls back when a server refuses the JSON schema, and says so")
        # Test then answers one real card, the demo plant's, through the frozen run() (user's report, 12 Dec)
        sample = client.sample_card()
        sample_msgs = messages(sample)
        allowed = [client.TEST_MESSAGES, sample_msgs]
        ok(all(x["body"]["messages"] in allowed for x in standin.STATE["requests"][-4:]),
           "Test sends only its fixed check and one sample card from the demo plant, nothing of a loaded plant")
        ok(t["steps"][-1]["step"] == "card" and t["steps"][-1]["ok"] and t["seconds_per_card"] is not None
           and sample["name"] in t["steps"][-1]["detail"],
           "Test reports that the model answered a real card, which card, and how long it took")
        control(queue=["ok", "badjson", "badjson"])
        t = client.test(prof, sleep=NOSLEEP)
        ok(not t["ok"] and t["steps"][-2]["ok"] and t["steps"][-1]["step"] == "card" and not t["steps"][-1]["ok"]
           and "no usable answer" in t["steps"][-1]["detail"],
           "a model that passes the connection check but cannot answer a real card fails Test, and says so")
        control(queue=["ok", "length", "length"])
        t = client.test(prof, sleep=NOSLEEP)
        ok(not t["ok"] and "cut off" in t["steps"][-1]["detail"], "a card cut off at the answer length fails Test in plain words")
        control(queue=["ok", "shortctx"])
        t = client.test(prof, sleep=NOSLEEP)
        ok(t["ok"] and any(s.get("warning") and "context length" in s["detail"] for s in t["steps"]),
           "a server that reads only part of the prompt is flagged, so a short local context is caught")
        control(queue=[])
        import socket
        with socket.socket() as sk:   # a port with nothing on it, like a local model server not started
            sk.bind(("127.0.0.1", 0))
            closed = sk.getsockname()[1]
        t = client.test({**prof, "api_key_env": "", "base_url": f"http://127.0.0.1:{closed}/v1"}, sleep=NOSLEEP)
        ok(not t["ok"] and "nothing is answering" in t["steps"][-1]["detail"],
           "a local model server that is not running fails Test in plain words")

        # ---- 6. Generate on a dummy plant, through the API
        db = build_plant(DUMMY)
        api.set_database(api.DatabasePayload(plant=DUMMY))
        st = api.ai_status()
        ok(st["allowed"] and st["dummy"] and st["active_profile"] is None, "Generate is allowed on an example- plant")
        cloud = {**good, "id": "standin-cloud", "label": "Stand-in (as if cloud)", "api_key_env": "STANDIN_KEY",
                 "on_premises": False, "token_param": "max_completion_tokens"}
        api.ai_add_profile(api.AiProfilePayload(profile=cloud))
        ok(refused(api.ai_add_profile, api.AiProfilePayload(profile=cloud), code=409), "two profiles cannot share a name")
        ok(refused(api.ai_start_run, api.AiRunPayload(), code=409), "Generate needs an active profile")
        # Make active tests the model first (the user's report of 12 December 2026)
        control(queue=["ok", "badjson", "badjson"])
        try:
            api.ai_activate_profile("standin-cloud")
            ok(False, "Make active refuses a profile whose model fails its test")
        except HTTPException as e:
            ok(e.status_code == 409 and e.detail["code"] == "test_failed" and "was not made active" in e.detail["message"]
               and api.ai_list_profiles()["active"] is None,
               "Make active runs the test first and refuses a profile whose model fails it, saying why")
        lt = next(p for p in api.ai_list_profiles()["profiles"] if p["id"] == "standin-cloud")["last_test"]
        ok(lt and lt["ok"] is False and lt["current"] and lt["summary"] and lt["at"],
           "the failed test is kept with its time and reason, and the screen gets it")
        control(queue=["ok", "badjson", "badjson"])
        forced = api.ai_activate_profile("standin-cloud", api.AiActivatePayload(force=True))
        ok(forced["active"] == "standin-cloud" and forced["forced"], "Make active anyway works, and says it was forced")
        st = api.ai_status()
        ok(st["active_profile"]["last_test"]["ok"] is False, "Screen 3 is told that the active profile failed its test")
        control(queue=[])
        n_before = len(standin.STATE["requests"])
        done = api.ai_activate_profile("standin-cloud")
        n_after = len(standin.STATE["requests"])
        ok(done["tested"] and done["last_test"]["ok"] and n_after - n_before == 2,
           "after a failed test, Make active tests again (the check and the sample card) and records the pass")
        again = api.ai_activate_profile("standin-cloud")
        ok(not again["tested"] and len(standin.STATE["requests"]) == n_after,
           "a passing test of the same settings from the last 15 minutes is reused, so nothing is sent again")
        tested = api.ai_test_profile("standin-cloud")
        ok(tested["ok"] and tested["last_test"]["ok"] and tested["last_test"]["seconds_per_card"] is not None,
           "Test keeps its outcome too, with the time a card took")
        api.ai_activate_profile("standin-cloud")
        listed = api.ai_list_profiles()
        ok(listed["active"] == "standin-cloud" and SECRET not in json.dumps(listed),
           "the profile list names the active profile and never holds a key")
        standin.STATE["requests"].clear()
        rid = api.ai_start_run(api.AiRunPayload())["run_id"]
        runner.wait(db)
        run = api.ai_get_run(rid)
        ok(run["status"] == "done" and run["n_ok"] == run["n_cards"] == 13 and run["n_applied"] == 13,
           "a cloud profile runs without asking on dummy data, and all 13 cards get a suggestion")
        ok(run["cloud_warning_accepted"] == 0, "no warning was needed or recorded on dummy data")
        cs = cards(db)
        ok(len(cs) == 13 and all(c["ai_model"] and "via standin-cloud (run 1)" in c["ai_model"] for c in cs.values()),
           "each card's ai_model names the model, profile and run")
        ok(all(not c["human_confirmed"] and c["criterion_decoy_exists"] is None for c in cs.values()),
           "no reviewer answer is written: the AI columns only (D26)")
        cand = api.list_candidates()
        src = [c["ai_source"] for c in cand]
        ok(all(s and s["profile_label"] == "Stand-in (as if cloud)" and s["model"] == "m" and s["generated_at"]
               for s in src), "Screen 3's cards carry the profile, model and time of their suggestion")
        conn = store.connect(db)
        r0 = conn.execute("SELECT * FROM ai_runs WHERE run_id = ?", (rid,)).fetchone()
        ok(r0["system_prompt_sha256"] == hashlib.sha256(SYSTEM_PROMPT.encode()).hexdigest()
           and r0["schema_sha256"] == schema.schema_sha256() and r0["key_source"] == "secrets file",
           "the run records the frozen prompt's hash, the schema's hash and where the key came from")
        first = conn.execute("SELECT asset_id FROM ai_run_items WHERE run_id = ? ORDER BY asset_id LIMIT 1",
                             (rid,)).fetchone()[0]
        expected = messages(asset_context(conn, first))
        conn.close()
        sent = [x["body"]["messages"] for x in standin.STATE["requests"]]
        ok(expected in sent, "the model is sent exactly the frozen prompt's messages for each card")
        blob = db.read_bytes()
        ok(SECRET.encode() not in blob, "the key is nowhere in the plant's database")
        ok(SECRET not in json.dumps(api.ai_list_runs()) and SECRET not in json.dumps(cand),
           "the key is in no API answer")

        # ---- 7. Generate again: D26's rules
        ids = sorted(a for a, c in cs.items() if c["asset_type"] != "Attacker")
        a_conf, a_hand = ids[1], ids[2]
        c_conf = cs[a_conf]
        api.confirm_candidate(a_conf, api.ConfirmPayload(
            decoy_exists=c_conf["ai_suggested_decoy_exists"], attacker_reach=c_conf["ai_suggested_attacker_reach"],
            useful_signal=c_conf["ai_suggested_useful_signal"], reliable_indicator=c_conf["ai_suggested_reliable_indicator"],
            reason="checked against the card"))
        conn = store.connect(db)
        conn.execute(f"UPDATE candidate_locations SET {', '.join(c + ' = NULL' for c in store.AI_COLS)}, "
                     "ai_reasoning = NULL, ai_model = NULL WHERE asset_id = ?", (a_hand,))
        conn.execute("DELETE FROM ai_card_source WHERE asset_id = ?", (a_hand,))
        conn.commit()
        conn.close()
        api.confirm_candidate(a_hand, api.ConfirmPayload(decoy_exists="no", reason="scored by hand first"))
        before = cards(db)
        rid2 = api.ai_start_run(api.AiRunPayload())["run_id"]
        runner.wait(db)
        after = cards(db)
        run2 = api.ai_get_run(rid2)
        ok(run2["n_cards"] == 12, "a second Generate scores the open cards and the hand-scored one, not the confirmed one")
        ok(after[a_conf]["ai_model"] == before[a_conf]["ai_model"], "a confirmed card keeps the suggestion it was confirmed against")
        ok(after[a_hand]["ai_model"] and "(run 2)" in after[a_hand]["ai_model"]
           and after[a_hand]["criterion_decoy_exists"] == "no" and after[a_hand]["human_confirmed"] == 1,
           "a card scored by hand gets the AI's answer beside the reviewer's, which stay as they were")
        ok(all("(run 2)" in after[a]["ai_model"] for a in ids if a not in (a_conf,)),
           "the open cards show the fresh run")
        items = {i["asset_id"]: i for i in run2["items"]}
        ok(items[a_hand]["applied"].startswith("filled"), "the run says which cards were filled beside a hand score")
        # a third run that only the store sees: the confirmed card gets a newer answer kept in history
        conn = store.connect(db)
        rid3 = store.insert_run(conn, started_at=store.now(), status="done", scope="generate", profile_id="x",
                                profile_label="x", profile_json="{}", host="h", on_premises=1, model="m",
                                system_prompt_sha256="0", n_cards=3)
        from src.plausibility.prompt import context_hash
        base_item = {c: None for c in store.AI_COLS}
        store.insert_item(conn, rid3, {"asset_id": a_conf, "asset_name": c_conf["name"],
                                       "context_sha256": context_hash(asset_context(conn, a_conf)), "status": "ok",
                                       **{**base_item, "ai_suggested_decoy_exists": "no"}, "generated_at": store.now()})
        open_ids = [a for a in ids if a not in (a_conf, a_hand)]
        store.insert_item(conn, rid3, {"asset_id": open_ids[0], "asset_name": cs[open_ids[0]]["name"],
                                       "context_sha256": "0000000000000000", "status": "ok",
                                       **{**base_item, "ai_suggested_decoy_exists": "no"}, "generated_at": store.now()})
        store.insert_item(conn, rid3, {"asset_id": open_ids[1], "asset_name": cs[open_ids[1]]["name"],
                                       "context_sha256": context_hash(asset_context(conn, open_ids[1])),
                                       "status": "failed", **base_item, "error": "bad", "generated_at": store.now()})
        counts = store.apply_run(conn, rid3)
        conn.close()
        after3 = cards(db)
        ok(counts["kept"] == 1 and after3[a_conf]["ai_model"] == before[a_conf]["ai_model"],
           "a newer answer for a confirmed card stays in the history only")
        ok(counts["changed"] == 1 and after3[open_ids[0]]["ai_model"] == after[open_ids[0]]["ai_model"],
           "an answer made from other facts is not put on the card (D30)")
        ok(counts["cleared"] == 1 and after3[open_ids[1]]["ai_model"] is None
           and all(after3[open_ids[1]][c] is None for c in store.AI_COLS),
           "an open card with no usable answer shows no suggestion, not an older one")
        cand = {c["asset_id"]: c for c in api.list_candidates()}
        ok(cand[a_conf]["ai_source"].get("newer_run_id") == rid3, "Screen 3 is told a newer answer exists for a confirmed card")

        # ---- 8. failures inside a run
        control(queue=["500"] * 8, key=SECRET)
        rid4 = runner.start(db, profiles.get(profiles.load(), "standin-cloud"), "retry", sleep=NOSLEEP)
        runner.wait(db)
        run4 = api.ai_get_run(rid4)
        bad = [i for i in run4["items"] if i["status"] == "failed"]
        ok(run4["status"] == "done" and bad and "500" in (bad[0]["error"] or ""),
           "a server that keeps failing fails that card only, with the reason, and the run goes on")
        control(queue=["length", "length"])
        conn = store.connect(db)
        conn.execute(f"UPDATE candidate_locations SET {', '.join(c + ' = NULL' for c in store.AI_COLS)}, "
                     "ai_reasoning = NULL, ai_model = NULL WHERE human_confirmed = 0")
        conn.commit()
        conn.close()
        rid5 = runner.start(db, profiles.get(profiles.load(), "standin-cloud"), "retry", sleep=NOSLEEP)
        runner.wait(db)
        it5 = api.ai_get_run(rid5)["items"]
        ok(it5[0]["status"] == "failed" and "cut off" in it5[0]["error"] and it5[0]["attempts"] == 2,
           "an answer cut off at the length limit is retried once, then reported in plain words")
        ok(all(i["status"] == "ok" for i in it5[1:]), "the other cards of that run are scored")
        control(queue=["badjson", "badjson"])
        rid6 = runner.start(db, profiles.get(profiles.load(), "standin-cloud"), "retry", sleep=NOSLEEP)
        runner.wait(db)
        it6 = api.ai_get_run(rid6)["items"]
        ok(it6[0]["status"] == "failed" and "JSON" in it6[0]["error"],
           "an unreadable answer gets the frozen run()'s one retry, then no suggestion")
        control(key="a-different-key")
        conn = store.connect(db)
        conn.execute(f"UPDATE candidate_locations SET {', '.join(c + ' = NULL' for c in store.AI_COLS)}, "
                     "ai_reasoning = NULL, ai_model = NULL WHERE human_confirmed = 0")
        conn.commit()
        conn.close()
        rid7 = runner.start(db, profiles.get(profiles.load(), "standin-cloud"), "retry", sleep=NOSLEEP)
        runner.wait(db)
        run7 = api.ai_get_run(rid7)
        ok(run7["status"] == "failed" and run7["n_done"] == 1 and "refused the key" in run7["message"]
           and SECRET not in json.dumps(run7), "a refused key stops the run after the first card, and says why")
        control(key=SECRET, delay=0.2)
        rid8 = runner.start(db, profiles.get(profiles.load(), "standin-cloud"), "retry", sleep=NOSLEEP)
        import time
        time.sleep(0.3)
        ok(refused(api.build_plant, DUMMY, code=409), "the plant cannot be rebuilt while a run is going")
        ok(api.ai_cancel_run(rid8)["cancelling"] == rid8, "a run can be cancelled")
        runner.wait(db)
        run8 = api.ai_get_run(rid8)
        ok(run8["status"] == "cancelled" and 0 < run8["n_done"] < run8["n_cards"],
           "a cancelled run stops before the next card and keeps what it scored")
        control(key=SECRET)
        ok(refused(api.ai_cancel_run, rid8, code=409), "a finished run cannot be cancelled")

        # ---- 9. a run left running by a stopped backend
        conn = store.connect(db)
        ghost = store.insert_run(conn, started_at=store.now(), status="running", scope="generate", profile_id="x",
                                 profile_label="x", profile_json="{}", host="h", on_premises=1, model="m",
                                 system_prompt_sha256="0")
        conn.close()
        runs = {r["run_id"]: r for r in api.ai_list_runs()["runs"]}
        ok(runs[ghost]["status"] == "interrupted", "a run left running by a stopped backend is marked interrupted")

        # ---- 10. export, and the rebuild keeps the history
        exp = Path(api.ai_export_run(rid)["file"])
        lines = exp.read_text(encoding="utf-8").splitlines()
        ok(exp == PLANTS_DIR / DUMMY / "ai-runs" / f"run-{rid}.jsonl" and json.loads(lines[0])["run"]["run_id"] == rid
           and len(lines) == 14 and SECRET not in exp.read_text(), "a run exports to the plant's ai-runs folder, without the key")
        n_runs = len(api.ai_list_runs()["runs"])
        before = {c["asset_id"]: c for c in api.list_candidates()}
        out = wf.build_folder(PLANTS_DIR / DUMMY, overwrite=True)
        carried = out["report"].get("ai_history_carried") or {}
        ok(out["ok"] and carried.get("runs") == n_runs and len(api.ai_list_runs()["runs"]) == n_runs,
           "a rebuild keeps the whole run history")
        cand2 = {c["asset_id"]: c for c in api.list_candidates()}
        with_src = sum(1 for c in cand2.values() if c["ai_source"] and c["ai_source"].get("run_id"))
        for a in cand2:
            if (cand2[a]["ai_model"] != before[a]["ai_model"]
                    or (cand2[a]["ai_source"] or {}).get("run_id") != (before[a]["ai_source"] or {}).get("run_id")):
                print(f"      card {a}: before {before[a]['ai_model']!r} run "
                      f"{(before[a]['ai_source'] or {}).get('run_id')}, after {cand2[a]['ai_model']!r} run "
                      f"{(cand2[a]['ai_source'] or {}).get('run_id')}")
        if with_src != carried.get("sources"):
            print(f"      sources after {with_src}, carried {carried}, before "
                  f"{sum(1 for c in before.values() if c['ai_source'])}, kept {len(out['report'].get('review_carried', {}).get('kept', []))}")
        ok(all(cand2[a]["ai_model"] == before[a]["ai_model"]
               and (cand2[a]["ai_source"] or {}).get("run_id") == (before[a]["ai_source"] or {}).get("run_id")
               for a in cand2)
           and with_src == carried.get("sources") == sum(1 for c in before.values() if c["ai_source"]),
           "after a rebuild each unchanged card keeps its suggestion and its source")

        # ---- 10b. the Files tab of the Plant input screen (the user's request of 12 December 2026)
        from src.plant_input import files as plant_files
        import io
        import zipfile
        listing = api.plant_files_list(DUMMY)
        groups = {g["key"]: [f["path"] for f in g["files"]] for g in listing["groups"]}
        ok({"sheets", "database", "reports", "ai-runs"} <= set(groups) and "zones.csv" in groups["sheets"]
           and "plant.db" in groups["database"] and f"ai-runs/run-{rid}.jsonl" in groups["ai-runs"]
           and listing["folder"] == str((PLANTS_DIR / DUMMY).resolve()),
           "Files: every file of the plant is listed by kind, with the folder it is in")
        f0 = next(f for g in listing["groups"] for f in g["files"] if f["path"] == f"ai-runs/run-{rid}.jsonl")
        ok(f0["location"] == str((PLANTS_DIR / DUMMY / "ai-runs" / f"run-{rid}.jsonl").resolve()) and f0["size"] > 0
           and f0["modified"], "Files: each file has its full place on disk, its size and when it changed")
        runs_listed = {r["run_id"]: r for r in listing["runs"]}
        ok(runs_listed[rid]["file"] == f"ai-runs/run-{rid}.jsonl"
           and sum(1 for r in runs_listed.values() if r["file"]) == 1 and len(runs_listed) == n_runs,
           "Files: the plant's AI runs are listed from its database, each saying whether it was exported to a file")
        one = api.plant_files_download(DUMMY, api.FilesPayload(files=["zones.csv"]))
        ok(one.body == (PLANTS_DIR / DUMMY / "zones.csv").read_bytes() and 'filename="zones.csv"' in one.headers["content-disposition"],
           "Files: one file downloads as it is")
        two = api.plant_files_download(DUMMY, api.FilesPayload(files=["zones.csv", f"ai-runs/run-{rid}.jsonl"]))
        names = zipfile.ZipFile(io.BytesIO(two.body)).namelist()
        ok(sorted(names) == sorted([f"{DUMMY}/zones.csv", f"{DUMMY}/ai-runs/run-{rid}.jsonl"])
           and two.media_type == "application/zip",
           "Files: several files download as one zip, each at its place inside the plant's folder")
        ok(refused(api.plant_files_download, DUMMY, api.FilesPayload(files=["../testbed/zones.csv"]), code=404)
           and refused(api.plant_files_download, DUMMY, api.FilesPayload(files=[str(TESTBED_DB)]), code=404)
           and refused(api.plant_files_reveal, DUMMY, api.RevealPayload(file="../../README.md"), code=404)
           and refused(api.plant_files_list, "../data", code=422),
           "Files: nothing outside the plant's own folder can be named")
        rv = api.plant_files_reveal(DUMMY, api.RevealPayload(file="zones.csv"))
        ok(rv["opened"] or (rv["message"] and str((PLANTS_DIR / DUMMY / "zones.csv").resolve()) in rv["message"]),
           "Files: Show in folder opens the file window, or, where there is none, says where the file is")
        calls = []
        real_system = plant_files.platform.system
        try:
            plant_files.platform.system = lambda: "Windows"
            plant_files.reveal(Path(r"C:\plants\p\zones.csv"), True, run=lambda cmd, **kw: calls.append(cmd))
            plant_files.platform.system = lambda: "Darwin"
            plant_files.reveal(Path("/plants/p"), False, run=lambda cmd, **kw: calls.append(cmd))
        finally:
            plant_files.platform.system = real_system
        ok(calls == ['explorer /select,"C:\\plants\\p\\zones.csv"', ["open", "/plants/p"]],
           "Files: on Windows the file is shown selected in File Explorer; on a Mac in Finder")
        ex = api.plant_files_export_runs(DUMMY, api.ExportRunsPayload())
        after = api.plant_files_list(DUMMY)
        ok(len(ex["written"]) == n_runs - len(ex["skipped"]) and all(r["file"] for r in after["runs"] if r["status"] != "running")
           and all((PLANTS_DIR / DUMMY / w["file"]).is_file() for w in ex["written"]),
           "Files: Export all runs writes each finished run to the ai-runs folder, and the list shows it")
        ok(refused(api.plant_files_export_runs, DUMMY, api.ExportRunsPayload(run_ids=[9999]), code=404)
           and refused(api.plant_files_export_runs, "testbed", api.ExportRunsPayload(), code=409),
           "Files: an unknown run is refused, and a plant with no runs says how to make one")
        tb = api.plant_files_list("testbed")
        ok(tb["runs"] == [] and any(g["key"] == "sheets" for g in tb["groups"]),
           "Files: the demo plant's folder lists its sheets, and has no AI runs")

        # ---- 10c. Accept AI answer (D57, the user's choice of 12 December 2026)
        import review_io
        control(queue=[], key=SECRET)
        api.ai_start_run(api.AiRunPayload())
        runner.wait(db)
        cand = {c["asset_id"]: c for c in api.list_candidates()}
        offer = [a for a, c in cand.items() if c["can_accept_ai"]]
        ok(offer and all(not cand[a]["human_confirmed"] and cand[a]["ai_model"] for a in offer)
           and not any(c["can_accept_ai"] for c in cand.values() if c["human_confirmed"] or not c["ai_model"]),
           "Accept AI answer is offered only on an open card that shows an AI suggestion")
        multi = next(a for a in offer if cand[a]["n_paths"] > 1 and cand[a]["ai_suggested_decoy_exists"] != "no")
        cm = cand[multi]
        ok(refused(api.accept_ai_answer, multi, api.AcceptPayload(ai_model_seen="an older suggestion"), code=409)
           and not cards(db)[multi]["human_confirmed"],
           "a card whose suggestion changed after the page loaded is not accepted")
        acc = api.accept_ai_answer(multi, api.AcceptPayload(ai_model_seen=cm["ai_model"]))
        after = cards(db)[multi]
        ok(after["human_confirmed"] == 1
           and all(after[f"criterion_{k}"] == cm[f"ai_suggested_{k}"] for k in KEYS)
           and after["passes_plausibility"] == after["is_candidate"] == 1,
           "Accept AI answer confirms the card with the AI's four answers, under the frozen rules")
        ok(after["human_reason"].startswith(store.ACCEPT_MARK) and cm["ai_reasoning"] in after["human_reason"]
           and "(weakest path)" in after["human_reason"] and f"run {cm['ai_source']['run_id']}" in after["human_reason"],
           "its reason says it was accepted from the AI, names the run, and keeps the AI's reasoning with each path's level")
        cand = {c["asset_id"]: c for c in api.list_candidates()}
        aa = cand[multi]["ai_accepted"]
        ok(aa and aa["run_id"] == cm["ai_source"]["run_id"] and aa["profile_label"] == cm["ai_source"]["profile_label"]
           and aa["model"] == cm["ai_source"]["model"] and aa["accepted_at"] and acc["ai_accepted"] == aa
           and not cand[multi]["can_accept_ai"],
           "the card is recorded as accepted from the AI, with the profile, model and run, and is not offered again")
        ok(refused(api.accept_ai_answer, multi, api.AcceptPayload(ai_model_seen=cm["ai_model"]), code=409),
           "a confirmed card cannot be accepted again")
        fw = next((a for a in offer if cand[a]["asset_type"] == "Firewall"), None)
        if fw is not None:
            api.accept_ai_answer(fw, api.AcceptPayload(ai_model_seen=cand[fw]["ai_model"]))
            cf = cards(db)[fw]
            ok(cf["criterion_decoy_exists"] == "no" and cf["passes_plausibility"] == 0 and cf["is_candidate"] == 0
               and cf["human_reason"].startswith(store.ACCEPT_MARK),
               "an AI No is accepted as an exclusion, with the AI's reasoning as the reason")
        hand = next(a for a in offer if a not in (multi, fw) and cand[a]["n_paths"] > 1)
        conn = store.connect(db)
        conn.execute("UPDATE candidate_locations SET ai_reasoning = '' WHERE asset_id = ?", (hand,))
        conn.commit()
        conn.close()
        ok(not next(c for c in api.list_candidates() if c["asset_id"] == hand)["can_accept_ai"]
           and refused(api.accept_ai_answer, hand, api.AcceptPayload(ai_model_seen=cand[hand]["ai_model"]), code=409),
           "a card that needs a reason is not accepted when the AI gave no reasoning to keep")
        try:
            api.confirm_candidate(multi, api.ConfirmPayload(
                **{k: cm[f"ai_suggested_{k}"] for k in KEYS}, reason=after["human_reason"], ai_model_seen=cm["ai_model"]))
            ok(False, "Confirm refuses a reason that is the AI's")
        except HTTPException as e:
            ok(e.status_code == 422 and "write your own reason" in e.detail and cards(db)[multi]["human_reason"]
               == after["human_reason"], "Confirm refuses a reason that is the AI's, so the two cannot be mixed up")
        # The Dashboard: a run says which decoy locations were accepted from the AI.
        prid = api.optimize(api.OptimizePayload(method="proposed_greedy", budget=13))["run_id"]
        pr = api.get_run(prid)
        ok(pr["shortlist"]["accepted_from_ai"] == [cm["name"]] and pr["shortlist"]["size"] >= 1
           and [p["name"] for p in pr["placements"] if p["accepted_from_ai"]] == [cm["name"]],
           "a Dashboard run names the decoy locations accepted from the AI, on the shortlist and among those placed")
        # review.csv: a plant's export marks the card; the testbed's columns are unchanged.
        review_io.DB = db
        out_csv = TMP / "review.csv"
        review_io.export(out_csv, False, plant=True)
        import csv as _csv
        rows = {r["asset_name"]: r for r in _csv.DictReader(open(out_csv, newline="", encoding="utf-8"))}
        ok(rows[cm["name"]]["accepted_from_ai"] == "yes" and rows[cm["name"]]["accepted_at"] == aa["accepted_at"]
           and rows[cm["name"]]["human_reason"].startswith(store.ACCEPT_MARK)
           and all(r["accepted_from_ai"] == "" for n, r in rows.items()
                   if n not in (cm["name"], cand[fw]["name"] if fw else None)),
           "review.csv marks each card accepted from the AI, and no other")
        ok("accepted_from_ai" not in review_io.FIELDS, "the demo plant's review.csv keeps its columns (frozen record)")
        acc_db = build_plant(ACCEPT)
        review_io.DB = acc_db
        review_io.restore(out_csv)
        conn = store.connect(acc_db)
        rest = store.acceptances(conn)
        rid_of = {r[0]: r[1] for r in conn.execute("SELECT asset_id, name FROM assets")}
        conn.close()
        ok({rid_of[a] for a in rest} == {n for n, r in rows.items() if r["accepted_from_ai"] == "yes"}
           and all(x["run_id"] == aa["run_id"] for a, x in rest.items() if rid_of[a] == cm["name"]),
           "restoring review.csv keeps the mark and the run")
        bad = TMP / "review-bad.csv"
        lines_ = open(out_csv, newline="", encoding="utf-8").read().splitlines()
        hdr = lines_[0].split(",")
        tampered = []
        for r in _csv.DictReader(open(out_csv, newline="", encoding="utf-8")):
            if r["asset_name"] != cm["name"] and r["human_confirmed"] == "1" and not r["accepted_from_ai"]:
                r["accepted_from_ai"] = "yes"
            tampered.append(r)
        with open(bad, "w", newline="", encoding="utf-8") as f:
            w = _csv.DictWriter(f, fieldnames=hdr)
            w.writeheader()
            w.writerows(tampered)
        build_plant(ACCEPT)
        try:
            review_io.restore(bad)
            ok(False, "restore refuses a card marked accepted whose answers or reason are not the AI's")
        except SystemExit as e:
            ok("not the AI's" in str(e), "restore refuses a card marked accepted whose answers or reason are not the AI's")
        review_io.DB = review_io.ROOT / "data" / "deception_placement.db"
        # The run's export names the card accepted from it; a rebuild keeps the mark.
        ex_line = [json.loads(x) for x in Path(api.ai_export_run(aa["run_id"])["file"]).read_text(
            encoding="utf-8").splitlines()[1:]]
        ok(any(x["asset_name"] == cm["name"] and x["accepted_from_ai_at"] == aa["accepted_at"] for x in ex_line)
           and all(x["accepted_from_ai_at"] is None for x in ex_line if x["asset_name"] not in (cm["name"], cand[fw]["name"] if fw else "")),
           "the run's export names the card accepted from it")
        out = wf.build_folder(PLANTS_DIR / DUMMY, overwrite=True)
        cand = {c["asset_id"]: c for c in api.list_candidates()}
        ok(out["report"]["ai_history_carried"]["accepted_from_ai"] == (2 if fw else 1)
           and cand[multi]["ai_accepted"] and cand[multi]["ai_accepted"]["run_id"] == aa["run_id"],
           "a rebuild keeps the mark on an unchanged card")
        own = api.confirm_candidate(multi, api.ConfirmPayload(
            **{k: cm[f"ai_suggested_{k}"] for k in KEYS}, reason="T9 and T22 Mostly Yes: checked myself",
            ai_model_seen=cm["ai_model"]))
        cand = {c["asset_id"]: c for c in api.list_candidates()}
        ok(own["human_reason"] == "T9 and T22 Mostly Yes: checked myself" and cand[multi]["ai_accepted"] is None
           and cand[multi]["human_confirmed"],
           "confirming with your own reason makes the card yours: it is no longer marked accepted from the AI")

        # ---- 11. a real plant: the warning, and the on-premises switch
        build_plant(REAL)
        api.set_database(api.DatabasePayload(plant=REAL))
        try:
            api.ai_start_run(api.AiRunPayload())
            ok(False, "a cloud profile on a real plant needs the warning ticked")
        except HTTPException as e:
            ok(e.status_code == 409 and isinstance(e.detail, dict) and e.detail["code"] == "cloud_warning"
               and e.detail["host"] == "127.0.0.1" and e.detail["sends"],
               "a cloud profile on a real plant needs the warning ticked, which says what is sent and where")
        rid9 = api.ai_start_run(api.AiRunPayload(accept_cloud_warning=True))["run_id"]
        runner.wait(PLANTS_DIR / REAL / "plant.db")
        ok(api.ai_get_run(rid9)["cloud_warning_accepted"] == 1 and api.ai_get_run(rid9)["status"] == "done",
           "with the tick it runs, and the run records that the warning was accepted")
        os.environ["IDECOP_AI_ONPREM_ONLY"] = "1"
        ok(refused(api.ai_start_run, api.AiRunPayload(accept_cloud_warning=True), code=409)
           and refused(api.ai_test_profile, "standin-cloud", code=409),
           "IDECOP_AI_ONPREM_ONLY refuses every profile that is not on-premises")
        local = {**good, "id": "standin-local", "label": "Stand-in (this computer)"}
        api.ai_add_profile(api.AiProfilePayload(profile=local))
        control(key=None)   # the local stand-in needs no key; Make active tests it first
        api.ai_activate_profile("standin-local")
        rid10 = api.ai_start_run(api.AiRunPayload())["run_id"]
        runner.wait(PLANTS_DIR / REAL / "plant.db")
        ok(api.ai_get_run(rid10)["status"] == "done" and api.ai_get_run(rid10)["on_premises"] == 1,
           "an on-premises profile still runs under the switch, with no warning")
        del os.environ["IDECOP_AI_ONPREM_ONLY"]

        # ---- 12. the testbed refuses, and keeps its answers
        api.set_database(api.DatabasePayload(plant=None))
        ok(refused(api.ai_start_run, api.AiRunPayload(), code=409), "Generate is refused on the demo plant (testbed)")
        ok(api.ai_list_runs() == {"runs": [], "running": None} and not api.ai_status()["allowed"],
           "the demo plant shows no runs and says why Generate is off")
        conn = sqlite3.connect(TESTBED_DB)
        ok(not store.has_tables(conn), "the testbed's database never gets the history tables")
        conn.close()
        ok(all(c["ai_source"] is None for c in api.list_candidates()),
           "the testbed's cards keep their imported suggestions, with no profile source")
        ok(not any(c["can_accept_ai"] or c["ai_accepted"] for c in api.list_candidates())
           and refused(api.accept_ai_answer, 1, api.AcceptPayload(ai_model_seen="x"), code=409),
           "Accept AI answer is refused on the demo plant (testbed), whose review is answered card by card")

        # ---- 13. editing and deleting profiles
        api.ai_edit_profile("standin-local", api.AiProfilePayload(profile={**local, "id": "standin-local-2"}))
        ok(api.ai_list_profiles()["active"] == "standin-local-2", "renaming the active profile keeps it active")
        api.ai_delete_profile("standin-local-2")
        ok(api.ai_list_profiles()["active"] is None, "deleting the active profile leaves none active")
        api.set_database(api.DatabasePayload(plant=REAL))
        ok(api.ai_get_run(rid10)["profile_label"] == "Stand-in (this computer)",
           "a deleted profile's runs keep their own copy of it")
        saved = api.ai_save_key(api.AiKeyPayload(name="ANOTHER_KEY", value="v-123456789"))
        ok(saved == {"saved": "ANOTHER_KEY", "file": str(TMP / "secrets.env"), "environment_wins": False},
           "the key box writes to the secrets file and returns no key")

        # ---- 15. the review's findings (docs/04-ai-suggestions-review.md), each fixed
        review_checks(base)

        # ---- 14. nothing frozen or committed changed
        api.set_database(api.DatabasePayload(plant=None))
        ok(hashlib.sha256(TESTBED_DB.read_bytes()).hexdigest() == testbed_before, "the testbed's database is byte for byte unchanged")
        ok(frozen_hashes() == frozen_before, "every file in Phase D's manifest still matches")
        r = subprocess.run([sys.executable, str(ROOT / "scripts" / "tuning_freeze.py"), "check"], capture_output=True,
                           text=True, cwd=ROOT)
        ok(r.returncode == 0, "both freeze checks pass")
        ig = subprocess.run(["git", "-C", str(ROOT), "check-ignore", "-q", "data/ai/profiles.json"])
        ig2 = subprocess.run(["git", "-C", str(ROOT), "check-ignore", "-q", "data/ai/profiles.example.json"])
        ig3 = subprocess.run(["git", "-C", str(ROOT), "check-ignore", "-q", "data/plants/example-90001/ai-runs/run-1.jsonl"])
        ok(ig.returncode == 0 and ig2.returncode == 1 and ig3.returncode == 0,
           "git ignores the live profile list and run exports (even an example plant's), and keeps the example list")
    finally:
        api.DB_PATH = before_db
        srv.shutdown()
        for name in (DUMMY, REAL, REVIEW, ACCEPT):
            shutil.rmtree(PLANTS_DIR / name, ignore_errors=True)
        shutil.rmtree(TMP, ignore_errors=True)
    print(f"\nALL {len(passed)} AI SUGGESTION CHECKS PASSED")


if __name__ == "__main__":
    main()
