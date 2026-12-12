import { useEffect, useState } from "react";
import "./App.css";
import "./AIProfiles.css";
import { call, when, whereItRuns, keyLine, COST_LABEL, CAUTION } from "./ai.js";

// The AI profiles screen (D56; docs/04-ai-suggestions-proposal.md §2, §3 and §8.1).
// A profile is a named recipe for reaching one model: the server's address, the model's
// name and the NAME of its key. The key itself stays in the environment or in the secrets
// file outside the repository; this screen can write one there (Save key) but never reads
// one back. Nothing here decides a card: the active profile only pre-fills suggestions on
// the Plausibility Review, which a person then confirms (D26).

const BLANK = {
  id: "", label: "", base_url: "", model: "", api_key_env: "", cost: "free", on_premises: null,
  structured_output: "json_schema", temperature: 0, seed: 20261211, max_tokens: 3000,
  token_param: "max_tokens", timeout_s: 120, extra_body: {}, notes: "",
};
const FORMAT_LABEL = {
  json_schema: "Exact answer shape (json_schema, best)",
  json_object: "Any JSON (json_object)",
  prompt_only: "No format control (prompt only)",
};
const FIELDS = Object.keys(BLANK);

function toForm(p) {
  const f = {};
  for (const k of FIELDS) f[k] = p[k] ?? BLANK[k];
  for (const k of ["temperature", "seed", "max_tokens", "timeout_s"]) f[k] = f[k] === null ? "" : String(f[k]);
  f.extra_body = JSON.stringify(p.extra_body ?? {}, null, 0);
  f.on_premises = p.on_premises === true ? "yes" : p.on_premises === false ? "no" : "auto";
  return f;
}

function fromForm(f) {
  let extra;
  try {
    extra = f.extra_body.trim() ? JSON.parse(f.extra_body) : {};
  } catch {
    throw new Error('Extra settings must be JSON, for example {"reasoning_effort": "medium"}.');
  }
  const num = (v) => (String(v).trim() === "" ? null : Number(v));
  return {
    ...f,
    id: f.id.trim(), label: f.label.trim(), base_url: f.base_url.trim(), model: f.model.trim(),
    api_key_env: f.api_key_env.trim(),
    on_premises: f.on_premises === "yes" ? true : f.on_premises === "no" ? false : null,
    temperature: num(f.temperature), seed: num(f.seed), max_tokens: num(f.max_tokens), timeout_s: num(f.timeout_s),
    extra_body: extra,
  };
}

function Field({ label, hint, children }) {
  return (
    <label className="aip-field">
      <span>{label}</span>
      {children}
      {hint && <small>{hint}</small>}
    </label>
  );
}

