import { Fragment, useCallback, useEffect, useRef, useState } from "react";
import "./AIProfiles.css";
import { call, when, whereItRuns, keyLine, COST_LABEL, STATUS_LABEL } from "./ai.js";

// Screen 3's AI panel (D56; docs/04-ai-suggestions-proposal.md §7). It names the active
// profile, starts a run in the background, shows its progress, and lists every run made on
// the loaded plant. A run writes only the AI's suggestion columns: a card you confirmed keeps
// the suggestion it was confirmed against, and nothing reaches the optimiser until a person
// confirms the card (D26).

function RunItems({ runId }) {
  const [items, setItems] = useState(null);
  const [error, setError] = useState(null);
  useEffect(() => {
    call(`/ai/runs/${runId}`).then((r) => setItems(r.items)).catch((e) => setError(e.message));
  }, [runId]);
  if (error) return <p className="error">{error}</p>;
  if (!items) return <p className="aip-hint">Loading…</p>;
  return (
    <ul className="aip-items">
      {items.map((it) => (
        <li key={it.asset_id} className={it.status === "ok" ? "" : "aip-bad"}>
          {it.asset_name}: {it.status === "ok" ? "answered" : `no usable answer (${it.error})`}
          {it.applied ? ` — ${it.applied}` : ""}
        </li>
      ))}
    </ul>
  );
}

function History({ runs }) {
  const [open, setOpen] = useState(null);
  const [saved, setSaved] = useState({});
  async function exportRun(id) {
    try {
      const r = await call(`/ai/runs/${id}/export`, { method: "POST" });
      setSaved((s) => ({ ...s, [id]: `Exported to ${r.file}` }));
    } catch (e) {
      setSaved((s) => ({ ...s, [id]: e.message }));
    }
  }
  if (!runs.length) return null;
  return (
    <details className="aip-history">
      <summary>Run history ({runs.length})</summary>
      <table>
        <thead>
          <tr><th>Run</th><th>Started</th><th>Profile and model</th><th>Cards</th><th>Result</th><th /></tr>
        </thead>
        <tbody>
          {runs.map((r) => (
            <Fragment key={r.run_id}>
              <tr data-run={r.run_id}>
                <td>{r.run_id}</td>
                <td>{when(r.started_at)}</td>
                <td title={`${r.host}${r.on_premises ? " (on-premises)" : ""}`}>
                  {r.profile_label}<br /><span className="meta">{r.model_reported ?? r.model}</span>
                </td>
                <td>{r.n_ok} of {r.n_cards} answered{r.n_failed ? `, ${r.n_failed} without an answer` : ""}</td>
                <td title={r.cloud_warning_accepted ? "The off-site warning was accepted for this run." : undefined}>
                  {STATUS_LABEL[r.status] ?? r.status}{r.message ? `: ${r.message}` : ""}
                </td>
                <td>
                  <button className="btn aip-small" onClick={() => setOpen(open === r.run_id ? null : r.run_id)}>
                    {open === r.run_id ? "Hide cards" : "Cards"}
                  </button>
                  {r.status !== "running" && (
                    <button className="btn aip-small"
                            title="Nothing is lost without this: every run is already saved in the plant's database. This only writes the run, with the model's raw answers, to a file in the plant's ai-runs folder, for example to keep with the thesis."
                            onClick={() => exportRun(r.run_id)}>Export to file</button>
                  )}
                  {saved[r.run_id] && <div className="meta">{saved[r.run_id]}</div>}
                </td>
              </tr>
              {open === r.run_id && (
                <tr><td colSpan={6}><RunItems runId={r.run_id} /></td></tr>
              )}
            </Fragment>
          ))}
        </tbody>
      </table>
    </details>
  );
}

// Whether the active profile's model was shown to work (Make active tests it first since the
// user's report of 12 December 2026; a profile made active before that, or forced, may not have).
function TestLine({ t }) {
  if (!t)
    return <p className="aip-warn" data-panel-test="none">This profile has not been tested. Test it on the AI profiles screen before you generate.</p>;
  if (!t.current)
    return <p className="aip-warn" data-panel-test="outdated">This profile's settings changed after its last test. Test it again on the AI profiles screen.</p>;
  if (!t.ok)
    return <p className="aip-bad" data-panel-test="failed">This profile's last test failed ({when(t.at)}): {t.summary} Generate will likely fail too.</p>;
  return (
    <p className="aip-hint" data-panel-test="ok">
      Last test passed {when(t.at)}{t.seconds_per_card != null ? `: about ${Math.max(1, Math.round(t.seconds_per_card))} s a card` : ""}.
    </p>
  );
}

