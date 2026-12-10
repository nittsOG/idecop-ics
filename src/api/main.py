"""
FastAPI backend. Screen 3 slice (plausibility review) plus /optimize,
/runs, /runs/{id} — connecting the tested graph_model and optimizer
modules to something callable over HTTP, per the build order in
02-prototype-architecture.md §3.

/runs/{id}/explain is the AI explanation layer (A6; D42), served by
src/explain/ through a local Ollama server. It is not an evaluation input,
and it changes no placement.

/runs/compare serves Screen 2, the sensitivity-sweep comparison (D46). It
only reads stored runs and the frozen methods; it changes no input.

/plants/... and /database serve the Plant input screen (D55;
docs/04-plant-data-input.md §12). The API serves the testbed's database unless
the IDECOP_DB setting names another or POST /database switches to a built
plant's; with neither, it behaves exactly as before.
"""
import importlib.util
import os
import time
from datetime import datetime, timezone
from pathlib import Path
import sqlite3

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from src.graph_model import load_graph, load_candidate_locations, load_attack_paths, load_conduit_sl, CandidateSetError
from src.plausibility import KEYS, check_answers, passes, reason_required, RubricError
from src.plausibility.prompt import asset_context, plant_facts
from src.optimizer.baselines import greedy, random_baseline, centrality_baseline, distorted_greedy
from src.optimizer.milp import solve_milp
from src.explain import PROPOSED_METHODS, counted_run_done, explain_placement, load_context as explain_context
from src.explain import ollama as explain_ollama
from src.plant_input.build import plant_criticality
from src.plant_input import workflow as plant_wf
from src.plant_input.sheets import read_folder, parse_csv, check_text, to_csv, to_json, SHEETS, SheetError

TESTBED_DB = Path(__file__).resolve().parents[2] / "data" / "deception_placement.db"
# The database the API serves (D55, §7 (b)). The self-tests point it at a copy by
# assigning this name; POST /database switches it to a built plant's database.
DB_PATH = Path(os.environ["IDECOP_DB"]).resolve() if os.environ.get("IDECOP_DB") else TESTBED_DB

app = FastAPI(title="iDECOP-ICS API", description="intelligent Deception Planning and Placement Optimization for Industrial Control Systems")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["GET", "POST", "PUT"],
    allow_headers=["*"],
)


def get_db() -> sqlite3.Connection:
    if not DB_PATH.exists():
        raise HTTPException(500, f"Database not found at {DB_PATH} — run data/seed the DB first.")
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    if not conn.execute("SELECT 1 FROM sqlite_master WHERE type = 'table' AND name = 'asset_profiles'").fetchone():
        conn.close()
        # Raised as an HTTPException so the CORS headers are kept and Screen 3 can show the message.
        raise HTTPException(500, "This database was built before D30 and has no operating profile. Stop the "
                                 "backend, delete data/deception_placement.db and run `uv run scripts/setup.py`. "
                                 "Do not export or restore it: D30 restarted the Filter 1 review.")
    return conn


VALID_METHODS = {"random", "centrality", "proposed_greedy", "proposed_distorted_greedy", "proposed_milp"}


class ConfirmPayload(BaseModel):
    """The reviewer's four answers, in criterion order. D26: yes / mostly_yes /
    mostly_no / no. After the first 'no' the remaining answers must be blank
    (sequential rule). There is no fallback to the AI's suggestion: a blank is a
    blank, never 'accept the AI'."""
    decoy_exists: str | None = Field(None, description="Feasibility")
    attacker_reach: str | None = Field(None, description="Interaction")
    useful_signal: str | None = Field(None, description="Intelligence yield")
    reliable_indicator: str | None = Field(None, description="Malice fidelity")
    reason: str | None = Field(None, description="Required on a blind card, with no AI suggestion, after changing an AI answer, or for any Mostly No / No answer")


class OptimizePayload(BaseModel):
    method: str = Field(..., description="random | centrality | proposed_greedy | proposed_distorted_greedy | proposed_milp")
    alpha: float = 1.0
    beta: float = 1.0
    gamma: float = 1.0
    delta: float = 1.0
    epsilon: float = 0.1
    budget: int = Field(..., gt=0)