function ProfileForm({ initial, isNew, onSaved, onCancel }) {
  const [f, setF] = useState(() => toForm(initial));
  const [error, setError] = useState(null);
  const [saving, setSaving] = useState(false);
  const set = (k) => (e) => setF((prev) => ({ ...prev, [k]: e.target.value }));

  async function save() {
    setError(null);
    setSaving(true);
    try {
      const profile = fromForm(f);
      const path = isNew ? "/ai/profiles" : `/ai/profiles/${encodeURIComponent(initial.id)}`;
      await call(path, { method: isNew ? "POST" : "PUT", body: JSON.stringify({ profile }) });
      onSaved(profile.id);
    } catch (e) {
      setError(e.message);
    } finally {
      setSaving(false);
    }
  }

  return (
    <div className="card aip-form">
      <h3>{isNew ? "New profile" : `Edit ${initial.label}`}</h3>
      <div className="aip-grid">
        <Field label="Name shown on screens" hint="For example: GPT-OSS 120B on Groq (free)">
          <input value={f.label} onChange={set("label")} />
        </Field>
        <Field label="Short name" hint="Lower-case letters, digits, - and _. Each run records it.">
          <input value={f.id} onChange={set("id")} placeholder="groq-gpt-oss-120b" />
        </Field>
        <Field label="Server address" hint="An OpenAI-compatible address, for example https://api.groq.com/openai/v1, or http://127.0.0.1:11434/v1 for Ollama on this computer.">
          <input value={f.base_url} onChange={set("base_url")} placeholder="https://…/v1" />
        </Field>
        <Field label="Model name" hint="Exactly as the service names it, for example openai/gpt-oss-120b.">
          <input value={f.model} onChange={set("model")} />
        </Field>
        <Field label="Key's name" hint="Only the name, for example GROQ_API_KEY; leave empty for a local server. Never paste the key itself here: use Save key below.">
          <input value={f.api_key_env} onChange={set("api_key_env")} placeholder="GROQ_API_KEY" />
        </Field>
        <Field label="Cost" hint="Your own label, shown on screen.">
          <select value={f.cost} onChange={set("cost")}>
            <option value="free">free</option>
            <option value="paid">paid</option>
            <option value="local">local</option>
          </select>
        </Field>
        <Field label="Where it runs" hint="Decides whether a real plant's data would leave your site. On-premises counts only for a private network address; a cloud service stays off-site.">
          <select value={f.on_premises} onChange={set("on_premises")}>
            <option value="auto">Work it out from the address (this computer = on-premises)</option>
            <option value="yes">On-premises: a server inside the plant's own network</option>
            <option value="no">Off-site (a cloud service)</option>
          </select>
        </Field>
      </div>
      <details className="aip-advanced">
        <summary>Advanced settings</summary>
        <div className="aip-grid">
          <Field label="Answer format" hint="If Test says the server refuses this, choose the next one down.">
            <select value={f.structured_output} onChange={set("structured_output")}>
              {Object.entries(FORMAT_LABEL).map(([v, l]) => <option key={v} value={v}>{l}</option>)}
            </select>
          </Field>
          <Field label="Answer length (max tokens)" hint="3,000 fits a card on 12 attack paths.">
            <input type="number" value={f.max_tokens} onChange={set("max_tokens")} />
          </Field>
          <Field label="Length setting's name" hint="Groq, Cerebras and OpenAI: max_completion_tokens. Most local servers: max_tokens.">
            <select value={f.token_param} onChange={set("token_param")}>
              <option value="max_tokens">max_tokens</option>
              <option value="max_completion_tokens">max_completion_tokens</option>
            </select>
          </Field>
          <Field label="Temperature" hint="0 gives the steadiest answers. Leave empty to use the server's own.">
            <input type="number" step="0.1" value={f.temperature} onChange={set("temperature")} />
          </Field>
          <Field label="Seed" hint="Leave empty if the server does not accept one.">
            <input type="number" value={f.seed} onChange={set("seed")} />
          </Field>
          <Field label="Timeout (seconds)" hint="How long to wait for one card's answer.">
            <input type="number" value={f.timeout_s} onChange={set("timeout_s")} />
          </Field>
        </div>
        <Field label="Extra settings (JSON)" hint='Sent as they are, for example {"reasoning_effort": "medium"}.'>
          <textarea rows={2} value={f.extra_body} onChange={set("extra_body")} />
        </Field>
        <Field label="Notes">
          <textarea rows={2} value={f.notes} onChange={set("notes")} />
        </Field>
      </details>
      <div className="aip-actions">
        {error && <span className="error">{error}</span>}
        <button className="btn" onClick={onCancel} disabled={saving}>Cancel</button>
        <button className="btn btn-primary" onClick={save} disabled={saving}>{saving ? "Saving…" : "Save profile"}</button>
      </div>
    </div>
  );
}

// What a test does, said once: a small check, then one real card (the user's report of
// 12 December 2026: Make active used to check nothing, so a broken model could be made active).
const TESTING = "Testing… a small check, then one sample card from the demo plant (none of your plant's data). "
  + "A local model may take a minute or more.";

