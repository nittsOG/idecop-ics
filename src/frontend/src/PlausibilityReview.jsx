import { useEffect, useState } from "react";
import "./App.css";
import AIPanel from "./AIPanel.jsx";
import { when } from "./ai.js";

// Screen 3 — plausibility review (Filter 1, formal-problem-definition.md §4).
// D26: route A (the AI's answers pre-fill each card, you confirm or change them)
// with three safeguards:
// - three blind cards that you score before seeing any AI answer;
// - a written reason wherever an answer decides the outcome;
// - no silent fallback to the AI's answer.
// D57 (the user's choice, 12 December 2026): on a plant, a reviewer who cannot judge a
// card may press Accept AI answer, one card at a time. The card is confirmed with the
// AI's four answers and its reasoning as the reason, and is marked everywhere as
// accepted from the AI, not checked by an expert.
// The rules mirror src/plausibility; the API enforces them, so a mismatch here
// shows up as an error message, never as a wrong score.
const API = "http://127.0.0.1:8000";

const CRITERIA = [
  ["decoy_exists", "Feasibility", "Can a convincing decoy of this asset type exist at this position?"],
  ["attacker_reach", "Interaction", "Would an attacker on the listed paths interact with it?"],
  ["useful_signal", "Intelligence yield", "Would the interaction tell you something useful?"],
  ["reliable_indicator", "Malice fidelity", "Is a touch reliably an attacker, not routine benign activity?"],
];
const LEVELS = [
  ["yes", "Yes"],
  ["mostly_yes", "Mostly Yes"],
  ["mostly_no", "Mostly No"],
  ["no", "No"],
];
const LABEL = Object.fromEntries(LEVELS);
const BOUNDARY = new Set(["mostly_no", "no"]);

// The four answers this card currently shows. Two rules are applied here:
// - sequential: once a criterion is No, every later one is blank;
// - path rule (§4): an asset on no modelled path has Interaction No once its
//   Feasibility is answered with anything but No.
function currentAnswers(candidate, edits) {
  const start = (key) => {
    if (key in edits) return edits[key] || null;
    if (candidate.human_confirmed) return candidate[`criterion_${key}`];
    if (candidate.blind_first) return null;
    return candidate[`ai_suggested_${key}`]; // route A: the AI's answer pre-fills the card
  };
  const out = {};
  let stopped = false;
  for (const [key] of CRITERIA) {
    out[key] = stopped ? null : start(key) ?? null;
    if (key === "attacker_reach" && candidate.n_paths === 0 && out.decoy_exists && out.decoy_exists !== "no")
      out[key] = "no";
    if (out[key] === "no") stopped = true;
  }
  return out;
}

// Criteria that come after a No, so cannot be answered (the first No ends the card).
function afterNo(answers) {
  const idx = CRITERIA.findIndex(([k]) => answers[k] === "no");
  return new Set(idx < 0 ? [] : CRITERIA.slice(idx + 1).map(([k]) => k));
}

function missing(answers) {
  for (const [key, name] of CRITERIA) {
    if (answers[key] === "no") return null;
    if (!answers[key]) return name;
  }
  return null;
}

function reasonTriggers(candidate, answers) {
  // Mirrors src/plausibility reason_required(); the API enforces it.
  const t = [];
  if (candidate.blind_first) t.push("blind card");
  else {
    const ai = CRITERIA.map(([k]) => candidate[`ai_suggested_${k}`] ?? null);
    if (ai.every((v) => v === null)) t.push("there is no AI suggestion");
    else {
      const changed = CRITERIA.filter(([k], i) => (answers[k] ?? null) !== ai[i]).map(([, n]) => n);
      if (changed.length) t.push(`you changed the AI's answer on ${changed.join(", ")}`);
    }
  }
  const boundary = CRITERIA.filter(
    ([k]) => BOUNDARY.has(answers[k]) && !(k === "attacker_reach" && candidate.n_paths === 0)
  ).map(([, n]) => n);
  if (boundary.length) t.push(`Mostly No or No on ${boundary.join(", ")}`);
  if (candidate.n_paths > 1)
    t.push(`on ${candidate.n_paths} attack paths: give each path's Interaction level (weakest path decides)`);
  return t;
}

