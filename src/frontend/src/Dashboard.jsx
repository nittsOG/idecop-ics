import { useEffect, useState } from "react";
import "./Dashboard.css";
import PlantGraph from "./PlantGraph.jsx";
import Problem from "./Problem.jsx";
import { UNREACHABLE } from "./messages.js";

// Screen 1 — the single-run dashboard, per 02-prototype-architecture.md §3.
// Real graph + real optimizer results, via the tested /graph, /optimize,
// /runs/{id} endpoints. The AI explanation comes from POST /runs/{id}/explain
// (D42): a local model's text, shown only if every number and asset in it
// checks out against the run, otherwise a template built from the same facts.
const API = "http://127.0.0.1:8000";
const METHODS = [
  { key: "random", label: "Random" },
  { key: "centrality", label: "Centrality" },
  { key: "proposed_greedy", label: "Proposed" },
];

// D55 (§7 (e)): the graph is drawn by PlantGraph, which keeps the testbed's fixed
// positions (testbed-architecture.md's zone layout) and lays any other plant out
// by zone bands. The budget is chosen here per run (§3); it was fixed at 2.
const BUDGETS = [1, 2, 3, 4, 5, 6];

function MetricCard({ label, value }) {
  return (
    <div className="metric-card">
      <p className="metric-label">{label}</p>
      <p className="metric-value">{value}</p>
    </div>
  );
}

// D57: which decoy locations came from cards accepted from the AI without an expert's
// check, read from the cards as they stand now.
function ReviewBasis({ run }) {
  const accepted = run.shortlist?.accepted_from_ai ?? [];
  if (!accepted.length) return null;
  const placed = (run.placements ?? []).filter((p) => p.accepted_from_ai).map((p) => p.name);
  return (
    <div className="review-basis">
      <p>
        {accepted.length} of the {run.shortlist.size} decoy locations on the shortlist were accepted from the AI,
        not checked by an expert: {accepted.join(", ")}.
      </p>
      <p>
        {placed.length
          ? `Placed in this run from those: ${placed.join(", ")}.`
          : "None of them was placed in this run."}
      </p>
    </div>
  );
}