@app.get("/graph")
def get_graph():
    """Assets AND edges together — what Screen 1's network visualization
    actually needs. GET /assets alone (below) only returns nodes; without
    this, the frontend has no connections to draw, just floating dots."""
    conn = get_db()
    assets = conn.execute("""
        SELECT a.asset_id, a.name, a.asset_type, a.is_physical, z.name AS zone
        FROM assets a JOIN zones z ON z.zone_id = a.zone_id ORDER BY a.asset_id
    """).fetchall()
    edges = conn.execute("""
        SELECT source_asset_id, target_asset_id, protocol, weight FROM edges
    """).fetchall()
    # D55 (§12): the zones in their recorded order, so the graph can draw one band per zone.
    zones = conn.execute("SELECT zone_id, name, purdue_level FROM zones ORDER BY zone_id").fetchall()
    conn.close()
    return {"assets": [dict(r) for r in assets], "edges": [dict(r) for r in edges],
            "zones": [dict(r) for r in zones], "database": database_info()}


@app.get("/assets")
def list_assets():
    conn = get_db()
    rows = conn.execute("""
        SELECT a.asset_id, a.name, a.asset_type, a.is_physical, z.name AS zone
        FROM assets a JOIN zones z ON z.zone_id = a.zone_id ORDER BY a.asset_id
    """).fetchall()
    conn.close()
    return [dict(r) for r in rows]


@app.get("/plant-facts")
def list_plant_facts():
    """The plant-wide part of the operating profile (D30), shown once at the top
    of Screen 3. The scoring prompt opens with the same lines."""
    conn = get_db()
    facts = plant_facts(conn)
    conn.close()
    return facts


@app.get("/candidates")
def list_candidates():
    """Every asset in Screen 3's review (all except the Attacker node, A32), with
    the attack-path steps it sits on.

    D26: on a blind card the AI's answer stays hidden until the reviewer has
    confirmed their own. The design-time `rationale` text is no longer sent,
    because it pre-judged the outcome.

    D30: each card also carries `context`, built by the same function that
    builds the scoring prompt (src/plausibility/prompt.py, asset_context): the
    asset's operating profile, its connections and every step of every path
    through it. The reviewer and the AI therefore judge from the same facts."""
    conn = get_db()
    rows = conn.execute("""
        SELECT a.asset_id, a.name, a.asset_type, a.purdue_level, z.name AS zone,
            cl.criterion_decoy_exists, cl.criterion_attacker_reach,
            cl.criterion_useful_signal, cl.criterion_reliable_indicator,
            cl.passes_plausibility, cl.detectability_risk, cl.is_candidate, cl.blind_first,
            cl.blind_decoy_exists, cl.blind_attacker_reach, cl.blind_useful_signal,
            cl.blind_reliable_indicator, cl.blind_reason, cl.blind_confirmed_at,
            cl.ai_suggested_decoy_exists, cl.ai_suggested_attacker_reach,
            cl.ai_suggested_useful_signal, cl.ai_suggested_reliable_indicator,
            cl.ai_reasoning, cl.ai_model, cl.human_reason, cl.human_confirmed, cl.confirmed_at
        FROM candidate_locations cl
        JOIN assets a ON a.asset_id = cl.asset_id
        JOIN zones z ON z.zone_id = a.zone_id
        ORDER BY a.asset_id
    """).fetchall()
    steps = conn.execute("""
        SELECT s.asset_id, p.name AS path, s.step_order, s.tactic, s.technique_id, s.technique_name,
               (SELECT COUNT(*) FROM attack_path_steps s2 WHERE s2.path_id = s.path_id) AS path_length
        FROM attack_path_steps s JOIN attack_paths p ON p.path_id = s.path_id
        ORDER BY p.path_id, s.step_order
    """).fetchall()
    contexts = {r["asset_id"]: asset_context(conn, r["asset_id"]) for r in rows}
    conn.close()

    by_asset = {}
    for st in steps:
        by_asset.setdefault(st["asset_id"], []).append({k: st[k] for k in st.keys() if k != "asset_id"})
    out = []
    for r in rows:
        d = dict(r)
        d["path_steps"] = by_asset.get(d["asset_id"], [])
        d["n_paths"] = len({st["path"] for st in d["path_steps"]})
        d["context"] = contexts[d["asset_id"]]
        d["ai_hidden"] = bool(d["blind_first"] and not d["blind_confirmed_at"])
        if d["ai_hidden"]:
            for k in KEYS:
                d[f"ai_suggested_{k}"] = None
            d["ai_reasoning"] = None
            d["ai_model"] = None
        out.append(d)
    return out


