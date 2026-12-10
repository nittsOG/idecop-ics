"""B4 independent check, item 6: reproduce test networks 41 and 80 of Stage 2 with the frozen code in
a scratch folder; regenerate their Stage 2 paths. Writes nothing into data/tuning/runs/.
Run from the repository root: python reproduce.py 41,80"""
import importlib.util, json, sys, tempfile
from pathlib import Path
ROOT = Path.cwd(); sys.path.insert(0, str(ROOT))
spec = importlib.util.spec_from_file_location("tuning_run_frozen", ROOT / "scripts/tuning_run.py")
TR = importlib.util.module_from_spec(spec); spec.loader.exec_module(TR)
from src.tuning import measures as M, runio as io
from src.tuning.export import sha256_file, canonical, record as net_record
from src.tuning.generator import generate
from src.tuning.stage2 import stage2_paths
R = ROOT / "data/tuning/runs"
frozen = io.frozen_records(); s2 = io.frozen_stage2()
choice = json.loads((R / "tune-L/choice.json").read_text(encoding="utf-8"))
ch = sha256_file(R / "tune-L/choice.json")
work = Path(tempfile.mkdtemp(prefix="b4-indep-"))
norm = lambda o: json.loads(json.dumps(o))
report = {}
for k in [int(x) for x in sys.argv[1].split(",")]:
    line = frozen[k]
    rec = json.loads(line)
    fresh = canonical(net_record(generate(k))).decode("utf-8")
    report[f"{k} network regenerates equal to networks.jsonl"] = fresh == line
    report[f"{k} stage2 paths regenerate equal to stage2.jsonl"] = norm(stage2_paths(rec)) == norm(s2[k])
    cands = sorted({a for p in s2[k]["paths"] for a in p["asset_sequence"]})
    inputs = {"network_line_sha256": io.line_hash(line), "candidates": cands, "choice_sha256": ch}
    rec2, db = io.build_network(k, work, line)
    ctx = M.network_context(db, cands, paths=s2[k]["paths"])
    got = norm(TR.stage2_job(ctx, rec2, inputs, choice))
    saved = json.loads((R / f"stage2/networks/{k}.json").read_text(encoding="utf-8"))
    saved.pop("seconds", None)
    report[f"{k} stage2 result identical (all fields but seconds)"] = got == saved
    K = 4.0
    bad = [c["key"] for c in got["cells"] if abs(sum(ctx["risk"][a] for a in c["placement"]) / K - c["exposure"]) > 1e-12]
    report[f"{k} exposure = sum detectability / 4 in every cell"] = not bad
print(json.dumps(report, indent=1)); print("scratch:", work)