// D30: what the card shows about the asset is built by the same function that
// builds the scoring prompt (src/plausibility/prompt.py, asset_context), so the
// reviewer and the AI judge from the same facts: the operating profile, the
// connections, and every step of every path through the asset.
function AssetContext({ context }) {
  const { profile, neighbours, paths } = context;
  return (
    <div className="context">
      {profile && (
        <dl className="profile">
          <dt>Role</dt>
          <dd>{profile.role}</dd>
          <dt>Runs</dt>
          <dd>{profile.runs}</dd>
          <dt>Routine activity that reaches it</dt>
          <dd>{profile.routine_activity}</dd>
        </dl>
      )}
      <p className="context-label">Connections</p>
      {neighbours.length ? (
        <ul className="connections">
          {neighbours.map((n, i) => (
            <li key={i}>
              {n.direction} {n.asset}
              {n.protocol ? ` (${n.protocol})` : ""}
            </li>
          ))}
        </ul>
      ) : (
        <p className="connections none">None recorded.</p>
      )}
      <p className="context-label">Attack paths through this asset</p>
      {paths.length ? (
        paths.map((p) => (
          <div key={p.path} className="path-block">
            <p className="path-title">
              <strong>{p.path}</strong> — {p.description}
            </p>
            <ol className="paths">
              {p.steps.map((st) => {
                const here = p.positions.includes(st.order);
                return (
                  <li key={st.order} className={here ? "here" : ""}>
                    {st.asset} · {st.tactic} · {st.technique}
                    {here ? "  ← this asset" : ""}
                  </li>
                );
              })}
            </ol>
          </div>
        ))
      ) : (
        <p className="paths none">On no modelled attack path. Interaction is No by §4's rule.</p>
      )}
    </div>
  );
}