function TestResult({ result, onUse, onForce }) {
  if (!result) return null;
  if (result.running) return <p className="aip-test" data-testing="yes">{result.activating ? `${TESTING} If it works, the profile is made active.` : TESTING}</p>;
  if (result.error) return <p className="aip-test error">{result.error}</p>;
  return (
    <div className={`aip-test ${result.ok ? "aip-ok" : "aip-bad"}`} data-test-result={result.ok ? "ok" : "failed"}>
      <p className="aip-test-title">
        {result.ok
          ? "Works: the model answered a real card in a form Generate can use."
          : result.refused ? "Not made active: the test failed." : "Not working yet."}
      </p>
      <ul>
        {result.steps.map((s, i) => (
          <li key={i} className={s.ok ? "aip-ok" : s.warning ? "aip-warn" : "aip-bad"}>
            {s.ok ? "✓" : s.warning ? "!" : "✗"} {s.detail}
          </li>
        ))}
      </ul>
      {result.refused && onForce && (
        <p>
          Fix what failed and press Make active again, or{" "}
          <button className="btn aip-small" onClick={onForce}>Make active anyway</button>{" "}
          if you know the server is only down for now.
        </p>
      )}
      {result.suggest && (
        <p>
          The server refused the answer format set in this profile but accepted {FORMAT_LABEL[result.suggest]}.{" "}
          <button className="btn" onClick={() => onUse(result.suggest)}>Use that format</button>
        </p>
      )}
    </div>
  );
}

// The profile's last test, from Test or Make active, in one line.
function LastTest({ t }) {
  if (!t) return <p className="aip-lasttest aip-warn" data-last-test="none">Not tested yet. Press Test, or Make active, which tests first.</p>;
  if (!t.current)
    return <p className="aip-lasttest aip-warn" data-last-test="outdated">Settings changed since the last test ({when(t.at)}). Test again.</p>;
  if (t.ok)
    return (
      <p className="aip-lasttest aip-ok" data-last-test="ok">
        Last test passed {when(t.at)}{t.seconds_per_card != null ? `: about ${Math.max(1, Math.round(t.seconds_per_card))} s a card` : ""}.
        {t.warnings?.length ? <span className="aip-warn"> {t.warnings[0]}</span> : null}
      </p>
    );
  return <p className="aip-lasttest aip-bad" data-last-test="failed">Last test failed {when(t.at)}: {t.summary}</p>;
}

