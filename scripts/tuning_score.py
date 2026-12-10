"""Laptop scoring of the tuning study's cards with Ollama (plan §7; D51 item 7; 03-tuning-study.md §5).

    python scripts/tuning_score.py check                         # is Ollama ready? scores nothing
    python scripts/tuning_score.py run PACKETS OUT               # score, resumably
    python scripts/tuning_score.py run PACKETS OUT --dry-run     # check the packets; no Ollama
    python scripts/tuning_score.py run PACKETS OUT --max-minutes 9   # stop cleanly before 9 minutes (B2b)

PACKETS is a folder of packets from scripts/tuning_packets.py (for LT,
data/tuning/trial/packets); OUT is where the answers go (for LT,
data/tuning/trial/laptop). Settings: IDECOP_OLLAMA_URL (default
http://127.0.0.1:11434), as for the explanations (docs/04-setup-guide.md §7).

What it does, per network, in network order:
- checks each card's context against its context_sha256, so an answer is never
  tied to facts other than the ones in the packet;
- asks the declared model (qwen3:4b-q4_K_M, thinking off, temperature 0, seed 0)
  with the project's own prompt (src/plausibility/prompt.py), one card at a time;
- an answer that cannot be parsed is retried once with the reason, then marked
  failed and left for validation: never filled in by guesswork (plan §7);
- writes OUT/<k>.csv (prompt.py's columns plus timings) and OUT/<k>.raw.jsonl
  (the raw answers) as soon as the network is done, so a stopped run resumes at
  the next network. A network already written is skipped if its packet hash
  matches, and refused if it does not.
With --max-minutes (the 10-minute rule, D51 by addition; B2b), it does not start
a network unless the network's cards, at the slowest per-card time seen so far
(at first 40 s), fit before the limit; it then stops with exit code 3, and the
same command resumes. A single network of 17 cards at LT's 25.9 s per card takes
about 7.3 minutes.
At the end it writes OUT/run.json (model, Ollama details, options, commit, the
packets' hashes), OUT/summary.json and OUT/SHA256SUMS. It prints progress only,
never an answer.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.plausibility import prompt as pp  # noqa: E402

MODEL = "qwen3:4b-q4_K_M"     # plan §2 (j), §7; plan.json candidates.laptop_model
THINK = False
# Temperature 0 and a fixed seed, as the explanations use (D43). num_predict 900 is the
# scoring notebook's MAX_NEW_TOKENS; num_ctx 8192 holds the prompt (about 2,500 tokens
# at most on the trial packets) and the answer.
OPTIONS = {"temperature": 0, "seed": 0, "num_ctx": 8192, "num_predict": 900}
FIELDS = ["network"] + pp.CSV_FIELDS + ["seconds", "eval_count", "prompt_eval_count", "done_reason"]


def now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def sha256_file(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def git_commit() -> str:
    try:
        return subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, check=True,
                              capture_output=True, text=True).stdout.strip()
    except Exception:
        return "unknown"


def load_packets(folder: Path) -> list[tuple[Path, dict]]:
    out = []
    for p in sorted(folder.glob("*.json"), key=lambda q: int(q.stem)):
        pk = json.loads(p.read_text(encoding="utf-8"))
        if pk.get("system_prompt_sha256") != hashlib.sha256(pp.SYSTEM_PROMPT.encode("utf-8")).hexdigest():
            raise SystemExit(f"REFUSED: {p.name} was exported with another system prompt than this checkout's.")
        for c in pk["cards"]:
            if pp.context_hash(c["context"]) != c["context_sha256"]:
                raise SystemExit(f"REFUSED: {p.name}, {c['name']}: the context does not match its context_sha256.")
        out.append((p, pk))
    if not out:
        raise SystemExit(f"REFUSED: no packets in {folder}")
    return out


def ollama_generate(url: str, timeout: float):
    """generate(messages) for prompt.run, with each call's timing kept in .calls."""
    from src.explain.ollama import _request

    def generate(messages):
        t0 = time.perf_counter()
        reply = _request(url, "/api/chat", {"model": MODEL, "stream": False, "think": THINK,
                                            "options": dict(OPTIONS), "keep_alive": "30m",
                                            "messages": messages}, timeout)
        generate.calls.append({"seconds": round(time.perf_counter() - t0, 3),
                               "eval_count": reply.get("eval_count"),
                               "prompt_eval_count": reply.get("prompt_eval_count"),
                               "done_reason": reply.get("done_reason")})
        msg = reply.get("message") or {}
        return msg.get("content") or ""
    generate.calls = []
    return generate