@app.post("/candidates/{asset_id}/confirm")
def confirm_candidate(asset_id: int, payload: ConfirmPayload):
    """Writes the reviewer's answers and applies Filter 1's rules from
    src/plausibility (D26), the same rules the import and restore scripts use:
    - the sequential rule (the first 'no' ends the card);
    - the path rule (an asset on no modelled path has Interaction No);
    - the reason rule (see ConfirmPayload.reason);
    - the combination rule (pass only if all four are answered and none is 'no').

    A blind card's first confirmation is also stored, once, in the blind_*
    columns, which the AI-agreement measure reads.

    is_candidate follows the Filter 1 result. A candidate still needs a Filter 2
    score before the optimiser will accept it; load_candidate_locations checks that."""
    conn = get_db()
    row = conn.execute("SELECT * FROM candidate_locations WHERE asset_id = ?", (asset_id,)).fetchone()
    if row is None:
        conn.close()
        raise HTTPException(404, f"No candidate_locations row for asset_id {asset_id}")

    n_paths = conn.execute("SELECT COUNT(DISTINCT path_id) FROM attack_path_steps WHERE asset_id = ?",
                           (asset_id,)).fetchone()[0]
    answers = {k: getattr(payload, k) for k in KEYS}
    try:
        ordered = check_answers(answers, n_paths)
        passed = passes(answers, n_paths)
        # Blind card: the AI's answer is not compared here, so a validation
        # message cannot reveal whether the reviewer agreed with it.
        ai = None if row["blind_first"] else {k: row[f"ai_suggested_{k}"] for k in KEYS}
        needs_reason = reason_required(answers, ai, bool(row["blind_first"]), n_paths)
    except RubricError as e:
        conn.close()
        raise HTTPException(422, str(e))
    reason = (payload.reason or "").strip()
    if needs_reason and not reason:
        conn.close()
        raise HTTPException(422, "A reason is required: " + "; ".join(needs_reason))

    now = datetime.now(timezone.utc).isoformat()
    conn.execute("""
        UPDATE candidate_locations SET
            criterion_decoy_exists=?, criterion_attacker_reach=?,
            criterion_useful_signal=?, criterion_reliable_indicator=?,
            human_reason=?, passes_plausibility=?, is_candidate=?, human_confirmed=1, confirmed_at=?
        WHERE asset_id=?
    """, (*ordered, reason or None, int(passed), int(passed), now, asset_id))
    if row["blind_first"] and not row["blind_confirmed_at"]:
        # D26: the first confirmation of a blind card is recorded once and never
        # changed. The final answers above may still change later, with a reason;
        # the agreement measure reads these columns.
        conn.execute("""
            UPDATE candidate_locations SET
                blind_decoy_exists=?, blind_attacker_reach=?, blind_useful_signal=?,
                blind_reliable_indicator=?, blind_reason=?, blind_confirmed_at=?
            WHERE asset_id=?
        """, (*ordered, reason, now, asset_id))
    conn.commit()
    updated = conn.execute("SELECT * FROM candidate_locations WHERE asset_id = ?", (asset_id,)).fetchone()
    conn.close()
    return dict(updated)


@app.get("/attack-paths")
def list_attack_paths():
    conn = get_db()
    paths = []
    for p in conn.execute("SELECT * FROM attack_paths ORDER BY path_id"):
        steps = conn.execute("""
            SELECT aps.step_order, aps.tactic, aps.technique_id, aps.technique_name, a.name AS asset_name
            FROM attack_path_steps aps JOIN assets a ON a.asset_id = aps.asset_id
            WHERE aps.path_id=? ORDER BY step_order
        """, (p["path_id"],)).fetchall()
        paths.append({**dict(p), "steps": [dict(s) for s in steps]})
    conn.close()
    return paths


