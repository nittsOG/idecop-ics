"""Reproduce two tuning and two test networks, and the testbed check, with the frozen code,
in a scratch folder. Writes nothing into data/tuning/runs/ and commits nothing."""
import importlib.util, json, sys, tempfile, hashlib
from pathlib import Path
ROOT = Path.cwd(); sys.path.insert(0, str(ROOT))
spec = importlib.util.spec_from_file_location("tuning_run_frozen", ROOT / "scripts/tuning_run.py")
TR = importlib.util.module_from_spec(spec); spec.loader.exec_module(TR)
from src.tuning import measures as M, runio as io
from src.tuning.export import sha256_file
from src.graph_model import DB_PATH, candidates_or_exit
R = ROOT / "data/tuning/runs"
frozen = io.frozen_records(); cands = io.read_candidates()
choice = json.loads((R / "tune-L/choice.json").read_text(encoding="utf-8"))
ch = sha256_file(R / "tune-L/choice.json")
work = Path(tempfile.mkdtemp(prefix="b3-indep-"))
def strip(d): return {k: v for k, v in d.items() if k != "seconds"}
def norm(o): return json.loads(json.dumps(o))   # tuples -> lists, as saved
report = {}
TUNE, TEST = [int(x) for x in sys.argv[1].split(",")], [int(x) for x in sys.argv[2].split(",")]
for k in TUNE:
    line = frozen[k]; c = cands[k]["L"]
    inputs = {"network_line_sha256": io.line_hash(line), "candidates": c}
    rec, db = io.build_network(k, work, line)
    ctx = M.network_context(db, c)
    got = norm(TR.tune_job(ctx, rec, inputs))
    saved = strip(json.loads((R / f"tune-L/networks/{k}.json").read_text(encoding="utf-8")))
    report[f"tune {k}"] = got == saved
for k in TEST:
    line = frozen[k]; c = cands[k]["L"]
    inputs = {"network_line_sha256": io.line_hash(line), "candidates": c, "choice_sha256": ch}
    rec, db = io.build_network(k, work, line)
    ctx = M.network_context(db, c)
    got = norm(TR.test_job(ctx, rec, inputs, choice))
    saved = strip(json.loads((R / f"test-L/networks/{k}.json").read_text(encoding="utf-8")))
    report[f"test {k}"] = got == saved
    # independent exposure check: greedy cells' exposure = sum of detectability of placed / K
    K = 4.0
    bad = [x["key"] for x in got["cells"] if x["placement"] is not None and abs(sum(ctx["risk"][a] for a in x["placement"]) / K - x["exposure"]) > 1e-12]
    report[f"test {k} exposure=Σrisk/4"] = not bad
    exp_types = sorted({(rec["machines"][[m['id'] for m in rec['machines']].index(a)]["type"] if 'id' in rec['machines'][0] else a, ctx['risk'].get(a)) for a in rec["exposed"]}, key=str)
    report[f"test {k} exposed (type, detectability)"] = exp_types
# testbed
ctx = M.network_context(DB_PATH, candidates_or_exit(DB_PATH))
g = ctx["graph"]
tb = {"k": "testbed", "machines": [{"type": g.nodes[n]["asset_type"]} for n in g], "edges": [list(e) for e in g.edges()], "exposed": []}
got = norm(TR.test_job(ctx, tb, {"choice_sha256": ch, "candidates": ctx["candidates"]}, choice))
got["label"] = "seen data: Phase D's frozen inputs and P1-P5 (03-tuning-study.md §9)"
saved = json.loads((R / "testbed/results.json").read_text(encoding="utf-8"))
report["testbed"] = got == strip(saved)
if not report["testbed"]:
    report["testbed diff keys"] = [k for k in set(got) | set(saved) if got.get(k) != saved.get(k)]
print(json.dumps(report, indent=1))
print("scratch:", work)
