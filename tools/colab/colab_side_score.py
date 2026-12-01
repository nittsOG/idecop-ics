"""Side check, outside the tuning study: score the study's 80 packets a second time on a free
Colab GPU, with the frozen scorer unchanged, and keep the answers in Google Drive.

The study's answers stay the laptop's (D51, plan §2 (j) and §7). This run only measures whether a
second machine with the same model, digest, Ollama version, options and packets gives the same
answers. Nothing here is study input unless the user decides so, and the decision is recorded.

Run inside a Colab notebook (GPU runtime), in the kernel, so that Drive can be mounted:
    import urllib.request as u; exec(u.urlopen(URL_OF_THIS_FILE_AT_A_COMMIT).read())
It is resumable: answers already in Drive are copied back first, and the frozen scorer skips
networks already written (it refuses any written from another packet).
"""
import json
import os
import shutil
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

REPO = "https://github.com/nittsOG/idecop-ics.git"
COMMIT = "745c5ee665356881e08e8d5e40cce02f0b0a3594"   # L's commit (review/laptop/run.json); the scorer, prompt and packets are identical through beff095
OLLAMA_VERSION = "0.40.19"                             # the laptop's Ollama for L (run.json)
MODEL = "qwen3:4b-q4_K_M"
DIGEST = "2bfd38a7daaf4b1037efe517ccb73d1a3bbd4822cf89f1a82be1569050a114e0"   # the laptop's (run.json)
USE_DRIVE = globals().get("USE_DRIVE", True)   # the notebook may set USE_DRIVE = False: no Drive; one zip is downloaded at the end
DRIVE_OUT = Path("/content/drive/MyDrive/idecop-colab/colab") if USE_DRIVE else Path("/content/colab-keep")
LOCAL_OUT = Path("/content/colab-out")
CLONE = Path("/content/idecop-ics")
CHUNK_MINUTES = 15   # the scorer's own --max-minutes; a 15-card network fits at its first 40 s/card guess
URL = "http://127.0.0.1:11434"


def say(msg):
    line = time.strftime("%H:%M:%S UTC ", time.gmtime()) + msg
    print(line, flush=True)
    with open(DRIVE_OUT / "colab.log", "a", encoding="utf-8") as f:
        f.write(line + "\n")


def status(state, **kw):
    done = len(list(DRIVE_OUT.glob("*.raw.jsonl")))
    (DRIVE_OUT / "status.json").write_text(json.dumps(
        {"state": state, "networks_done": done, "of": 80,
         "updated": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), **kw}, indent=1) + "\n")


def sh(cmd, **kw):
    r = subprocess.run(cmd, shell=True, capture_output=True, text=True, **kw)
    if r.returncode != 0:
        tail = (r.stderr or r.stdout or "").strip().splitlines()[-3:]
        raise RuntimeError(f"command failed ({r.returncode}): {cmd[:80]} | " + " | ".join(tail))
    return r.stdout.strip()


def get(path):
    with urllib.request.urlopen(URL + path, timeout=30) as r:
        return json.loads(r.read())


def stop(reason):
    say("STOPPED: " + reason)
    status("stopped", reason=reason)
    print("\n" + "=" * 70 + "\nSTOPPED: " + reason + "\n" + "=" * 70, flush=True)
    raise SystemExit(reason)


def sync(src, dst):
    dst.mkdir(parents=True, exist_ok=True)
    for p in src.iterdir():
        if p.is_file() and not p.name.endswith(".partial") and p.name not in ("colab.log", "status.json"):
            q = dst / p.name
            if not q.exists() or q.read_bytes() != p.read_bytes():
                shutil.copyfile(p, q)


def plain_stop(msg):
    print("\n" + "=" * 70 + "\nNOT STARTED: " + msg + "\n" + "=" * 70, flush=True)
    raise SystemExit(msg)


# 1. Drive
if USE_DRIVE and not Path("/content/drive/MyDrive").exists():
    from google.colab import drive
    try:
        drive.mount("/content/drive")
    except Exception as e:
        plain_stop(f"Google Drive did not connect ({type(e).__name__}: {e}). Press play again. In the Google "
                   "window, pick the SAME account that is shown at the top right of Colab, and if it lists "
                   "permissions with tick boxes, tick them all (Select all) before Continue.")
if USE_DRIVE and not Path("/content/drive/MyDrive").exists():
    plain_stop("Google Drive is not mounted at /content/drive/MyDrive. Press play again and allow Drive access.")
DRIVE_OUT.mkdir(parents=True, exist_ok=True)
say("start")
status("setting up")