@app.post("/optimize")
def optimize(payload: OptimizePayload):
    """Runs one of the five methods against the live graph and the current
    candidate set, writes a placement_runs row and its placements rows, and
    returns the
    run_id. The frontend fetches the actual result via GET /runs/{id}
    afterward — deliberate, per 02-prototype-architecture.md §2, so nothing
    displayed didn't come from a durably stored row."""
    if payload.method not in VALID_METHODS:
        raise HTTPException(422, f"method must be one of {VALID_METHODS}")

    g = load_graph(DB_PATH)
    # D55 (§7 (a)): ConduitSL from this database's own conduits; equal to the frozen
    # compute_criticality on the testbed (scripts/plant_input_selftest.py).
    criticality = plant_criticality(g, DB_PATH)
    # D26: the API never runs on a candidate set that bypassed Filter 1's review
    # or lacks a Filter 2 score. There is no legacy switch here.
    try:
        candidates = load_candidate_locations(DB_PATH)
    except CandidateSetError as e:
        raise HTTPException(409, str(e))
    if not candidates:
        raise HTTPException(400, "No candidate locations yet: L is empty until the A32 review in Screen 3 confirms at least one asset that passes Filter 1 (formal-problem-definition.md §4, D26).")
    paths = load_attack_paths(DB_PATH)
    weights = (payload.alpha, payload.beta, payload.gamma, payload.delta, payload.epsilon)

    conn = get_db()
    detectability = {r[0]: r[1] or 0.0 for r in conn.execute("SELECT asset_id, detectability_risk FROM candidate_locations")}

    start = time.perf_counter()
    if payload.method == "random":
        _, results, summary = random_baseline(candidates, paths, criticality, detectability, payload.budget, weights)
        x = max(zip(_, results), key=lambda pr: pr[1].f_score)[0]  # report the best trial's placement; mean/std in summary
        metrics = max(results, key=lambda r: r.f_score)
    elif payload.method == "centrality":
        central_scores = {n: criticality[n]["central"] for n in criticality}
        x, metrics = centrality_baseline(candidates, central_scores, paths, criticality, detectability, payload.budget, weights)
    elif payload.method == "proposed_greedy":
        x, metrics = greedy(candidates, paths, criticality, detectability, payload.budget, weights)
    elif payload.method == "proposed_distorted_greedy":
        # The only method here carrying a worst-case approximation guarantee
        # ((1 - 1/e), Harshaw et al. 2019). Exposed for the scalability argument,
        # NOT as the better performer — it is measurably more conservative than
        # plain greedy on this testbed. See distorted_greedy's docstring and D23.
        x, metrics = distorted_greedy(candidates, paths, criticality, detectability, payload.budget, weights)
    else:  # proposed_milp
        x, metrics, _ = solve_milp(candidates, paths, criticality, detectability, payload.budget, weights)
    runtime = time.perf_counter() - start

    cur = conn.execute("""
        INSERT INTO placement_runs
            (method, alpha, beta, gamma, delta, epsilon, budget,
             coverage_score, early_score, critprot_score, risk_score, cost_score,
             objective_value, runtime_seconds)
        VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)
    """, (payload.method, *weights, payload.budget,
          metrics.coverage, metrics.early, metrics.crit_prot, metrics.risk, metrics.cost,
          metrics.f_score, runtime))
    run_id = cur.lastrowid
    for asset_id in x:
        conn.execute("INSERT INTO placements (run_id, asset_id) VALUES (?, ?)", (run_id, asset_id))
    conn.commit()
    conn.close()
    return {"run_id": run_id}


@app.get("/runs")
def list_runs():
    """Every stored run. Screen 2 reads /runs/compare, which selects from these (D46)."""
    conn = get_db()
    rows = conn.execute("SELECT * FROM placement_runs ORDER BY run_id").fetchall()
    conn.close()
    return [dict(r) for r in rows]