export default function Dashboard({ onNavigate }) {
  const [graph, setGraph] = useState(null);
  const [method, setMethod] = useState("proposed_greedy");
  const [budget, setBudget] = useState(2);
  const [run, setRun] = useState(null);
  const [loading, setLoading] = useState(false);
  // A graph that cannot be loaded leaves nothing to show; a refused Run leaves the graph on
  // screen with the reason above it (user, 11 December 2026: the refusal used to replace the
  // whole Dashboard).
  const [loadError, setLoadError] = useState(null);
  const [runError, setRunError] = useState(null);
  const [explanation, setExplanation] = useState(null);
  const [explaining, setExplaining] = useState(false);
  const [explainError, setExplainError] = useState(null);

  useEffect(() => {
    // D30: an error reply carries the backend's own message (for example, a database
    // built before D30), so it is shown rather than drawn as if it were a graph.
    fetch(`${API}/graph`)
      .then(
        async (r) => {
          const data = await r.json().catch(() => ({}));
          if (!r.ok) throw new Error(data.detail ?? `The backend returned ${r.status}.`);
          setGraph(data);
        },
        (e) => {
          throw new Error(`${UNREACHABLE}: ${e.message}`);
        }
      )
      .catch((e) => setLoadError(e.message));
  }, []);

  async function runOptimize() {
    setLoading(true);
    setRunError(null);
    setExplanation(null);
    setExplainError(null);
    try {
      const optRes = await fetch(`${API}/optimize`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ method, budget }),
      });
      // D26: the API explains why it refuses (empty or unreviewed candidate set), so show that text.
      if (!optRes.ok) {
        const data = await optRes.json().catch(() => ({}));
        throw new Error(data.detail ?? `optimize returned ${optRes.status}`);
      }
      const { run_id } = await optRes.json();
      const runRes = await fetch(`${API}/runs/${run_id}`);
      if (!runRes.ok) throw new Error(`runs/${run_id} returned ${runRes.status}`);
      setRun(await runRes.json());
    } catch (e) {
      // The earlier run's numbers are not left beside the refusal of this one. A failed request
      // (backend stopped) arrives here as a TypeError from fetch.
      setRun(null);
      setRunError(e instanceof TypeError ? `${UNREACHABLE}: ${e.message}` : e.message);
    } finally {
      setLoading(false);
    }
  }

  async function explain() {
    setExplaining(true);
    setExplainError(null);
    try {
      const res = await fetch(`${API}/runs/${run.run_id}/explain`, { method: "POST" });
      const data = await res.json().catch(() => ({}));
      if (!res.ok) throw new Error(data.detail ?? `explain returned ${res.status}`);
      setExplanation(data);
    } catch (e) {
      setExplainError(e instanceof TypeError ? `${UNREACHABLE}: ${e.message}` : e.message);
    } finally {
      setExplaining(false);
    }
  }

  if (loadError) return <div className="dash"><Problem message={loadError} /></div>;
  if (!graph) return <div className="dash"><p>Loading graph…</p></div>;

  const placedIds = new Set((run?.placements ?? []).map((p) => p.asset_id));
  const nameOf = new Map(graph.assets.map((a) => [a.asset_id, a.name]));
  const placedNames = new Set([...placedIds].map((id) => nameOf.get(id)));
  const graphEdges = graph.edges.map((e) => ({ from: nameOf.get(e.source_asset_id), to: nameOf.get(e.target_asset_id) }));
  const graphAssets = graph.assets.map((a) => ({ name: a.name, zone: a.zone, type: a.asset_type }));
  const db = graph.database;

  return (
    <div className="dash">
      <div className="toolbar">
        {METHODS.map((m) => (
          <button
            key={m.key}
            className={method === m.key ? "btn btn-active" : "btn"}
            onClick={() => setMethod(m.key)}
          >
            {m.label}
          </button>
        ))}
        <label className="budget">
          Budget{" "}
          <select value={budget} onChange={(e) => setBudget(Number(e.target.value))} aria-label="Budget">
            {BUDGETS.map((b) => <option key={b} value={b}>{b}</option>)}
          </select>
        </label>
        <button className="btn btn-run" onClick={runOptimize} disabled={loading}>
          {loading ? "Running…" : "Run"}
        </button>
      </div>

      {runError && <Problem message={runError} onNavigate={onNavigate} />}

      <div className="dash-grid">
        <div className="panel graph-panel">
          <PlantGraph zones={graph.zones ?? []} assets={graphAssets} edges={graphEdges} placed={placedNames}
                      testbedLayout width={400} />
          {db && !db.testbed && <p className="hint db-note">Plant: {db.plant ?? db.path}</p>}
        </div>

        <div className="panel side-panel">
          {run ? (
            <>
              <div className="metrics-grid">
                <MetricCard label="Coverage" value={`${Math.round(run.coverage_score * 100)}%`} />
                <MetricCard label="Early" value={run.early_score.toFixed(2)} />
                <MetricCard label="CritProt" value={`${Math.round(run.critprot_score * 100)}%`} />
                <MetricCard label="Cost" value={run.cost_score} />
              </div>
              <ReviewBasis run={run} />
              <div className="panel explain-panel">
                <p className="explain-label">AI explanation</p>
                {!run.method.startsWith("proposed") ? (
                  <p className="explain-placeholder">Explanations are given for the proposed method's placement.</p>
                ) : explanation ? (
                  <>
                    <p className="explain-text">{explanation.text}</p>
                    <p className="explain-meta">
                      {explanation.source === "model"
                        ? `Written by ${explanation.model}. Every number and asset in it was checked against this run.`
                        : explanation.reason}
                    </p>
                  </>
                ) : (
                  <>
                    <p className="explain-placeholder">
                      A local model explains why this placement was chosen. It cannot change the placement.
                    </p>
                    <button className="btn btn-explain" onClick={explain} disabled={explaining}>
                      {explaining ? "Explaining…" : "Explain this placement"}
                    </button>
                  </>
                )}
                {explainError && <div className="explain-error"><Problem message={explainError} /></div>}
              </div>
            </>
          ) : (
            <p className="hint">Pick a method and a budget (the number of decoys), then press Run.</p>
          )}
        </div>
      </div>
    </div>
  );
}