function ProfileCard({ p, active, onprem, onChanged, onTested, onEdit, onDuplicate, onKey }) {
  const [test, setTest] = useState(null);
  const [error, setError] = useState(null);
  const blocked = onprem && !p.on_premises_effective;

  async function act(fn) {
    setError(null);
    try {
      await fn();
      onChanged();
    } catch (e) {
      setError(e.message);
    }
  }
  async function runTest() {
    setTest({ running: true });
    try {
      setTest(await call(`/ai/profiles/${encodeURIComponent(p.id)}/test`, { method: "POST" }));
      onTested();
    } catch (e) {
      setTest({ error: e.message });
    }
  }
  // Make active runs the test first; a profile that fails it is refused, with its steps shown.
  async function activate(force = false) {
    setError(null);
    setTest({ running: true, activating: true });
    try {
      await call(`/ai/profiles/${encodeURIComponent(p.id)}/activate`, {
        method: "POST", body: JSON.stringify({ force }),
      });
      setTest(null);
      onChanged();
    } catch (e) {
      if (e.detail?.code === "test_failed") {
        setTest({ ...e.detail.test, refused: true });
        onTested();
      } else {
        setTest(null);
        setError(e.message);
      }
    }
  }
  async function useFormat(mode) {
    const profile = Object.fromEntries(FIELDS.map((k) => [k, p[k]]));   // the settings only
    await act(() => call(`/ai/profiles/${encodeURIComponent(p.id)}`, {
      method: "PUT", body: JSON.stringify({ profile: { ...profile, structured_output: mode } }),
    }));
    setTest(null);
  }

  return (
    <div className={`card aip-card${active ? " aip-active" : ""}`} data-profile={p.id}>
      <div className="card-header">
        <div>
          <p className="asset-name">{p.label}</p>
          <p className="meta" title={p.base_url}>
            model {p.model} · {COST_LABEL[p.cost] ?? p.cost} · {whereItRuns(p)}
          </p>
        </div>
        {active ? <span className="chip ok">Active</span> : blocked ? <span className="chip out">On-premises only</span> : null}
      </div>
      {!p.on_premises_effective && (
        <p className="aip-offsite" title="See the caution at the top of this screen before using it on a real plant.">
          Sends each card's facts off this computer, to {p.host}.
        </p>
      )}
      {p.on_premises_note && <p className="aip-bad" data-onprem-note="yes">{p.on_premises_note}</p>}
      <p className={`aip-key${p.key.needed && !p.key.found ? " aip-bad" : ""}`}>
        {keyLine(p.key)}
        {p.key.needed && !p.key.found && (
          <> <button className="btn aip-small" onClick={() => onKey(p.key.name)}>Save key</button></>
        )}
      </p>
      <LastTest t={p.last_test} />
      {p.notes && <p className="aip-notes">{p.notes}</p>}
      <div className="aip-actions">
        {error && <span className="error">{error}</span>}
        {!active && (
          <button className="btn" disabled={blocked || test?.running}
                  title={blocked ? "This computer allows on-premises models only (IDECOP_AI_ONPREM_ONLY)."
                    : "Tests the model first (a small check and one sample card); only a profile that passes is made active."}
                  onClick={() => activate(false)}>
            Make active
          </button>
        )}
        <button className="btn" onClick={runTest} disabled={blocked || test?.running}>Test</button>
        <button className="btn" onClick={() => onEdit(p)}>Edit</button>
        <button className="btn" onClick={() => onDuplicate(p)}>Duplicate</button>
        <button className="btn" onClick={() => {
          if (window.confirm(`Delete the profile "${p.label}"? Runs it already made keep their own record of it.`))
            act(() => call(`/ai/profiles/${encodeURIComponent(p.id)}`, { method: "DELETE" }));
        }}>Delete</button>
      </div>
      <TestResult result={test} onUse={useFormat} onForce={() => activate(true)} />
    </div>
  );
}

function KeyBox({ name, setName, files, onSaved }) {
  const [value, setValue] = useState("");
  const [msg, setMsg] = useState(null);
  const [error, setError] = useState(null);
  async function save() {
    setError(null);
    setMsg(null);
    try {
      const r = await call("/ai/secrets", { method: "POST", body: JSON.stringify({ name, value }) });
      setValue("");
      setMsg(`Saved ${r.saved} in ${r.file}. It is not shown again; to change it, save a new one.`
        + (r.environment_wins
          ? ` Note: ${r.saved} is also set in the environment the backend started with, which is used first;`
            + " remove it there and restart the backend for this key to be used."
          : ""));
      onSaved();
    } catch (e) {
      setError(e.message);
    }
  }
  return (
    <div className="card aip-keybox" id="save-key">
      <h3>Save key</h3>
      <p className="aip-hint">
        Paste a key once. It goes into the secrets file on this computer ({files?.secrets_file ?? "~/.idecop/secrets.env"}),
        outside the project folder, and is never shown again or sent to the browser. A key set in the
        environment before the backend starts is used first.
      </p>
      <div className="aip-keyrow">
        <input aria-label="Key's name" value={name} onChange={(e) => setName(e.target.value)} placeholder="GROQ_API_KEY" />
        <input aria-label="Key" type="password" autoComplete="off" value={value}
               onChange={(e) => setValue(e.target.value)} placeholder="paste the key" />
        <button className="btn" onClick={save} disabled={!name.trim() || !value.trim()}>Save key</button>
      </div>
      {msg && <p className="aip-ok">{msg}</p>}
      {error && <p className="error">{error}</p>}
    </div>
  );
}