# ---------------------------------------------------------------- Screen 2 (D46)
# The methods Screen 2 reads from stored runs. Random is not among them: a stored
# random run is the best of its 30 trials, illustrative only (D17), so the mean of
# the 30 is computed on request instead, as Phase D compared it.
COMPARE_METHODS = ("proposed_greedy", "proposed_distorted_greedy", "proposed_milp", "centrality")
SCORE_COLUMNS = ("objective_value", "coverage_score", "early_score", "critprot_score", "risk_score", "cost_score")
_SCORE_ATTRS = dict(zip(SCORE_COLUMNS, ("f_score", "coverage", "early", "crit_prot", "risk", "cost")))
WEIGHT_TOL = 1e-9
_GRID = None


def declared_grid() -> tuple[tuple[int, ...], dict]:
    """The declared grid, BUDGETS and WEIGHTINGS, from its one home, scripts/sweep.py.
    It is read through scripts/evaluate.py's declared_grid(), which parses sweep.py's
    text without running it, so Screen 2 and Phase D cannot disagree about the grid."""
    global _GRID
    if _GRID is None:
        path = Path(__file__).resolve().parents[2] / "scripts" / "evaluate.py"
        spec = importlib.util.spec_from_file_location("idecop_evaluate", path)
        ev = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(ev)
        _GRID = ev.declared_grid()
    return _GRID


@app.get("/runs/compare")
def compare_runs(budget: int):
    """Screen 2 (02-prototype-architecture.md §3; D46). For one budget and every
    weighting of the declared grid: the latest stored run of each deterministic
    method (POST /optimize writes them), and the mean of the 30 random placements
    (seed 42), computed on request. A (weighting, method) with no stored run is
    listed under `missing`. Declared before /runs/{run_id}, which would otherwise
    take "compare" for a run id."""
    if budget < 1:
        raise HTTPException(422, "budget must be at least 1")
    budgets, weightings = declared_grid()
    try:
        candidates = load_candidate_locations(DB_PATH)
    except CandidateSetError as e:
        raise HTTPException(409, str(e))
    if not candidates:
        raise HTTPException(400, "No candidate locations yet: L is empty until the A32 review in Screen 3 confirms "
                                 "at least one asset that passes Filter 1 (formal-problem-definition.md §4, D26).")
    criticality = plant_criticality(load_graph(DB_PATH), DB_PATH)   # D55, §7 (a)
    paths = load_attack_paths(DB_PATH)

    conn = get_db()
    detectability = {r[0]: r[1] or 0.0 for r in conn.execute("SELECT asset_id, detectability_risk FROM candidate_locations")}
    stored = conn.execute(
        f"SELECT * FROM placement_runs WHERE budget=? AND method IN ({','.join('?' * len(COMPARE_METHODS))}) "
        "ORDER BY run_id", (budget, *COMPARE_METHODS)).fetchall()
    rows, missing, latest = [], [], {}
    for name, w in weightings.items():
        for method in COMPARE_METHODS:
            match = [r for r in stored if r["method"] == method
                     and all(abs(r[k] - v) <= WEIGHT_TOL for k, v in zip(("alpha", "beta", "gamma", "delta", "epsilon"), w))]
            if match:
                latest[(name, method)] = match[-1]
            else:
                missing.append({"weighting": name, "method": method})
    names = {}
    for r in latest.values():
        names[r["run_id"]] = sorted(a[0] for a in conn.execute(
            "SELECT a.name FROM placements p JOIN assets a ON a.asset_id = p.asset_id WHERE p.run_id=?", (r["run_id"],)))
    conn.close()

    for name, w in weightings.items():
        for method in COMPARE_METHODS:
            r = latest.get((name, method))
            if r is not None:
                rows.append({"weighting": name, "method": method, "source": "stored run", "run_id": r["run_id"],
                             "run_timestamp": r["run_timestamp"], "placement": names[r["run_id"]],
                             **{c: r[c] for c in SCORE_COLUMNS}})
        _, results, summary = random_baseline(candidates, paths, criticality, detectability, budget, w)
        rows.append({"weighting": name, "method": "random", "source": "mean of 30 random placements (seed 42), "
                     "computed on request; a stored random run is one trial (D17)", "run_id": None,
                     "run_timestamp": None, "placement": None,
                     **{c: sum(getattr(t, a) for t in results) / len(results) for c, a in _SCORE_ATTRS.items()},
                     "objective_std": summary["std_f"], "trials": len(results)})
    return {"budget": budget, "budgets": list(budgets),
            "weightings": [{"name": n, **dict(zip(("alpha", "beta", "gamma", "delta", "epsilon"), w))}
                           for n, w in weightings.items()],
            "methods": [*COMPARE_METHODS, "random"], "rows": rows, "missing": missing}