def _run():
    # 2. GPU
    try:
        gpu = sh("nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv,noheader")
    except Exception:
        stop("Colab gave this notebook no GPU. Runtime > Change runtime type > T4 GPU > Save, then press play "
             "again. If Colab says it cannot connect to a GPU, the free GPUs are used up for now; try later.")
    say("GPU " + gpu)

    # 3. Ollama, the laptop's version
    if shutil.which("ollama") is None or OLLAMA_VERSION not in sh("ollama --version 2>&1 || true"):
        sh("apt-get -qq update && apt-get -qq install -y zstd pciutils lshw > /dev/null")
        sh(f"curl -fsSL https://ollama.com/install.sh | OLLAMA_VERSION={OLLAMA_VERSION} sh > /content/ollama-install.log 2>&1")
    try:
        get("/api/version")
    except Exception:
        subprocess.Popen(["ollama", "serve"], stdout=open("/content/ollama-serve.log", "a"), stderr=subprocess.STDOUT)
        for _ in range(60):
            try:
                get("/api/version")
                break
            except Exception:
                time.sleep(1)
    version = get("/api/version").get("version")
    if version != OLLAMA_VERSION:
        stop(f"Ollama is {version}, not the laptop's {OLLAMA_VERSION}")
    say("Ollama " + version)

    # 4. The model, by the laptop's digest
    sh(f"ollama pull {MODEL} > /content/ollama-pull.log 2>&1")
    digest = next((m.get("digest") for m in get("/api/tags").get("models", []) if MODEL in (m.get("name"), m.get("model"))), None)
    if digest != DIGEST:
        stop(f"{MODEL} has digest {digest}, not the laptop's {DIGEST}; nothing scored")
    say("model digest matches the laptop's: " + digest[:12])

    # 5. The frozen code, at L's commit
    if not (CLONE / ".git").exists():
        sh(f"git clone -q {REPO} {CLONE}")
    sh(f"git -C {CLONE} checkout -q {COMMIT}")
    head = sh(f"git -C {CLONE} rev-parse HEAD")
    if head != COMMIT or sh(f"git -C {CLONE} status --porcelain"):
        stop(f"the clone is not clean at {COMMIT}")
    say("code at " + head[:12])
    (DRIVE_OUT / "colab_env.json").write_text(json.dumps(
        {"gpu": gpu, "ollama_version": version, "model": MODEL, "digest": digest, "commit": head,
         "python": sys.version.split()[0], "chunk_minutes": CHUNK_MINUTES}, indent=1) + "\n")

    # 6. Resume from Drive, then score in chunks with the frozen scorer, copying to Drive after each
    LOCAL_OUT.mkdir(parents=True, exist_ok=True)
    sync(DRIVE_OUT, LOCAL_OUT)
    packets = CLONE / "data/tuning/review/packets"
    env = dict(os.environ, IDECOP_OLLAMA_URL=URL)
    while True:
        before = len(list(LOCAL_OUT.glob("*.raw.jsonl")))
        status("scoring", gpu=gpu)
        t0 = time.time()
        with open(DRIVE_OUT / "colab.log", "a", encoding="utf-8") as log:
            rc = subprocess.run([sys.executable, "scripts/tuning_score.py", "run", str(packets), str(LOCAL_OUT),
                                 "--max-minutes", str(CHUNK_MINUTES)], cwd=CLONE, env=env,
                                stdout=log, stderr=subprocess.STDOUT).returncode
        sync(LOCAL_OUT, DRIVE_OUT)
        after = len(list(LOCAL_OUT.glob("*.raw.jsonl")))
        try:   # is the model on the GPU? (recorded, not a condition)
            ps = [{k: m.get(k) for k in ("name", "size", "size_vram")} for m in get("/api/ps").get("models", [])]
            say("loaded: " + json.dumps(ps))
        except Exception:
            pass
        say(f"chunk: {after - before} networks in {round((time.time() - t0) / 60, 1)} min; {after} of 80 done; exit {rc}")
        if rc == 0:
            break
        if rc != 3 or after == before:
            stop(f"the scorer exited {rc} after {after} networks; see colab.log")
    status("done", gpu=gpu)
    say("done: answers, run.json, summary.json and SHA256SUMS are in " + str(DRIVE_OUT))
    if not USE_DRIVE:
        z = shutil.make_archive("/content/idecop-colab-results", "zip", DRIVE_OUT)
        from google.colab import files
        files.download(z)
        print("Downloaded idecop-colab-results.zip to your Downloads folder.", flush=True)


try:
    _run()
except RuntimeError as e:
    stop(str(e))
