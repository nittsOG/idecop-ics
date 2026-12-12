import { useCallback, useEffect, useState } from "react";
import { when } from "./ai.js";

// The Files tab of the Plant input screen (the user's request of 12 December 2026: "show or
// extract all or selected files in their respective location"). It lists every file in the
// plant's folder by kind, with its place on disk; downloads one file, or several in one zip;
// opens the folder in the computer's file window; and writes the plant's AI runs, which are
// already kept in its database, to files in its ai-runs folder. It deletes and changes nothing.
const API = "http://127.0.0.1:8000";

async function post(path, body) {
  const res = await fetch(`${API}${path}`, {
    method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body),
  });
  if (!res.ok) {
    const data = await res.json().catch(() => ({}));
    throw new Error(typeof data.detail === "string" ? data.detail : `The backend returned ${res.status}.`);
  }
  return res;
}

function size(n) {
  if (n < 1024) return `${n} B`;
  if (n < 1024 * 1024) return `${(n / 1024).toFixed(1)} KB`;
  return `${(n / 1024 / 1024).toFixed(1)} MB`;
}

const RUN_STATUS = { done: "finished", failed: "stopped", cancelled: "cancelled", interrupted: "interrupted", running: "running" };

export default function PlantFiles({ plant }) {
  const [data, setData] = useState(null);
  const [error, setError] = useState(null);
  const [message, setMessage] = useState(null);
  const [picked, setPicked] = useState(new Set());
  const [pickedRuns, setPickedRuns] = useState(new Set());
  const [busy, setBusy] = useState(false);

  const load = useCallback(async () => {
    try {
      const res = await fetch(`${API}/plants/${encodeURIComponent(plant)}/files`);
      const d = await res.json();
      if (!res.ok) throw new Error(d.detail ?? `The backend returned ${res.status}.`);
      setData(d);
      setError(null);
    } catch (e) {
      setError(e.message);
    }
  }, [plant]);
  useEffect(() => { load(); }, [load]);

  if (error) return <div className="panel"><p className="error">{error}</p></div>;
  if (!data) return <div className="panel"><p className="pi-hint">Loading the plant's files…</p></div>;

  const all = data.groups.flatMap((g) => g.files.map((f) => f.path));
  const toggle = (set, setter, key) => {
    const next = new Set(set);
    if (next.has(key)) next.delete(key); else next.add(key);
    setter(next);
  };

  async function download(paths) {
    setError(null);
    setBusy(true);
    try {
      const res = await post(`/plants/${encodeURIComponent(plant)}/files/download`, { files: paths });
      const blob = await res.blob();
      // The same names the backend gives (the browser does not let this page read that header).
      const name = paths.length === 1 ? paths[0].split("/").pop() : `${plant}-files.zip`;
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = name;
      document.body.appendChild(a);
      a.click();
      a.remove();
      setTimeout(() => URL.revokeObjectURL(url), 10000);
      setMessage(paths.length === 1
        ? `Downloading ${name}. Your browser puts it in its downloads folder.`
        : `Downloading ${name} (${paths.length} files, each at its place inside the plant's folder). Your browser puts it in its downloads folder.`);
    } catch (e) {
      setError(e.message);
    } finally {
      setBusy(false);
    }
  }

  async function reveal(file) {
    setError(null);
    try {
      const r = await (await post(`/plants/${encodeURIComponent(plant)}/files/reveal`, { file: file ?? null })).json();
      setMessage(r.opened ? `Opened ${file ? "the folder of " + file : "the plant's folder"} in your file window.` : r.message);
    } catch (e) {
      setError(e.message);
    }
  }

  async function copy(text) {
    try {
      await navigator.clipboard.writeText(text);
      setMessage(`Copied: ${text}`);
    } catch {
      setMessage(text);
    }
  }

  async function exportRuns(ids) {
    setError(null);
    setBusy(true);
    try {
      const r = await (await post(`/plants/${encodeURIComponent(plant)}/files/export-runs`, { run_ids: ids })).json();
      setMessage(`Wrote ${r.written.length} run file${r.written.length === 1 ? "" : "s"} to the ai-runs folder`
        + (r.written.length ? `: ${r.written.map((w) => w.file).join(", ")}` : "")
        + (r.skipped.length ? `. Skipped ${r.skipped.map((s) => `run ${s.run_id} (${s.why})`).join(", ")}` : "") + ".");
      setPickedRuns(new Set());
      await load();
    } catch (e) {
      setError(e.message);
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="panel pi-files" data-files-tab={plant}>
      <p>
        Every file of <strong>{data.plant}</strong> is in one folder:{" "}
        <code className="pi-path">{data.folder}</code>{" "}
        <button className="btn pi-small" onClick={() => reveal(null)}>Show folder</button>{" "}
        <button className="btn pi-small" onClick={() => copy(data.folder)}>Copy path</button>
      </p>
      {message && <p className="pi-message" data-files-message="yes">{message}</p>}

      <div className="pi-actions">
        <button className="btn" onClick={() => setPicked(new Set(all))} disabled={!all.length}>Select all</button>
        <button className="btn" onClick={() => setPicked(new Set())} disabled={!picked.size}>Select none</button>
        <button className="btn btn-run" disabled={!picked.size || busy}
                onClick={() => download(all.filter((p) => picked.has(p)))}>
          Download selected ({picked.size})
        </button>
        <button className="btn" disabled={!all.length || busy} onClick={() => download(all)}>Download all ({all.length})</button>
        <span className="pi-hint">Several files come as one zip, each at its place inside the plant's folder.</span>
      </div>

      {data.groups.map((g) => (
        <div key={g.key} className="pi-filegroup" data-group={g.key}>
          <h4>{g.label}</h4>
          <table className="pi-filetable">
            <tbody>
              {g.files.map((f) => (
                <tr key={f.path} data-file={f.path}>
                  <td><input type="checkbox" aria-label={`Select ${f.path}`} checked={picked.has(f.path)}
                             onChange={() => toggle(picked, setPicked, f.path)} /></td>
                  <td title={f.location}>{f.path}</td>
                  <td className="pi-hint">{size(f.size)}</td>
                  <td className="pi-hint">{when(f.modified)}</td>
                  <td className="pi-filebtns">
                    <button className="btn pi-small" onClick={() => download([f.path])}>Download</button>
                    <button className="btn pi-small" onClick={() => reveal(f.path)}>Show in folder</button>
                    <button className="btn pi-small" onClick={() => copy(f.location)}>Copy path</button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      ))}

      <div className="pi-filegroup" data-group="runs">
        <h4>AI runs kept in this plant's database</h4>
        {data.runs.length === 0 ? (
          <p className="pi-hint">No AI runs yet. Load this plant and press Generate suggestions on the Plausibility Review.</p>
        ) : (
          <>
            <p className="pi-hint">
              Every run is already saved in the plant's database (plant.db), so nothing here is needed to keep it.
              Exporting writes a run, with the model's raw answers, to a file in the ai-runs folder, which then
              appears above.
            </p>
            <div className="pi-actions">
              <button className="btn" disabled={!pickedRuns.size || busy} onClick={() => exportRuns([...pickedRuns])}>
                Export selected runs to files ({pickedRuns.size})
              </button>
              <button className="btn" disabled={busy} onClick={() => exportRuns(null)}>Export all runs to files</button>
            </div>
            <table className="pi-filetable">
              <tbody>
                {data.runs.map((r) => (
                  <tr key={r.run_id} data-run-row={r.run_id}>
                    <td><input type="checkbox" aria-label={`Select run ${r.run_id}`} checked={pickedRuns.has(r.run_id)}
                               disabled={r.status === "running"}
                               onChange={() => toggle(pickedRuns, setPickedRuns, r.run_id)} /></td>
                    <td>Run {r.run_id}</td>
                    <td className="pi-hint">{when(r.started_at)}</td>
                    <td>{r.profile_label}</td>
                    <td className="pi-hint">{r.n_ok} of {r.n_cards} answered · {RUN_STATUS[r.status] ?? r.status}</td>
                    <td className="pi-hint">{r.file ? `in ${r.file}` : "not exported to a file"}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </>
        )}
      </div>
    </div>
  );
}