@app.get("/runs/{run_id}")
def get_run(run_id: int):
    conn = get_db()
    run = conn.execute("SELECT * FROM placement_runs WHERE run_id=?", (run_id,)).fetchone()
    if run is None:
        conn.close()
        raise HTTPException(404, f"No run with id {run_id}")
    placed = conn.execute("""
        SELECT a.asset_id, a.name FROM placements p JOIN assets a ON a.asset_id = p.asset_id
        WHERE p.run_id=?
    """, (run_id,)).fetchall()
    conn.close()
    return {**dict(run), "placements": [dict(p) for p in placed]}


@app.post("/runs/{run_id}/explain")
def explain_run(run_id: int):
    """A plain-language explanation of a stored run of the proposed method
    (02-ai-role.md §1), written by the local model and checked before it is shown:
    every number must be one of the facts the model was given, and every asset it
    names must belong to the run (03-evaluation-methodology.md §6). A text that
    fails either check, or no reply at all, is replaced by a template built from
    the same facts, and the reply says why.

    Until the four counted explanations exist (scripts/explain_counted.py run),
    the model is not called and the template is served, so the counted run is the
    first generation after the commit that fixes the prompt and checks (D39 item 8)."""
    conn = get_db()
    run = conn.execute("SELECT * FROM placement_runs WHERE run_id=?", (run_id,)).fetchone()
    if run is None:
        conn.close()
        raise HTTPException(404, f"No run with id {run_id}")
    if run["method"] not in PROPOSED_METHODS:
        conn.close()
        raise HTTPException(422, "Explanations are given for the proposed method's runs only (02-ai-role.md §1).")
    if not explanations_valid():
        conn.close()
        raise HTTPException(409, "Explanations are not available on this plant's database: the explanation reads "
                                 "criticality through the frozen compute_criticality, which reads the testbed's "
                                 "conduits (D55, docs/04-plant-data-input.md §7 (d)). The metric breakdown stands.")
    placed = [r[0] for r in conn.execute("SELECT asset_id FROM placements WHERE run_id=?", (run_id,))]
    weights = (run["alpha"], run["beta"], run["gamma"], run["delta"], run["epsilon"])
    try:
        ctx = explain_context(DB_PATH)
    except CandidateSetError as e:
        conn.close()
        raise HTTPException(409, str(e))
    s = explain_ollama.settings()
    call = counted_run_done()
    result = explain_placement(ctx, placed, run["budget"], weights, run["method"], call_model=call,
                               url=s["url"], model=s["model"], timeout=s["timeout"])
    if not call:
        reason = ("The model is not called until the four counted explanations exist "
                  "(scripts/explain_counted.py run; D39 item 8). This is the template.")
    elif result["error"]:
        reason = f"No reply from the model ({result['error']}). This is the template."
    elif result["source"] == "template":
        if "empty" in result["failures"]:
            reason = "The model returned an empty text. This is the template."
        else:
            failed = [n for k, n in (("numbers", "number"), ("assets", "asset")) if k in result["failures"]]
            reason = (f"The model's text failed the {' and '.join(failed)} check{'s' if len(failed) > 1 else ''}. "
                      "This is the template.")
    else:
        reason = None
    cur = conn.execute("INSERT INTO explanations (run_id, explanation_text, model_used) VALUES (?,?,?)",
                       (run_id, result["text"], result["model_used"]))
    conn.commit()
    explanation_id = cur.lastrowid
    conn.close()
    return {"run_id": run_id, "explanation_id": explanation_id, "text": result["text"],
            "source": result["source"], "model": s["model"] if call else None, "reason": reason,
            "checks": result["checks"], "failures": result["failures"], "deviations": result["deviations"],
            "model_text": result["model_text"] if result["source"] == "template" else None,
            "seconds": (result["model_meta"] or {}).get("elapsed_seconds")}