export default function AIPanel({ onNavigate, onFinished }) {
  const [status, setStatus] = useState(null);
  const [runs, setRuns] = useState([]);
  const [running, setRunning] = useState(null); // the run in progress, as GET /ai/runs/{id} returns it
  const [tick, setTick] = useState(false);
  const [warning, setWarning] = useState(null);
  const [error, setError] = useState(null);
  const [busy, setBusy] = useState(false);
  const [cancelling, setCancelling] = useState(false);
  const finished = useRef(onFinished);
  finished.current = onFinished;

  const refresh = useCallback(async () => {
    try {
      const [s, r] = await Promise.all([call("/ai/status"), call("/ai/runs")]);
      setStatus(s);
      setRuns(r.runs);
      if (s.running) setRunning((cur) => cur ?? { run_id: s.running, n_done: 0, n_cards: 0, status: "running" });
    } catch (e) {
      setError(e.message);
    }
  }, []);
  useEffect(() => { refresh(); }, [refresh]);

  // While a run is going, read its progress every second and a half; when it ends,
  // reload the cards so the fresh suggestions show.
  const runId = running?.run_id;
  useEffect(() => {
    if (!runId) return undefined;
    let stopped = false;
    const timer = setInterval(async () => {
      try {
        const r = await call(`/ai/runs/${runId}`);
        if (stopped) return;
        if (r.status === "running") setRunning(r);
        else {
          setRunning(null);
          setCancelling(false);
          refresh();
          finished.current?.();
        }
      } catch (e) {
        setError(e.message);
      }
    }, 1500);
    return () => { stopped = true; clearInterval(timer); };
  }, [runId, refresh]);

  async function start(scope) {
    setError(null);
    setWarning(null);
    setBusy(true);
    try {
      // The tick names a host; the backend checks it is still the active profile's (finding A15).
      const body = { scope, accept_cloud_warning: tick };
      if (tick && status?.active_profile) body.cloud_host = status.active_profile.host;
      const r = await call("/ai/runs", { method: "POST", body: JSON.stringify(body) });
      setRunning({ run_id: r.run_id, n_done: 0, n_cards: 0, status: "running" });
      setTick(false);
    } catch (e) {
      if (e.detail?.code === "cloud_warning") setWarning(e.detail);
      else setError(e.message);
    } finally {
      setBusy(false);
    }
  }

  async function cancel() {
    try {
      await call(`/ai/runs/${runId}/cancel`, { method: "POST" });
      setCancelling(true);
    } catch (e) {
      setError(e.message);
    }
  }

  if (!status) {
    return error ? <div className="aip-panel"><p className="error">{error}</p></div> : null;
  }

  const p = status.active_profile;
  const change = onNavigate && (
    <button className="btn" onClick={() => onNavigate("ai")}>{p ? "Change" : "Choose a profile"}</button>
  );

  if (!status.allowed) {
    const text = status.database?.testbed
      ? "The demo plant (testbed) keeps the AI suggestions it already has: they are part of the study's record. "
        + "To generate suggestions, load a plant on the Plant input screen."
      : "AI suggestions are generated for a plant built on the Plant input screen. Load one first.";
    return (
      <div className="aip-panel" data-ai-panel="off">
        <div className="aip-panel-head">
          <p title={status.why_not}><strong>AI suggestions:</strong> {text}</p>
          {change}
        </div>
      </div>
    );
  }

  const blocked = status.onprem_only && p && !p.on_premises_effective;
  const keyMissing = p && p.key.needed && !p.key.found;
  const offsite = p && !p.on_premises_effective;
  const needsTick = offsite && !status.dummy;
  const canRun = p && !blocked && !keyMissing && !running && !busy && (!needsTick || tick);
  const last = runs.find((r) => r.status !== "running");

  return (
    <div className="aip-panel" data-ai-panel="on">
      <div className="aip-panel-head">
        <p>
          <strong>AI profile:</strong>{" "}
          {p ? <>{p.label} · {COST_LABEL[p.cost] ?? p.cost} · {whereItRuns(p)}</> : "none chosen yet"}
        </p>
        {change}
      </div>
      {keyMissing && <p className="aip-bad">{keyLine(p.key)}{p.key.problem ? "" : " on the AI profiles screen."}</p>}
      {p?.on_premises_note && <p className="aip-bad">{p.on_premises_note}</p>}
      {p && <TestLine t={p.last_test} />}
      {blocked && (
        <p className="aip-bad">
          This computer allows on-premises models only (IDECOP_AI_ONPREM_ONLY), so this profile cannot be used.
        </p>
      )}

      {needsTick && !running && (
        <div className="aip-warning" data-warning="cloud">
          <p>
            <strong>{status.plant} is not an example plant.</strong> Generate sends each card's facts (
            {status.sends.join(", ")}) to <strong>{p.host}</strong>. Read the caution on the AI profiles screen
            first.
          </p>
          <label>
            <input type="checkbox" checked={tick} onChange={(e) => setTick(e.target.checked)} />
            <span>I have checked that this plant's data may be sent to {p.host}, for this run.</span>
          </label>
        </div>
      )}
      {warning && !needsTick && <p className="aip-bad">{warning.message}</p>}

      {running ? (
        <p className="aip-progress">
          <progress max={running.n_cards || 1} value={running.n_done} />
          {running.n_cards
            ? `Asking the AI about card ${Math.min(running.n_done + 1, running.n_cards)} of ${running.n_cards}…`
            : "Starting…"}{" "}
          {cancelling
            ? <span className="meta" data-cancelling="yes">Cancelling: the request already sent is let finish, then the run stops.</span>
            : <button className="btn aip-small" onClick={cancel}>Cancel</button>}
        </p>
      ) : (
        <div className="aip-actions">
          <button className="btn btn-primary" disabled={!canRun} onClick={() => start("generate")}
                  title="Asks the AI about every card you have not confirmed, and fills in beside cards you scored by hand. A card you confirmed keeps its suggestion.">
            {runs.length ? "Generate fresh suggestions" : "Generate suggestions"}
          </button>
          {runs.length > 0 && (
            <button className="btn" disabled={!canRun} onClick={() => start("retry")}
                    title="Asks again only about the cards that have no suggestion now.">
              Retry cards without a suggestion
            </button>
          )}
        </div>
      )}
      {!running && runs.length > 0 && (
        <p className="aip-hint">Unconfirmed cards then show the new suggestions; confirmed cards keep theirs.</p>
      )}
      {error && <p className="error">{error}</p>}
      {last && !running && (
        <p className="aip-last" data-last-run={last.run_id}>
          Last run (run {last.run_id}, {when(last.finished_at ?? last.started_at)}, {last.profile_label}):{" "}
          {STATUS_LABEL[last.status] ?? last.status}. {last.message}
        </p>
      )}
      <History runs={runs} />
    </div>
  );
}