export default function AIProfiles({ onNavigate }) {
  const [data, setData] = useState(null);
  const [error, setError] = useState(null);
  const [form, setForm] = useState(null); // {initial, isNew}
  const [keyName, setKeyName] = useState("");

  function load() {
    call("/ai/profiles").then((d) => { setData(d); setError(null); }).catch((e) => setError(e.message));
  }
  useEffect(load, []);
  useEffect(() => {
    if (data && !keyName) {
      const missing = data.profiles.find((p) => p.key.needed && !p.key.found);
      setKeyName(missing?.key.name ?? data.profiles.find((p) => p.key.needed)?.key.name ?? "");
    }
  }, [data, keyName]);

  if (error) return <div className="app"><p className="error">{error}</p></div>;
  if (!data) return <div className="app"><p>Loading AI profiles…</p></div>;

  function duplicate(p) {
    const ids = new Set(data.profiles.map((x) => x.id));
    let id = `${p.id}-copy`;
    for (let n = 2; ids.has(id); n++) id = `${p.id}-copy${n}`;
    setForm({ initial: { ...p, id, label: `${p.label} (copy)` }, isNew: true });
  }

  return (
    <div className="app">
      <h1>AI profiles</h1>
      <p className="subtitle">
        Which AI model suggests answers on the Plausibility Review. A suggestion only pre-fills a card; you
        check it and confirm every card yourself.
      </p>

      <details className="aip-caution" open={!data.active}>
        <summary>Before you use an AI model on a real plant's data</summary>
        <p>
          When you press Generate, each card's facts go to the model the active profile names: asset names and
          types, zones, connections, every attack path through the asset, and the plant facts. Together these are
          a map of the plant for an attacker. Testing on example plants (whose name starts with example-) needs no
          care. A real plant does.
        </p>
        <ol>
          {CAUTION.map(([lead, rest]) => (
            <li key={lead}><strong>{lead}</strong> {rest}</li>
          ))}
        </ol>
      </details>

      {data.onprem_only && (
        <p className="aip-onprem">
          This computer allows on-premises models only (IDECOP_AI_ONPREM_ONLY is set), so off-site profiles
          cannot be made active, tested or used.
        </p>
      )}

      <div className="aip-top">
        <p>
          {data.active
            ? <>Active: <strong>{data.profiles.find((p) => p.id === data.active)?.label}</strong></>
            : "No profile is active yet: choose one with Make active."}
        </p>
        <div className="aip-actions">
          <button className="btn" onClick={() => setForm({ initial: BLANK, isNew: true })}>Add profile</button>
          {onNavigate && <button className="btn" onClick={() => onNavigate("review")}>Open Plausibility Review</button>}
        </div>
      </div>

      {form && (
        <ProfileForm key={`${form.initial.id}-${form.isNew}`} initial={form.initial} isNew={form.isNew}
                     onCancel={() => setForm(null)} onSaved={() => { setForm(null); load(); }} />
      )}

      {data.profiles.length === 0 && <p className="aip-hint">No profiles. Add one to use AI suggestions.</p>}
      {data.profiles.map((p) => (
        // A new test result keeps the card (and the steps it shows); a change of settings starts it afresh.
        <ProfileCard key={`${p.id}-${JSON.stringify({ ...p, last_test: null })}`} p={p} active={p.id === data.active}
                     onprem={data.onprem_only} onChanged={load} onTested={load}
                     onEdit={(x) => setForm({ initial: x, isNew: false })} onDuplicate={duplicate}
                     onKey={(name) => { setKeyName(name); document.getElementById("save-key")?.scrollIntoView(); }} />
      ))}

      <KeyBox name={keyName} setName={setKeyName} files={data} onSaved={load} />

      <p className="aip-files" title="Both files are on this computer; neither is committed to the repository.">
        Profiles are kept in {data.profiles_file}; keys in {data.secrets_file}.
      </p>
    </div>
  );
}