@app.get("/health")
def health():
    return {"status": "ok", "db_exists": DB_PATH.exists(), "database": database_info()}


# ---------------------------------------------------------------- Plant input
# D55 (docs/04-plant-data-input.md §12): the Plant input screen edits a plant's
# workbook, the CSV sheets under data/plants/<plant>/, through these endpoints,
# with the same checks, drafts and build as scripts/plant_import.py. The
# testbed's and the template's folders are read-only here: copy them first.

from src.plant_input import PLANTS_DIR  # noqa: E402

READ_ONLY_PLANTS = ("testbed", "template")


def read_only(name: str) -> bool:
    """Case is ignored, because Windows folder names ignore it: /plants/Testbed is the
    testbed's folder there (review finding F9)."""
    return (name or "").lower() in READ_ONLY_PLANTS


def database_info() -> dict:
    p = DB_PATH.resolve()
    plant = p.parent.name if p.parent.parent == PLANTS_DIR.resolve() else None
    return {"path": str(DB_PATH), "testbed": p == TESTBED_DB.resolve(), "plant": plant}


def explanations_valid() -> bool:
    """The explanation reads criticality through the frozen compute_criticality,
    which reads the testbed's conduits (§7 (d)). It is valid on a database whose
    ConduitSL from its own conduits equals that from the testbed's: the testbed
    and its copies, and any plant with the same zones and conduits."""
    if DB_PATH.resolve() == TESTBED_DB.resolve():
        return True
    if not TESTBED_DB.exists():
        return False
    g = load_graph(DB_PATH)
    return load_conduit_sl(g, DB_PATH) == load_conduit_sl(g, TESTBED_DB)


class WorkbookPayload(BaseModel):
    sheets: dict = Field(..., description="{sheet: [row, ...]}, the sheets of docs/04-plant-data-input.md §3")


class ImportPayload(BaseModel):
    sheets: dict = Field(..., description="{sheet: csv_text}")


class DatabasePayload(BaseModel):
    plant: str | None = Field(None, description="a built plant's name, or null for the testbed")


def _folder(name: str, must_exist: bool = True) -> Path:
    try:
        folder = plant_wf.plant_folder(name)
    except ValueError as e:
        raise HTTPException(422, str(e))
    if must_exist and not folder.is_dir():
        raise HTTPException(404, f"No plant named {name}")
    return folder


def _writable(name: str) -> Path:
    if read_only(name):
        raise HTTPException(409, f"The {name} workbook is read-only here; copy it under a new name first.")
    return _folder(name, must_exist=False)


def _workbook(name: str, payload: WorkbookPayload | None) -> dict:
    from src.plant_input.sheets import from_json
    if payload is not None:
        return from_json(payload.sheets)
    try:
        return read_folder(_folder(name))
    except SheetError as e:
        raise HTTPException(422, str(e))


def _stage(wb: dict, stage: str | None) -> str:
    """The build stage once either drafted sheet exists, so that a missing other one
    is reported before Build is pressed (review finding F5)."""
    if stage in ("draft", "build"):
        return stage
    return "build" if ("asset_profiles" in wb or "paths" in wb) else "draft"


@app.get("/plants")
def list_plants():
    out = []
    if PLANTS_DIR.is_dir():
        for d in sorted(PLANTS_DIR.iterdir()):
            if d.is_dir() and plant_wf.NAME.match(d.name):
                out.append({"name": d.name, "built": (d / "plant.db").exists(), "read_only": read_only(d.name),
                            "sheets": sorted(p.stem for p in d.glob("*.csv") if p.stem in SHEETS)})
    return {"plants": out, "database": database_info()}


