"""Challenge thread X: reproduce EVERY saved per-network result with the frozen code,
in a scratch folder (a determinism check, not a re-run: nothing is written into
data/tuning/runs/, nothing is chosen or replaced, and the saved files stay the record).
Also regenerates all 80 networks and all 40 Stage 2 path sets with the frozen code.
Run from the repository root:  python reproduce_all_x.py OUT.json"""
import importlib.util, json, sys, tempfile, time
from pathlib import Path
ROOT = Path.cwd(); sys.path.insert(0, str(ROOT))
spec = importlib.util.spec_from_file_location("tuning_run_frozen", ROOT / "scripts/tuning_run.py")
TR = importlib.util.module_from_spec(spec); spec.loader.exec_module(TR)
from src.tuning import measures as M, runio as io
from src.tuning.export import sha256_file, canonical, record as net_record
from src.tuning.generator import generate
from src.tuning.stage2 import stage2_paths
R = ROOT / "data/tuning/runs"
frozen = io.frozen_records(); s2 = io.frozen_stage2(); cands = io.read_candidates()
choice = json.loads((R / "tune-L/choice.json").read_text(encoding="utf-8"))
ch = sha256_file(R / "tune-L/choice.json")
work = Path(tempfile.mkdtemp(prefix="x-repro-"))
norm = lambda o: json.loads(json.dumps(o))
strip = lambda d: {k: v for k, v in d.items() if k != "seconds"}
rep = {"networks_regenerate": [], "stage2_paths_regenerate": [], "tune": [], "test": [], "stage2": []}
t0 = time.time()
for k in range(1, 81):
    fresh = canonical(net_record(generate(k))).decode("utf-8")
    if fresh != frozen[k]:
        rep["networks_regenerate"].append(k)
for k in range(41, 81):
    if norm(stage2_paths(json.loads(frozen[k]))) != norm(s2[k]):
        rep["stage2_paths_regenerate"].append(k)
for k in range(1, 41):
    line = frozen[k]; c = cands[k]["L"]
    rec, db = io.build_network(k, work, line)
    ctx = M.network_context(db, c)
    got = norm(TR.tune_job(ctx, rec, {"network_line_sha256": io.line_hash(line), "candidates": c}))
    if got != strip(json.loads((R / f"tune-L/networks/{k}.json").read_text(encoding="utf-8"))):
        rep["tune"].append(k)
for k in range(41, 81):
    line = frozen[k]; c = cands[k]["L"]
    rec, db = io.build_network(k, work, line)
    ctx = M.network_context(db, c)
    got = norm(TR.test_job(ctx, rec, {"network_line_sha256": io.line_hash(line), "candidates": c, "choice_sha256": ch}, choice))
    if got != strip(json.loads((R / f"test-L/networks/{k}.json").read_text(encoding="utf-8"))):
        rep["test"].append(k)
    sc = sorted({a for p in s2[k]["paths"] for a in p["asset_sequence"]})
    rec2, db2 = io.build_network(k, work, line)
    ctx2 = M.network_context(db2, sc, paths=s2[k]["paths"])
    got2 = norm(TR.stage2_job(ctx2, rec2, {"network_line_sha256": io.line_hash(line), "candidates": sc, "choice_sha256": ch}, choice))
    if got2 != strip(json.loads((R / f"stage2/networks/{k}.json").read_text(encoding="utf-8"))):
        rep["stage2"].append(k)
rep["mismatches_total"] = sum(len(v) for v in rep.values() if isinstance(v, list))
rep["checked"] = {"networks": 80, "stage2_paths": 40, "tune": 40, "test": 40, "stage2": 40}
rep["seconds"] = round(time.time() - t0, 1)
rep["scratch"] = str(work)
json.dump(rep, open(sys.argv[1], "w"), indent=1)
print(json.dumps(rep, indent=1))