FIRST_CARD_ESTIMATE = 40.0   # seconds per card before any card is timed (LT: 25.9 s mean)


def score_packets(packets, out: Path, generate, model_tag: str, commit: str, log=print,
                  max_seconds: float | None = None, clock=time.monotonic) -> dict:
    """Score every network not yet written. `generate` is prompt.run's callable;
    if it has a .calls list, each call's timing is recorded. With max_seconds,
    a network is started only if its cards fit before the limit at the slowest
    per-card time seen so far; otherwise it stops (stopped_at_limit)."""
    out.mkdir(parents=True, exist_ok=True)
    done, scored = [], []
    t0, per_card = clock(), FIRST_CARD_ESTIMATE
    for path, pk in packets:
        k = pk["network"]
        csv_path, raw_path = out / f"{k}.csv", out / f"{k}.raw.jsonl"
        psha = sha256_file(path)
        if csv_path.exists() and raw_path.exists():
            head = json.loads(raw_path.read_text(encoding="utf-8").splitlines()[0])
            if head.get("packet_sha256") != psha:
                raise SystemExit(f"REFUSED: {csv_path.name} was scored from another packet than {path.name}.")
            done.append(k)
            continue
        if max_seconds is not None and (clock() - t0) + pk["n_cards"] * per_card > max_seconds:
            remaining = [p["network"] for _, p in packets if p["network"] not in done and p["network"] not in scored]
            log(f"stopping before network {k}: the time limit would be passed; run the same command again")
            return {"skipped_already_scored": done, "scored_now": scored, "stopped_at_limit": True,
                    "remaining": remaining}
        log(f"network {k}: {pk['n_cards']} cards")
        rows, raws = [], []
        generated_at = now()
        for card in pk["cards"]:
            calls_before = len(getattr(generate, "calls", []))
            tc = clock()
            r, raw = pp.run([card["context"]], generate, model_tag, commit, generated_at, log=log)
            took = clock() - tc
            per_card = took if per_card == FIRST_CARD_ESTIMATE else max(per_card, took)
            calls = getattr(generate, "calls", [])[calls_before:]
            row = {"network": k, **r[0],
                   "seconds": round(sum(c["seconds"] for c in calls), 3) if calls else "",
                   "eval_count": sum(c["eval_count"] or 0 for c in calls) if calls else "",
                   "prompt_eval_count": sum(c["prompt_eval_count"] or 0 for c in calls) if calls else "",
                   "done_reason": "/".join(str(c["done_reason"]) for c in calls) if calls else ""}
            rows.append(row)
            raws.append({**raw[0], "network": k, "calls": calls})
        tmp_csv, tmp_raw = csv_path.with_suffix(".csv.partial"), raw_path.with_suffix(".jsonl.partial")
        with open(tmp_csv, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=FIELDS, lineterminator="\n")
            w.writeheader()
            w.writerows(rows)
        with open(tmp_raw, "w", encoding="utf-8", newline="\n") as f:
            f.write(json.dumps({"network": k, "packet": path.name, "packet_sha256": psha, "model": model_tag,
                                "options": OPTIONS, "think": THINK, "commit": commit,
                                "generated_at": generated_at}) + "\n")
            for r in raws:
                f.write(json.dumps(r, ensure_ascii=False) + "\n")
        os.replace(tmp_raw, raw_path)   # raw first: a csv without its raw file is never left behind
        os.replace(tmp_csv, csv_path)
        scored.append(k)
    return {"skipped_already_scored": done, "scored_now": scored, "stopped_at_limit": False}