@app.get("/plants/{name}")
def get_plant(name: str):
    folder = _folder(name)
    try:
        wb = read_folder(folder)
    except SheetError as e:
        raise HTTPException(422, str(e))
    return {"name": name, "sheets": to_json(wb), "built": (folder / "plant.db").exists(),
            "read_only": read_only(name)}


@app.put("/plants/{name}")
def put_plant(name: str, payload: WorkbookPayload):
    """Saves the sheets given (others are left as they are) and returns the checks."""
    _writable(name)
    folder = plant_wf.save_workbook(name, payload.sheets)
    wb = read_folder(folder)
    return plant_wf.check_workbook(wb, _stage(wb, None))


@app.post("/plants/{name}/copy")
def copy_plant(name: str, to: str):
    """A new plant from an existing workbook's sheets (never its database)."""
    import shutil
    src = _folder(name)
    dst = _writable(to)
    if dst.exists():
        raise HTTPException(409, f"A plant named {to} exists already")
    dst.mkdir(parents=True)
    for p in src.glob("*.csv"):
        if p.stem in SHEETS:
            shutil.copyfile(p, dst / p.name)
    return {"name": to}


@app.post("/plants/{name}/check")
def check_plant(name: str, payload: WorkbookPayload | None = None, stage: str | None = None):
    """The checks of §5 on the workbook sent, or on the saved sheets."""
    wb = _workbook(name, payload)
    return plant_wf.check_workbook(wb, _stage(wb, stage))


@app.post("/plants/{name}/draft")
def draft_plant(name: str, payload: WorkbookPayload | None = None, max_paths: int = plant_wf.DEFAULT_MAX_PATHS):
    """§4.7 and §4.8: generated paths and profile drafts, returned, not saved."""
    if not 1 <= max_paths <= 500:
        raise HTTPException(422, "max_paths must be 1–500")
    return plant_wf.draft_workbook(_workbook(name, payload), max_paths=max_paths)


@app.post("/plants/{name}/build")
def build_plant(name: str):
    """§6's build on the saved sheets, into data/plants/<name>/plant.db. A
    previous build's Screen 3 answers are kept for every card whose facts did
    not change (D30's context hash) and reopened for the rest."""
    if read_only(name):
        raise HTTPException(409, f"The {name} workbook is read-only here; copy it under a new name first.")
    out = plant_wf.build_folder(_folder(name), overwrite=True)
    if not out["ok"]:
        raise HTTPException(422, {"message": out.get("refused") or "The workbook has errors.", "issues": out["issues"]})
    return out


@app.post("/plants/{name}/import")
def import_plant(name: str, payload: ImportPayload):
    """CSV sheets chosen in the browser, sent as text (so no upload package is needed)."""
    from src.plant_input.sheets import write_sheet
    folder = _writable(name)
    parsed = {}
    for sheet, text in payload.sheets.items():
        if sheet not in SHEETS:
            raise HTTPException(422, f"{sheet} is not one of the sheets: {', '.join(SHEETS)}")
        try:
            check_text(text, sheet)       # review finding F8
            parsed[sheet] = parse_csv(text, sheet)
        except SheetError as e:
            raise HTTPException(422, str(e))
    for sheet, t in parsed.items():
        write_sheet(folder, sheet, t["rows"], header=t["header"])
    wb = read_folder(folder)
    return plant_wf.check_workbook(wb, _stage(wb, None))


@app.get("/plants/{name}/export")
def export_plant(name: str):
    folder = _folder(name)
    return {"sheets": {p.stem: p.read_text(encoding="utf-8") for p in sorted(folder.glob("*.csv"))
                       if p.stem in SHEETS}}


@app.get("/database")
def get_database():
    return database_info()


@app.post("/database")
def set_database(payload: DatabasePayload):
    """Which database the API serves: a built plant's, or the testbed's (null)."""
    global DB_PATH
    if payload.plant is None:
        DB_PATH = TESTBED_DB
    else:
        db = _folder(payload.plant) / "plant.db"
        if not db.exists():
            raise HTTPException(404, f"{payload.plant} has not been built yet")
        DB_PATH = db.resolve()
    return database_info()
