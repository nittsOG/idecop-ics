import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import PlantGraph from "./PlantGraph.jsx";
import PlantFiles from "./PlantFiles.jsx";
import "./PlantInput.css";
import Problem from "./Problem.jsx";
import { UNREACHABLE, TESTBED_LABEL, TESTBED_TIP, LOAD_TIP } from "./messages.js";

// The Plant input screen (D55; docs/04-plant-data-input.md §12). It edits a
// plant's workbook, the same CSV sheets that scripts/plant_import.py reads, and
// nothing else: only the fields the model reads (§3), so the project stays an
// optimiser, not an inventory or a visualisation tool (01-original-brief.md §4).
// Every change is checked by the API with the importer's own checks (§5).
const API = "http://127.0.0.1:8000";
const KINDS = ["external", "dmz", "supervisory", "control", "other"];
const TYPES = ["Firewall", "Jump host", "Historian", "Engineering workstation", "HMI", "PLC", "RTU", "Switch", "Other"];
const FR = ["FR1", "FR2", "FR3", "FR4", "FR5", "FR6", "FR7"];
const SHEETS = ["zones", "conduits", "assets", "connections", "plant_facts", "asset_profiles", "paths"];
const TABS = [["map", "Map"], ["facts", "Plant facts"], ["profiles", "Asset profiles"], ["paths", "Attack paths"],
  ["files", "Files"]];

async function call(path, options = {}) {
  const res = await fetch(`${API}${path}`, {
    headers: { "Content-Type": "application/json" }, ...options,
  });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) {
    const d = data.detail;
    const msg = typeof d === "string" ? d : d?.message ?? `The backend returned ${res.status}.`;
    const err = new Error(msg);
    err.issues = d?.issues;
    throw err;
  }
  return data;
}

const blankSheets = () => ({ zones: [], conduits: [], assets: [], connections: [], plant_facts: [] });
const clone = (o) => JSON.parse(JSON.stringify(o));
const yes = (v) => ["yes", "y", "true", "1"].includes(String(v ?? "").toLowerCase());
const count = (n, one, many = one + "s") => `${n} ${n === 1 ? one : many}`;
// What each kind of default in the build report is, in plain words (checks.py, §6).
const DEFAULT_KINDS = { "SL-T": "zone security targets", "process share": "process shares", "Purdue level": "Purdue levels" };
const andList = (xs) => (xs.length < 2 ? xs.join("") : `${xs.slice(0, -1).join(", ")} and ${xs[xs.length - 1]}`);

function Field({ label, children }) {
  return <label className="pi-field"><span>{label}</span>{children}</label>;
}

function Text({ value, onChange, disabled, placeholder, area }) {
  const Tag = area ? "textarea" : "input";
  return <Tag value={value ?? ""} placeholder={placeholder} disabled={disabled} rows={area ? 3 : undefined}
              onChange={(e) => onChange(e.target.value === "" ? null : e.target.value)} />;
}

// A value the sheet holds but the list does not (an imported "plc", a deleted zone) is shown as
// it is, marked, so the drop-down never seems to hold its first option (review finding F16).
function Select({ value, options, onChange, disabled, blank }) {
  const empty = value === null || value === undefined || value === "";
  const stray = !empty && !options.includes(value);
  return (
    <select value={value ?? ""} disabled={disabled} onChange={(e) => onChange(e.target.value || null)}>
      {(blank !== undefined || empty) && <option value="">{blank ?? "choose…"}</option>}
      {stray && <option value={value}>{value} (not in the list)</option>}
      {options.map((o) => <option key={o} value={o}>{o}</option>)}
    </select>
  );
}

// A name is changed when the field is left or Enter is pressed, not on every keystroke, and
// only to a name no other row has: renaming on each keystroke merged two zones whenever the
// text passed through a name in use (review finding F1). Its key includes the name, so a new
// name (or another row) starts a fresh field.
function NameField({ value, taken, onRename, disabled }) {
  const [draft, setDraft] = useState(value ?? "");
  const [note, setNote] = useState(null);
  function commit() {
    const v = draft.trim();
    if (v === (value ?? "")) { setNote(null); return; }
    if (!v) { setDraft(value ?? ""); setNote("A name is required."); return; }
    if (taken(v)) { setDraft(value ?? ""); setNote(`${v} is in use already.`); return; }
    setNote(null);
    onRename(v);
  }
  return (
    <>
      <input value={draft} disabled={disabled} onChange={(e) => setDraft(e.target.value)} onBlur={commit}
             onKeyDown={(e) => { if (e.key === "Enter") e.currentTarget.blur(); }} />
      {note && <span className="pi-warn">{note}</span>}
    </>
  );
}