function CandidateCard({ candidate, onSaved }) {
  // D57: on a card accepted from the AI the stored reason is the AI's, shown apart; the
  // box starts empty, for the reviewer's own reason if they check the card themselves.
  const accepted = candidate.ai_accepted;
  const startReason = accepted ? "" : candidate.human_reason ?? "";
  const [edits, setEdits] = useState({});
  const [reason, setReason] = useState(startReason);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState(null);

  const answers = currentAnswers(candidate, edits);
  const gap = missing(answers);
  const triggers = gap ? [] : reasonTriggers(candidate, answers);
  const needsReason = triggers.length > 0;
  const dirty = Object.keys(edits).length > 0 || reason !== startReason;
  const confirmed = !!candidate.human_confirmed;
  const canSubmit = !gap && (!needsReason || reason.trim()) && (!confirmed || dirty) && !saving;
  // Accept AI answer takes the AI's answers as they are, so it is offered only while the card
  // still shows them unchanged and no reason of your own is written.
  const canAccept = candidate.can_accept_ai && !confirmed;
  const acceptBlocked = Object.keys(edits).length > 0 || reason.trim() !== "";

  function choose(key, value) {
    setError(null);
    setEdits((prev) => {
      const next = { ...prev, [key]: value };
      // A No ends the card: clear every later criterion.
      if (value === "no") {
        const idx = CRITERIA.findIndex(([k]) => k === key);
        CRITERIA.slice(idx + 1).forEach(([k]) => (next[k] = ""));
      }
      return next;
    });
  }

  async function submit() {
    setSaving(true);
    setError(null);
    try {
      const body = Object.fromEntries(CRITERIA.map(([k]) => [k, answers[k]]));
      body.reason = reason.trim() || null;
      // D56: the suggestion this card showed. If a Generate run has changed it since the page
      // loaded, the backend refuses (409) and the cards reload, so nothing is confirmed against
      // a suggestion nobody saw (review finding A14).
      if (!candidate.blind_first) body.ai_model_seen = candidate.ai_model ?? null;
      const res = await fetch(`${API}/candidates/${candidate.asset_id}/confirm`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(body),
      });
      const data = await res.json().catch(() => ({}));
      if (res.status === 409) {
        onSaved();
        throw new Error(data.detail ?? "This card changed; check it again.");
      }
      if (!res.ok) throw new Error(data.detail ?? `Server returned ${res.status}`);
      setEdits({});
      onSaved();
    } catch (err) {
      setError(err.message);
    } finally {
      setSaving(false);
    }
  }

  async function acceptAi() {
    setSaving(true);
    setError(null);
    try {
      const res = await fetch(`${API}/candidates/${candidate.asset_id}/accept-ai`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ ai_model_seen: candidate.ai_model ?? null }),
      });
      const data = await res.json().catch(() => ({}));
      if (res.status === 409) {
        onSaved();
        throw new Error(data.detail ?? "This card changed; check it again.");
      }
      if (!res.ok) throw new Error(data.detail ?? `Server returned ${res.status}`);
      onSaved();
    } catch (err) {
      setError(err.message);
    } finally {
      setSaving(false);
    }
  }

  let status;
  if (confirmed && accepted)
    status = candidate.passes_plausibility
      ? ["Accepted from AI — on the shortlist", "chip ok"]
      : ["Accepted from AI — excluded", "chip out"];
  else if (confirmed) status = candidate.passes_plausibility ? ["Confirmed — on the shortlist", "chip ok"] : ["Confirmed — excluded", "chip out"];
  else if (candidate.blind_first) status = ["Blind card — AI answer hidden until you confirm", "chip blind"];
  else if (candidate.ai_model) status = ["AI suggestion — check each answer", "chip ai"];
  else status = ["No AI suggestion — needs your answer", "chip wait"];

  const locked = afterNo(answers);
  const src = candidate.ai_source;
  return (
    <div className={`card${candidate.blind_first ? " card-blind" : ""}`}>
      <div className="card-header">
        <div>
          <p className="asset-name">{candidate.name}</p>
          <p className="meta">
            {candidate.asset_type} · {candidate.zone} · Purdue level {candidate.purdue_level}
          </p>
        </div>
        <div className="chips">
          <span className={status[1]}>{status[0]}</span>
          {confirmed && accepted && (
            <span className="chip aiacc" title="The AI's four answers and its reasoning were accepted as they are.">
              Not checked by an expert
            </span>
          )}
        </div>
      </div>

      <AssetContext context={candidate.context} />
      {candidate.n_paths > 1 && (
        <p className="hint" title="The weakest path decides (formal-problem-definition.md §4).">
          This asset is on {candidate.n_paths} attack paths. Judge Interaction on each path, choose the lowest
          level as the answer, and name each path's level in your reason.
          {canAccept && " (The AI's reasoning below already gives each path's level.)"}
        </p>
      )}

      {!confirmed && !candidate.blind_first && !candidate.ai_model && (
        <p className="hint" title="A card scored without an AI suggestion is a direct score (route B, D26).">
          No AI suggestion for this card, so it needs your own answers and a reason.
        </p>
      )}

      <div className="criteria">
        {CRITERIA.map(([key, name, question]) => {
          const disabled = locked.has(key) || (key === "attacker_reach" && candidate.n_paths === 0);
          return (
            <label key={key} className={`criterion${disabled ? " criterion-off" : ""}`} title={question}>
              <span className="criterion-name">{name}</span>
              <select
                className="badge-select"
                value={answers[key] ?? ""}
                disabled={disabled}
                onChange={(e) => choose(key, e.target.value)}
              >
                <option value="">—</option>
                {LEVELS.map(([v, l]) => (
                  <option key={v} value={v}>{l}</option>
                ))}
              </select>
            </label>
          );
        })}
      </div>

      {/* D56: a plant's card names where its suggestion came from: the profile, the model, the time and the run. */}
      {src?.newer_run_id && (
        <p className="ai-newer">
          A newer AI answer (run {src.newer_run_id}) was not put on this card, because you had already confirmed
          it. See run {src.newer_run_id} in the run history above.
        </p>
      )}
      {!candidate.ai_hidden && candidate.ai_reasoning && (
        <div className="ai-block">
          {src?.run_id ? (
            <p className="ai-source" title={candidate.ai_model ?? undefined}>
              Suggested by {src.profile_label} · model {src.model} · {when(src.generated_at)} · run {src.run_id}
              {src.on_premises ? "" : ` · sent to ${src.host}`}
            </p>
          ) : candidate.ai_model ? (
            // A suggestion with no run record: the demo plant's, imported before AI profiles (proposal §9).
            <p className="ai-source" data-imported="yes">
              Suggested by {candidate.ai_model} (imported, before AI profiles)
            </p>
          ) : null}
          <p className="ai-label">
            AI suggestion
            {candidate.blind_first
              ? " — shown after your blind confirmation. Your first answers below are kept as given; a later change alters only the final answers"
              : ""}
          </p>
          {!!candidate.blind_first && !!candidate.blind_confirmed_at && (
            <p className="agreement">
              {CRITERIA.map(([k, n]) => {
                const ai = candidate[`ai_suggested_${k}`];
                const you = candidate[`blind_${k}`]; // your first, blind answer, fixed when first confirmed
                if (!ai && !you) return null;
                return (
                  <span key={k} className={ai === you ? "agree" : "disagree"}>
                    {n}: you {LABEL[you] ?? "—"}, AI {LABEL[ai] ?? "—"}
                  </span>
                );
              })}
            </p>
          )}
          <p className="reasoning">{candidate.ai_reasoning}</p>
        </div>
      )}

      {confirmed && accepted && (
        <div className="accepted-block">
          <p className="accepted-label">
            Accepted from the AI, not checked by an expert
            {accepted.run_id
              ? ` · ${accepted.profile_label ?? accepted.profile_id} · model ${accepted.model ?? accepted.ai_model} · run ${accepted.run_id}`
              : ` · ${accepted.ai_model}`}
            {` · accepted ${when(accepted.accepted_at)}`}
          </p>
          <p className="hint">
            This card holds the AI's four answers, and the AI's reasoning is kept as its reason. To check it yourself,
            change any answer or write your own reason below, then press Save change: the card then counts as
            confirmed by you.
          </p>
        </div>
      )}

      <label className="reason">
        <span>
          {confirmed && accepted && !dirty
            ? "Your own reason (only if you check this card yourself)"
            : (confirmed && accepted ? "Your own reason" : "Your reason") +
              (needsReason ? " (required: " + triggers.join("; ") + ")" : " (optional)")}
        </span>
        <textarea rows={2} value={reason} onChange={(e) => setReason(e.target.value)} />
      </label>

      <div className="card-footer">
        {gap && <span className="hint">Answer {gap} next.</span>}
        {error && <span className="error">{error}</span>}
        {canAccept && (
          <button
            className="btn btn-accept"
            onClick={acceptAi}
            disabled={saving || acceptBlocked}
            title={
              acceptBlocked
                ? "You changed an answer or wrote a reason, so this is your own answer now: press Confirm."
                : "Confirms this card with the AI's four answers and keeps the AI's reasoning as the reason. The card is marked: accepted from the AI, not checked by an expert."
            }
          >
            Accept AI answer
          </button>
        )}
        <button className={confirmed && !dirty ? "btn btn-confirmed" : "btn"} onClick={submit} disabled={!canSubmit}>
          {saving ? "Saving…" : confirmed ? (dirty ? "Save change" : "Confirmed") : "Confirm"}
        </button>
      </div>
    </div>
  );
}