def summarise(packets, out: Path) -> dict:
    nets, total, failed, seconds = [], 0, 0, 0.0
    for path, pk in packets:
        k = pk["network"]
        rows = list(csv.DictReader(open(out / f"{k}.csv", encoding="utf-8")))
        f_ = sum(1 for r in rows if r["parse_status"] != "ok")
        s_ = sum(float(r["seconds"]) for r in rows if r["seconds"])
        nets.append({"network": k, "cards": len(rows), "failed": f_, "seconds": round(s_, 1)})
        total, failed, seconds = total + len(rows), failed + f_, seconds + s_
    files = sorted(p.name for p in out.iterdir() if p.suffix in (".csv", ".jsonl") and not p.name.endswith(".partial"))
    (out / "SHA256SUMS").write_text("".join(f"{sha256_file(out / n)}  {n}\n" for n in files),
                                    encoding="utf-8", newline="\n")
    return {"networks": nets, "cards": total, "failed": failed, "seconds": round(seconds, 1)}


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("check")
    r = sub.add_parser("run")
    r.add_argument("packets", type=Path)
    r.add_argument("out", type=Path)
    r.add_argument("--dry-run", action="store_true", help="check the packets only; no Ollama")
    r.add_argument("--max-minutes", type=float, help="stop cleanly before this many minutes; resume by re-running")
    args = ap.parse_args()
    url = os.environ.get("IDECOP_OLLAMA_URL", "http://127.0.0.1:11434").rstrip("/")
    timeout = float(os.environ.get("IDECOP_EXPLAIN_TIMEOUT", "300"))

    if args.cmd == "check":
        from src.explain.ollama import OllamaError, preflight
        try:
            res = preflight(url=url, model=MODEL, timeout=timeout)
        except OllamaError as e:
            raise SystemExit(f"NOT READY: {e}")
        print(json.dumps(res["found"], indent=1))
        if res["problems"]:
            raise SystemExit("NOT READY: " + " ".join(res["problems"]))
        print("READY")
        return

    packets = load_packets(args.packets)
    cards = sum(pk["n_cards"] for _, pk in packets)
    if args.dry_run:
        longest = max(len(pp.SYSTEM_PROMPT) + len(pp.user_prompt(c["context"])) for _, pk in packets for c in pk["cards"])
        print(f"{len(packets)} packets, {cards} cards; every context matches its hash; "
              f"longest prompt {longest} characters. Nothing scored.")
        return

    from src.explain.ollama import OllamaError, preflight
    try:
        pre = preflight(url=url, model=MODEL, timeout=timeout)
    except OllamaError as e:
        raise SystemExit(f"NOT READY: {e}")
    if pre["problems"]:
        raise SystemExit("NOT READY: " + " ".join(pre["problems"]))
    commit = git_commit()
    started = now()
    gen = ollama_generate(url, timeout)
    res = score_packets(packets, args.out, gen, MODEL, commit,
                        max_seconds=args.max_minutes * 60 if args.max_minutes else None)
    run_path = args.out / "run.json"
    if res["stopped_at_limit"]:
        runs = json.loads(run_path.read_text(encoding="utf-8")) if run_path.exists() else {"sessions": []}
        runs["sessions"].append({"started": started, "finished": now(), "commit": commit, "model": MODEL,
                                 "options": OPTIONS, "think": THINK, "ollama": pre["found"], **res})
        run_path.write_text(json.dumps(runs, indent=1) + "\n", encoding="utf-8", newline="\n")
        print(f"Stopped at the time limit: {len(res['scored_now'])} networks scored now, "
              f"{len(res['remaining'])} left. Run the same command again to continue.")
        sys.exit(3)
    summary = summarise(packets, args.out)
    runs = json.loads(run_path.read_text(encoding="utf-8")) if run_path.exists() else {"sessions": []}
    runs["sessions"].append({"started": started, "finished": now(), "commit": commit, "model": MODEL,
                             "options": OPTIONS, "think": THINK, "ollama": pre["found"],
                             "system_prompt_sha256": hashlib.sha256(pp.SYSTEM_PROMPT.encode("utf-8")).hexdigest(),
                             "packets": {p.name: sha256_file(p) for p, _ in packets}, **res})
    run_path.write_text(json.dumps(runs, indent=1) + "\n", encoding="utf-8", newline="\n")
    (args.out / "summary.json").write_text(json.dumps(summary, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(f"Done: {summary['cards']} cards, {summary['failed']} failed after one retry, "
          f"{summary['seconds']} s of model time. Answers in {args.out}.")


if __name__ == "__main__":
    main()