export default function PlantInput({ onNavigate, onDatabase }) {
  const [plants, setPlants] = useState([]);
  const [database, setDatabase] = useState(null);
  const [name, setName] = useState(null);
  const [sheets, setSheets] = useState(null);
  const [readOnly, setReadOnly] = useState(false);
  const [dirty, setDirty] = useState(false);
  const [check, setCheck] = useState(null);
  const [selected, setSelected] = useState(null);
  const [connect, setConnect] = useState({ on: false, from: null });
  const [tab, setTab] = useState("map");
  const [message, setMessage] = useState(null);
  const [error, setError] = useState(null);
  const [busy, setBusy] = useState(false);
  const [build, setBuild] = useState(null);
  const [exported, setExported] = useState(null);
  const [maxPaths, setMaxPaths] = useState(30);
  const checkTimer = useRef(null);

  const refreshPlants = useCallback(async () => {
    const data = await call("/plants");
    setPlants(data.plants);
    setDatabase(data.database);
    onDatabase?.(data.database);
    return data.plants;
  }, [onDatabase]);

  useEffect(() => {
    refreshPlants().catch((e) => setError(`${UNREACHABLE}: ${e.message}`));
  }, [refreshPlants]);

  const runCheck = useCallback(async (plant, s) => {
    try {
      setCheck(await call(`/plants/${plant}/check`, { method: "POST", body: JSON.stringify({ sheets: s }) }));
    } catch (e) {
      setError(e.message);
    }
  }, []);

  // Opening another plant reloads its sheets from disk, so unsaved edits would be lost
  // (review finding F6).
  function keepEdits() {
    return dirty && !window.confirm(`${name} has unsaved changes, which will be lost. Continue?`);
  }

  async function openPlant(p) {
    setError(null); setMessage(null); setBuild(null); setExported(null); setSelected(null);
    setConnect({ on: false, from: null });
    const data = await call(`/plants/${p}`);
    const s = { ...blankSheets(), ...data.sheets };
    setName(p); setSheets(s); setReadOnly(data.read_only); setDirty(false);
    runCheck(p, data.sheets);
  }

  // Every change: update the sheets, mark unsaved, and re-check after a pause.
  function change(fn) {
    if (readOnly) return;
    const next = clone(sheets);
    fn(next);
    setSheets(next);
    setDirty(true);
    setBuild(null);
    clearTimeout(checkTimer.current);
    checkTimer.current = setTimeout(() => runCheck(name, next), 350);
  }

  async function save() {
    setBusy(true); setError(null);
    try {
      const res = await call(`/plants/${name}`, { method: "PUT", body: JSON.stringify({ sheets }) });
      setCheck(res); setDirty(false); setMessage("Saved to data/plants/" + name + "/.");
      refreshPlants();
    } catch (e) { setError(e.message); } finally { setBusy(false); }
  }

  async function newPlant(from) {
    // Copy copies the saved sheets, so the open plant's edits are saved first; New plant
    // leaves the open plant, so its edits are confirmed first (review finding F6).
    if (from !== name && keepEdits()) return;
    const to = window.prompt(`Name of the new plant (letters, digits and hyphens), copied from ${from}:`);
    if (!to) return;
    try {
      if (from === name && dirty) {
        const res = await call(`/plants/${name}`, { method: "PUT", body: JSON.stringify({ sheets }) });
        setCheck(res); setDirty(false);
      }
      await call(`/plants/${from}/copy?to=${encodeURIComponent(to)}`, { method: "POST" });
      await refreshPlants();
      await openPlant(to);
      setMessage(`New plant ${to}, copied from ${from}.`);
    } catch (e) { setError(e.message); }
  }

  async function doBuild() {
    setBusy(true); setError(null); setBuild(null);
    try {
      if (dirty) {
        const res = await call(`/plants/${name}`, { method: "PUT", body: JSON.stringify({ sheets }) });
        setCheck(res); setDirty(false);
      }
      const res = await call(`/plants/${name}/build`, { method: "POST" });
      setBuild(res);
      await refreshPlants();
    } catch (e) {
      setError(e.message);
      // The refusal's issues go into the Checks list, which may have been at the map stage
      // (review finding F5).
      if (e.issues) {
        setCheck({ ok: false, stage: "build", issues: e.issues,
                   errors: e.issues.filter((i) => i.level === "error").length,
                   warnings: e.issues.filter((i) => i.level === "warning").length });
      }
    } finally { setBusy(false); }
  }

  async function switchDatabase(plant) {
    try {
      const d = await call("/database", { method: "POST", body: JSON.stringify({ plant }) });
      setDatabase(d);
      onDatabase?.(d);
      setMessage(plant ? `${plant} is loaded: the Dashboard, the Sensitivity Sweep and the Plausibility Review now show its data.`
                       : `The ${TESTBED_LABEL} is loaded again in every screen.`);
    } catch (e) { setError(e.message); }
  }

  async function draft(what) {
    setBusy(true); setError(null);
    try {
      const d = await call(`/plants/${name}/draft?max_paths=${maxPaths}`, { method: "POST", body: JSON.stringify({ sheets }) });
      if (!d.ok) { setError("Fix the errors in the Checks list first: drafts need a map with no errors."); return; }
      if (what === "paths") {
        if (sheets.paths?.length && !window.confirm("Replace the current paths with generated ones?")) return;
        change((s) => { s.paths = d.paths.map((r) => { const c = { ...r }; delete c.route; return c; }); });
        setMessage(`Generated ${count(new Set(d.paths.map((r) => r.path)).size, "attack path")} (${d.report.paths.how}). `
                   + "Look through them before you build.");
      } else {
        change((s) => {
          const have = new Map((s.asset_profiles ?? []).map((r) => [r.name, r]));
          s.asset_profiles = d.asset_profiles.map((dr) => {
            const h = have.get(dr.name);
            return h && (h.role || h.runs || h.routine_activity) ? h : dr;
          });
        });
        setMessage("Sample descriptions were filled in for the assets that had none. They describe the demo plant's "
                   + "(testbed's) equipment, so rewrite them for this plant." + (d.report.profiles.length ? " " + d.report.profiles.join(" ") : ""));
      }
    } catch (e) { setError(e.message); } finally { setBusy(false); }
  }

  async function importFiles(files) {
    if (keepEdits()) return;
    const payload = {};
    for (const f of files) {
      const sheet = f.name.replace(/\.csv$/i, "");
      if (SHEETS.includes(sheet)) payload[sheet] = await f.text();
    }
    if (!Object.keys(payload).length) { setError(`Choose CSV files named after the sheets (${SHEETS.map((x) => x + ".csv").join(", ")}).`); return; }
    try {
      await call(`/plants/${name}/import`, { method: "POST", body: JSON.stringify({ sheets: payload }) });
      await openPlant(name);
      setMessage(`Imported ${Object.keys(payload).join(", ")}.`);
    } catch (e) { setError(e.message); }
  }

  async function doExport() {
    try {
      if (dirty) await save();
      const d = await call(`/plants/${name}/export`);
      setExported(Object.entries(d.sheets).map(([sheet, text]) => ({
        sheet, url: URL.createObjectURL(new Blob([text], { type: "text/csv;charset=utf-8" })),
      })));
    } catch (e) { setError(e.message); }
  }

  // ---- what the graph shows
  const issues = useMemo(() => check?.issues ?? [], [check]);
  const marks = useMemo(() => {
    const m = {};
    for (const i of issues) {
      const key = i.ref.asset ? `asset:${i.ref.asset}` : i.ref.connection ? `connection:${i.ref.connection[0] === "Outside" ? "Attacker" : i.ref.connection[0]}→${i.ref.connection[1]}`
        : i.ref.zone ? `zone:${i.ref.zone}` : null;
      if (key && m[key] !== "error") m[key] = i.level;
    }
    return m;
  }, [issues]);

  if (error && !plants.length) return <div className="pi"><p className="error">{error}</p></div>;

  const external = sheets?.zones.find((z) => z.kind === "external")?.zone;
  const graphAssets = sheets ? [
    // The importer always adds the Attacker node, so it is drawn once there is an external zone:
    // a new plant needs it to draw its first connection from Outside (review finding F4).
    ...(external ? [{ name: "Attacker", zone: external, type: "Attacker" }] : []),
    ...sheets.assets.map((a) => ({ name: a.name, zone: a.zone, type: a.type })),
  ] : [];
  const graphEdges = sheets ? sheets.connections.map((c) => ({ from: c.from === "Outside" ? "Attacker" : c.from, to: c.to, outside: yes(c.outside) })) : [];
  const assetNames = sheets ? sheets.assets.map((a) => a.name) : [];

  function clickNode(n) {
    if (connect.on && !readOnly) {
      const from = n === "Attacker" ? "Outside" : n;
      if (!connect.from) { setConnect({ on: true, from }); return; }
      if (n === "Attacker") { setError("Outside can only be the start of a connection."); return; }
      if (connect.from === n) { setConnect({ on: true, from: null }); return; }
      const exists = sheets.connections.findIndex((c) => c.from === connect.from && c.to === n);
      if (exists >= 0) { setSelected({ kind: "connection", key: exists }); setConnect({ on: true, from: null }); return; }
      change((s) => s.connections.push({ from: connect.from, to: n, protocol: null, outside: null, weight: null }));
      setSelected({ kind: "connection", key: sheets.connections.length });
      setConnect({ on: true, from: null });
      return;
    }
    if (n === "Attacker") { setSelected({ kind: "outside", key: "Outside" }); return; }
    setSelected({ kind: "asset", key: n });
  }

  // ---- edits that keep the sheets consistent
  function renameAsset(oldName, newName) {
    change((s) => {
      for (const a of s.assets) if (a.name === oldName) a.name = newName;
      for (const c of s.connections) { if (c.from === oldName) c.from = newName; if (c.to === oldName) c.to = newName; }
      for (const p of s.asset_profiles ?? []) if (p.name === oldName) p.name = newName;
      for (const p of s.paths ?? []) { if (p.asset === oldName) p.asset = newName; if (p.target === oldName) p.target = newName; }
    });
    setSelected({ kind: "asset", key: newName });
  }

  function deleteAsset(n) {
    const inPaths = (sheets.paths ?? []).some((p) => p.asset === n || p.target === n);
    if (!window.confirm(`Delete ${n}, its connections and its profile?` + (inPaths ? " It is on an attack path, which the checks will then flag." : ""))) return;
    change((s) => {
      s.assets = s.assets.filter((a) => a.name !== n);
      s.connections = s.connections.filter((c) => c.from !== n && c.to !== n);
      if (s.asset_profiles) s.asset_profiles = s.asset_profiles.filter((p) => p.name !== n);
    });
    setSelected(null);
  }

  function renameZone(idx, newName) {
    const oldName = sheets.zones[idx].zone;
    change((s) => {
      s.zones[idx].zone = newName;
      for (const a of s.assets) if (a.zone === oldName) a.zone = newName;
      for (const c of s.conduits) { if (c.zone_a === oldName) c.zone_a = newName; if (c.zone_b === oldName) c.zone_b = newName; }
    });
    setSelected({ kind: "zone", key: newName });
  }

  function addAsset(zone) {
    let i = sheets.assets.length + 1, n = `Asset-${i}`;
    while (assetNames.includes(n)) n = `Asset-${++i}`;
    change((s) => s.assets.push({ name: n, type: "Other", zone, purdue_level: null, label: null, process_share: null, detectability: null, is_physical: null }));
    setSelected({ kind: "asset", key: n });
  }

  function addZone() {
    let i = sheets.zones.length + 1, n = `Zone-${i}`;
    while (sheets.zones.some((z) => z.zone === n)) n = `Zone-${++i}`;
    change((s) => s.zones.push({ zone: n, kind: "other", purdue_level: "—" }));
    setSelected({ kind: "zone", key: n });
  }

  const missingConduits = [];
  for (const i of issues) {
    const mc = i.ref.missing_conduit;
    if (mc && !missingConduits.some((x) => x[0] === mc[0] && x[1] === mc[1])) missingConduits.push(mc);
  }

  // ---- the side panel
  function panel() {
    if (!selected) {
      return (
        <>
          <p className="pi-hint">Click an asset, an arrow or a zone band to edit it. Turn on Connect, then click two assets
            to add a connection (click the Attacker node first for a connection from Outside).</p>
          {missingConduits.length > 0 && (
            <div className="pi-box">
              <strong>Missing conduits</strong>
              {missingConduits.map(([a, b]) => (
                <div key={a + b} className="pi-row">
                  <span>{a} – {b}</span>
                  <button className="btn" disabled={readOnly} onClick={() => change((s) => s.conduits.push({ zone_a: a, zone_b: b, description: null }))}>Add</button>
                </div>
              ))}
            </div>
          )}
          <div className="pi-box">
            <strong>Conduits</strong>
            {sheets.conduits.map((c, i) => (
              <div key={i} className="pi-row">
                <span>{c.zone_a} – {c.zone_b}</span>
                <button className="btn" disabled={readOnly} onClick={() => change((s) => s.conduits.splice(i, 1))}>Delete</button>
              </div>
            ))}
            {!sheets.conduits.length && <p className="pi-hint">None yet.</p>}
          </div>
        </>
      );
    }
    if (selected.kind === "outside") {
      return <p className="pi-hint">The Attacker node stands for Outside: the office network and the internet. The importer adds it. Draw a
        connection from it to each perimeter firewall.</p>;
    }
    if (selected.kind === "zone") {
      const idx = sheets.zones.findIndex((z) => z.zone === selected.key);
      const z = sheets.zones[idx];
      if (!z) return null;
      const set = (k) => (v) => change((s) => { s.zones[idx][k] = v; });
      const used = sheets.assets.some((a) => a.zone === z.zone);
      return (
        <div className="pi-form">
          <h3>Zone</h3>
          <Field label="Name"><NameField key={`zone-${idx}-${z.zone}`} value={z.zone} disabled={readOnly}
                 taken={(v) => sheets.zones.some((x, j) => j !== idx && x.zone === v)} onRename={(v) => renameZone(idx, v)} /></Field>
          <Field label="Kind"><Select value={z.kind} options={KINDS} disabled={readOnly} onChange={set("kind")} /></Field>
          <Field label="Purdue level"><Text value={z.purdue_level} disabled={readOnly} onChange={set("purdue_level")} /></Field>
          <p className="pi-hint">SL-T, FR1–FR7 (1–4): leave all blank to use the demo plant's (testbed's) values for this kind of zone.</p>
          <div className="pi-fr">
            {FR.map((f) => (
              <Field key={f} label={f}><Text value={z[f]} disabled={readOnly} onChange={set(f)} /></Field>
            ))}
          </div>
          <div className="pi-actions">
            {z.kind !== "external" && <button className="btn" disabled={readOnly} onClick={() => addAsset(z.zone)}>Add asset here</button>}
            <button className="btn" disabled={readOnly || used} title={used ? "Move or delete its assets first" : ""}
                    onClick={() => {
                      // Its conduits go with it, or they would fail the checks (review finding F15).
                      change((s) => {
                        s.zones.splice(idx, 1);
                        s.conduits = s.conduits.filter((c) => c.zone_a !== z.zone && c.zone_b !== z.zone);
                      });
                      setSelected(null);
                    }}>Delete zone</button>
          </div>
        </div>
      );
    }
    if (selected.kind === "asset") {
      const idx = sheets.assets.findIndex((a) => a.name === selected.key);
      const a = sheets.assets[idx];
      if (!a) return null;
      const set = (k) => (v) => change((s) => { s.assets[idx][k] = v; });
      return (
        <div className="pi-form">
          <h3>Asset</h3>
          <Field label="Name"><NameField key={`asset-${idx}-${a.name}`} value={a.name} disabled={readOnly}
                 taken={(v) => v === "Attacker" || v === "Outside" || assetNames.some((x, j) => j !== idx && x === v)}
                 onRename={(v) => renameAsset(a.name, v)} /></Field>
          <Field label="Type"><Select value={a.type} options={TYPES} disabled={readOnly} onChange={set("type")} /></Field>
          <Field label="Zone"><Select value={a.zone} options={sheets.zones.filter((z) => z.kind !== "external").map((z) => z.zone)}
                 disabled={readOnly} onChange={set("zone")} /></Field>
          <Field label="Purdue level"><Text value={a.purdue_level} placeholder="the zone's" disabled={readOnly} onChange={set("purdue_level")} /></Field>
          <Field label="Plant's own type name"><Text value={a.label} placeholder="optional, e.g. Safety PLC" disabled={readOnly} onChange={set("label")} /></Field>
          <Field label="Process share"><Text value={a.process_share} placeholder="controllers: e.g. 1/3" disabled={readOnly} onChange={set("process_share")} /></Field>
          <Field label="Detectability"><Text value={a.detectability} placeholder="blank: by the rubric's rule" disabled={readOnly} onChange={set("detectability")} /></Field>
          <div className="pi-actions">
            <button className="btn" disabled={readOnly} onClick={() => deleteAsset(a.name)}>Delete asset</button>
          </div>
        </div>
      );
    }
    if (selected.kind === "connection") {
      const c = sheets.connections[selected.key];
      if (!c) return null;
      const set = (k) => (v) => change((s) => { s.connections[selected.key][k] = v; });
      return (
        <div className="pi-form">
          <h3>Connection</h3>
          <Field label="From"><Select value={c.from} options={["Outside", ...assetNames]} disabled={readOnly} onChange={set("from")} /></Field>
          <Field label="To"><Select value={c.to} options={assetNames} disabled={readOnly} onChange={set("to")} /></Field>
          <Field label="Protocol"><Text value={c.protocol} placeholder="e.g. Modbus" disabled={readOnly} onChange={set("protocol")} /></Field>
          <label className="pi-check">
            <input type="checkbox" checked={yes(c.outside)} disabled={readOnly}
                   onChange={(e) => set("outside")(e.target.checked ? "yes" : null)} />
            A perimeter-firewall rule lets outside connections reach this asset directly (past the DMZ)
          </label>
          <div className="pi-actions">
            <button className="btn" disabled={readOnly}
                    onClick={() => { change((s) => { s.connections.splice(selected.key, 1); }); setSelected(null); }}>Delete connection</button>
          </div>
        </div>
      );
    }
    return null;
  }

  // ---- the tables
  function factsTab() {
    return (
      <div className="pi-table">
        <p className="pi-hint">One fact per row, stating how the plant is: who works when, whether it scans its own network,
          remote access, scheduled jobs, and anything else an attacker's traffic would have to blend in with.</p>
        {sheets.plant_facts.map((f, i) => (
          <div key={i} className="pi-row pi-row-wide">
            <Text area value={f.fact} disabled={readOnly} onChange={(v) => change((s) => { s.plant_facts[i].fact = v; })} />
            <button className="btn" disabled={readOnly} onClick={() => change((s) => s.plant_facts.splice(i, 1))}>Delete</button>
          </div>
        ))}
        <button className="btn" disabled={readOnly} onClick={() => change((s) => s.plant_facts.push({ fact: null }))}>Add fact</button>
      </div>
    );
  }

  function profilesTab() {
    const rows = sheets.asset_profiles ?? [];
    const byName = new Map(rows.map((r, i) => [r.name, i]));
    return (
      <div className="pi-table">
        <div className="pi-actions">
          <button className="btn" disabled={readOnly || busy} onClick={() => draft("profiles")}>Draft empty profiles</button>
        </div>
        {sheets.assets.map((a) => {
          const i = byName.get(a.name);
          const r = i !== undefined ? rows[i] : { name: a.name };
          const set = (k) => (v) => change((s) => {
            s.asset_profiles = s.asset_profiles ?? [];
            let j = s.asset_profiles.findIndex((x) => x.name === a.name);
            if (j < 0) { s.asset_profiles.push({ name: a.name, role: null, runs: null, routine_activity: null }); j = s.asset_profiles.length - 1; }
            s.asset_profiles[j][k] = v;
          });
          return (
            <div key={a.name} className="pi-profile">
              <strong>{a.name}</strong> <span className="pi-hint">{a.type}</span>
              <Field label="Role in the plant"><Text area value={r.role} disabled={readOnly} onChange={set("role")} /></Field>
              <Field label="What it runs"><Text area value={r.runs} disabled={readOnly} onChange={set("runs")} /></Field>
              <Field label="Routine activity that reaches it"><Text area value={r.routine_activity} disabled={readOnly} onChange={set("routine_activity")} /></Field>
            </div>
          );
        })}
      </div>
    );
  }

  function pathsTab() {
    const rows = sheets.paths ?? [];
    const order = [];
    for (const r of rows) if (!order.includes(r.path)) order.push(r.path);
    const setRow = (i, k) => (v) => change((s) => { s.paths[i][k] = v; });
    const setPath = (p, k) => (v) => change((s) => { for (const r of s.paths) if (r.path === p) r[k] = v; });
    return (
      <div className="pi-table">
        <div className="pi-actions">
          <label>Most paths <input type="number" min="1" max="500" value={maxPaths} onChange={(e) => setMaxPaths(Number(e.target.value) || 30)} /></label>
          <button className="btn" disabled={readOnly || busy} onClick={() => draft("paths")}>Generate paths</button>
          <button className="btn" disabled={readOnly} onClick={() => change((s) => {
            s.paths = s.paths ?? [];
            let k = order.length + 1; while (order.includes(`A${k}`)) k++;
            s.paths.push({ path: `A${k}`, description: null, target: null, step: "1", asset: null, tactic: null, technique_id: null, technique_name: null });
          })}>Add path</button>
        </div>
        {order.map((p) => {
          const steps = rows.map((r, i) => [r, i]).filter(([r]) => r.path === p);
          const first = steps[0][0];
          return (
            <div key={p} className="pi-path">
              <div className="pi-row">
                <strong>{p}</strong>
                <Text value={first.description} placeholder="description" disabled={readOnly} onChange={setPath(p, "description")} />
                <Select value={first.target} options={[...new Set(steps.map(([r]) => r.asset).filter(Boolean))]} blank="target…"
                        disabled={readOnly} onChange={setPath(p, "target")} />
                <button className="btn" disabled={readOnly} onClick={() => change((s) => { s.paths = s.paths.filter((r) => r.path !== p); })}>Delete path</button>
              </div>
              <table>
                <thead><tr><th>Step</th><th>Asset</th><th>Tactic</th><th>Technique ID</th><th>Technique</th><th /></tr></thead>
                <tbody>
                  {steps.map(([r, i]) => (
                    <tr key={i}>
                      <td><Text value={r.step} disabled={readOnly} onChange={setRow(i, "step")} /></td>
                      <td><Select value={r.asset} options={assetNames} blank="asset…" disabled={readOnly} onChange={setRow(i, "asset")} /></td>
                      <td><Text value={r.tactic} disabled={readOnly} onChange={setRow(i, "tactic")} /></td>
                      <td><Text value={r.technique_id} disabled={readOnly} onChange={setRow(i, "technique_id")} /></td>
                      <td><Text value={r.technique_name} disabled={readOnly} onChange={setRow(i, "technique_name")} /></td>
                      <td><button className="btn" disabled={readOnly} onClick={() => change((s) => s.paths.splice(i, 1))}>×</button></td>
                    </tr>
                  ))}
                </tbody>
              </table>
              <button className="btn" disabled={readOnly} onClick={() => change((s) => {
                const n = Math.max(...steps.map(([r]) => Number(r.step) || 0)) + 1;
                s.paths.push({ ...first, step: String(n), asset: null, tactic: null, technique_id: null, technique_name: null });
              })}>Add step</button>
            </div>
          );
        })}
        {!order.length && <p className="pi-hint">No paths yet. Generate them from the incident catalogue, or add your own.</p>}
      </div>
    );
  }

  // The build's result in plain words (user, 11 December 2026). The file path and the report's
  // terms stay in tooltips; build-report.json keeps every detail.
  function buildPanel() {
    const r = build.report;
    const c = r.counts;
    const kinds = [...new Set(r.defaults.map((d) => DEFAULT_KINDS[d.what] ?? d.what))];
    const carried = r.review_carried;
    const drafted = r.profiles_as_drafted ?? [];
    const active = database && !database.testbed && database.plant === name;
    return (
      <div className="pi-box pi-build">
        <strong title={build.db}>{name} is built</strong> <span className="pi-hint">(data/plants/{name}/plant.db)</span>
        <p>It has {count(c.assets, "asset")}, {count(c.connections, "connection")} and {count(c.paths, "attack path")}.
          {" "}{c.candidates} of the assets are possible decoy locations, to be confirmed in the Plausibility Review.</p>
        {r.defaults.length > 0 && (
          <p className="pi-hint" title="build-report.json, next to the plant's sheets, lists each value and the rule that gave it (docs/04-plant-data-input.md §6).">
            {count(r.defaults.length, "blank field")} {r.defaults.length === 1 ? "was" : "were"} filled with standard
            values: {andList(kinds)}.</p>
        )}
        {carried && carried.kept.length + carried.reopened.length > 0 && (
          <p title="A card is kept when none of its asset's facts changed (D30's context hash).">
            Plausibility Review answers from the last build were kept for {count(carried.kept.length, "asset")}.
            {carried.reopened.length > 0 && ` ${count(carried.reopened.length, "asset")} changed, so ${carried.reopened.length === 1 ? "its card is" : "their cards are"} open again.`}
          </p>
        )}
        {drafted.length > 0 && (
          <p className="pi-warn" title={`Still the sample text: ${drafted.join(", ")} (build-report.json, profiles_as_drafted; §4.8).`}>
            {count(drafted.length, "asset description")} {drafted.length === 1 ? "is" : "are"} still the tool's sample
            text, written for the demo plant (testbed). For a real plant, rewrite them on the Asset profiles tab before the review.</p>
        )}
        {active ? (
          <p className="pi-next">
            Next: open the Plausibility Review and confirm which assets would make believable decoy locations. The
            Dashboard can run once at least one is confirmed.{" "}
            <button className="btn" onClick={() => onNavigate?.("review")}>Open Plausibility Review</button>
          </p>
        ) : (
          <p className="pi-next">
            Next: load this plant, then confirm its decoy locations in the Plausibility Review.{" "}
            <button className="btn" title={LOAD_TIP} onClick={() => switchDatabase(name)}>Load this plant</button>
          </p>
        )}
      </div>
    );
  }

  return (
    <div className="pi">
      <div className="toolbar pi-toolbar">
        <select value={name ?? ""} onChange={(e) => e.target.value && !keepEdits() && openPlant(e.target.value)} aria-label="Plant">
          <option value="">Choose a plant…</option>
          {plants.map((p) => <option key={p.name} value={p.name}>{p.name}{p.name.toLowerCase() === "testbed" ? " — the demo plant" : ""}{p.read_only ? " (read-only)" : ""}</option>)}
        </select>
        <button className="btn" onClick={() => newPlant("template")}>New plant</button>
        {name && <button className="btn" onClick={() => newPlant(name)}>Copy</button>}
        {name && !readOnly && (
          <>
            <button className="btn" onClick={save} disabled={busy || !dirty}>{dirty ? "Save" : "Saved"}</button>
            <label className="btn pi-file">Import CSV
              <input type="file" accept=".csv" multiple hidden
                     onChange={(e) => { const f = [...e.target.files]; e.target.value = ""; importFiles(f); }} />
            </label>
          </>
        )}
        {name && <button className="btn" onClick={doExport}>Export CSV</button>}
        {name && !readOnly && <button className="btn btn-run" onClick={doBuild} disabled={busy || (check && !check.ok)}>Build</button>}
      </div>

      {database && (
        <p className="pi-db">
          Loaded in every screen: <strong title={database.testbed ? TESTBED_TIP : undefined}>{database.testbed ? TESTBED_LABEL : database.plant ?? database.path}</strong>
          {!database.testbed && <button className="btn pi-small" title={TESTBED_TIP} onClick={() => switchDatabase(null)}>Load {TESTBED_LABEL}</button>}
        </p>
      )}
      {message && <p className="pi-message">{message}</p>}
      {error && <Problem message={error} onNavigate={onNavigate} />}
      {exported && (
        <p className="pi-message">Download: {exported.map((x) => (
          <a key={x.sheet} href={x.url} download={`${x.sheet}.csv`}>{x.sheet}.csv </a>
        ))}</p>
      )}
      {build && buildPanel()}

      {!sheets ? (
        <p className="pi-hint">Choose a plant, or start a new one from the template. The <span title={TESTBED_TIP}>testbed, the built-in demo plant,</span> is read-only here: copy it to try changes.</p>
      ) : (
        <>
          <div className="toolbar">
            {TABS.map(([k, label]) => (
              <button key={k} className={tab === k ? "btn btn-active" : "btn"} onClick={() => setTab(k)}>{label}</button>
            ))}
            {readOnly && <span className="pi-hint">Read-only: use Copy to edit.</span>}
          </div>
          {tab === "map" && (
            <div className="pi-grid">
              <div className="panel">
                <div className="toolbar">
                  <button className="btn" disabled={readOnly} onClick={addZone}>Add zone</button>
                  <button className="btn" disabled={readOnly || !sheets.zones.some((z) => z.kind !== "external")}
                          onClick={() => addAsset(selected?.kind === "zone" && sheets.zones.find((z) => z.zone === selected.key)?.kind !== "external"
                            ? selected.key : sheets.zones.find((z) => z.kind !== "external").zone)}>Add asset</button>
                  <button className={connect.on ? "btn btn-active" : "btn"} disabled={readOnly}
                          onClick={() => setConnect({ on: !connect.on, from: null })}>
                    {connect.on ? (connect.from ? `Connect: from ${connect.from}, now click the target` : "Connect: click the first asset") : "Connect"}
                  </button>
                </div>
                <PlantGraph zones={sheets.zones.map((z) => ({ name: z.zone }))} assets={graphAssets} edges={graphEdges}
                            width={760} showTypes selected={selected} marks={marks}
                            connectFrom={connect.from === "Outside" ? "Attacker" : connect.from}
                            onNodeClick={clickNode} onEdgeClick={(i) => setSelected({ kind: "connection", key: i })}
                            onBandClick={(z) => setSelected({ kind: "zone", key: z })} />
              </div>
              <div className="panel pi-side">
                {selected && <button className="btn pi-small" onClick={() => setSelected(null)}>Close</button>}
                {panel()}
              </div>
            </div>
          )}
          {tab === "facts" && factsTab()}
          {tab === "profiles" && profilesTab()}
          {tab === "paths" && pathsTab()}
          {tab === "files" && <PlantFiles key={`${name}-${build?.ok ?? ""}`} plant={name} />}

          <div className="panel pi-issues">
            <strong>Checks</strong>{" "}
            {check ? (
              <span className={check.errors ? "error" : "pi-ok"}>
                {count(check.errors, "error")}, {count(check.warnings, "warning")} ({check.stage === "build" ? "all sheets checked" : "map only: profiles and paths are checked once you add them"})
              </span>
            ) : "…"}
            <ul>
              {issues.map((i, k) => (
                <li key={k} className={i.level === "error" ? "error" : "pi-warn"}
                    onClick={() => {
                      if (i.ref.asset) { setTab("map"); setSelected({ kind: "asset", key: i.ref.asset }); }
                      else if (i.ref.zone) { setTab("map"); setSelected({ kind: "zone", key: i.ref.zone }); }
                      else if (i.ref.connection) {
                        const j = sheets.connections.findIndex((c) => c.from === i.ref.connection[0] && c.to === i.ref.connection[1]);
                        if (j >= 0) { setTab("map"); setSelected({ kind: "connection", key: j }); }
                      } else if (i.ref.path) setTab("paths");
                    }}>
                  {i.sheet ? `${i.sheet}${i.row ? ` row ${i.row}` : ""}: ` : ""}{i.message}
                </li>
              ))}
            </ul>
          </div>
        </>
      )}
    </div>
  );
}