export default function PlausibilityReview({ onNavigate }) {
  const [candidates, setCandidates] = useState(null);
  const [facts, setFacts] = useState([]);
  const [factsError, setFactsError] = useState(null);
  const [error, setError] = useState(null);

  // A reply with an error status carries the backend's own message (for example,
  // a database built before D30); only a failed request means the backend is unreachable.
  async function getJson(path) {
    let r;
    try {
      r = await fetch(`${API}${path}`);
    } catch {
      throw new Error(`Can't reach the backend at ${API}. Is \`uvicorn src.api.main:app\` running?`);
    }
    const data = await r.json().catch(() => ({}));
    if (!r.ok) throw new Error(data.detail ?? `The backend returned ${r.status}.`);
    return data;
  }

  function load() {
    getJson("/candidates").then(setCandidates).catch((e) => setError(e.message));
  }
  useEffect(load, []);
  useEffect(() => {
    getJson("/plant-facts").then(setFacts).catch((e) => setFactsError(e.message));
  }, []);

  if (error) {
    return (
      <div className="app">
        <p className="error">{error}</p>
      </div>
    );
  }
  if (!candidates) return <div className="app"><p>Loading candidates…</p></div>;

  const blind = candidates.filter((c) => c.blind_first);
  const rest = candidates.filter((c) => !c.blind_first);
  const confirmedCount = candidates.filter((c) => c.human_confirmed).length;
  const shortlisted = candidates.filter((c) => c.human_confirmed && c.passes_plausibility).length;
  const acceptedCount = candidates.filter((c) => c.human_confirmed && c.ai_accepted).length;
  const acceptOffered = acceptedCount > 0 || candidates.some((c) => c.can_accept_ai);

  return (
    <div className="app">
      <h1>Plausibility review</h1>
      <p className="subtitle">
        {confirmedCount} of {candidates.length} confirmed
        {acceptedCount > 0 && ` (${acceptedCount} accepted from AI, not checked by an expert)`} · {shortlisted} on
        the shortlist · {blind.filter((c) => c.human_confirmed).length} of {blind.length} blind cards done
      </p>
      <p className="rules" title="Level definitions and rules: formal-problem-definition.md §4 (D26). Hover over a question's name to read it in full.">
        For each asset, answer the four questions in order (the first No ends the card) and press Confirm. A
        reason is required when a card has no AI suggestion, when you change an AI answer, for any Mostly No or
        No, on a blind card, and when the asset is on several attack paths. The plant facts below and
        each card's profile describe the plant as designed; take them as given.
      </p>
      {acceptOffered && (
        <p className="rules" title="D57: one card at a time; the card is marked on this screen, in review.csv and on the Dashboard.">
          If you can't judge a card yourself, press <b>Accept AI answer</b> on it: the card is confirmed with the
          AI's four answers, the AI's reasoning is kept as the reason, and the card is marked as accepted from the
          AI, not checked by an expert.
        </p>
      )}
      <AIPanel onNavigate={onNavigate} onFinished={load} />
      {factsError && <p className="error">Could not load the plant facts: {factsError}</p>}
      {facts.length > 0 && (
        <div className="plant">
          <p className="context-label">This plant</p>
          <ul>
            {facts.map((f, i) => (
              <li key={i}>{f}</li>
            ))}
          </ul>
        </div>
      )}

      {/* D55: a plant's database has no blind cards (they are the testbed's study instrument, D26). */}
      {blind.length > 0 && <h2>Blind cards — score these first</h2>}
      {blind.map((c) => (
        <CandidateCard key={`${c.asset_id}-${c.confirmed_at ?? ""}-${c.ai_model ?? ""}`} candidate={c} onSaved={load} />
      ))}

      <h2>Review</h2>
      {rest.map((c) => (
        <CandidateCard key={`${c.asset_id}-${c.confirmed_at ?? ""}-${c.ai_model ?? ""}`} candidate={c} onSaved={load} />
      ))}
    </div>
  );
}
