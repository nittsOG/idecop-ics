// Shared helpers for the AI suggestion screens (D56; docs/04-ai-suggestions-proposal.md).
// The backend holds the keys and talks to the model; the browser only names a profile
// and reads back what happened. No key ever reaches this code.
export const API = "http://127.0.0.1:8000";

// A request to the backend. A refusal keeps its detail (a string, or an object such as the
// cloud warning) on the error, so a screen can answer it in its own words.
export async function call(path, options = {}) {
  let res;
  try {
    res = await fetch(`${API}${path}`, { headers: { "Content-Type": "application/json" }, ...options });
  } catch {
    throw new Error(`Can't reach the backend at ${API}. Is \`uvicorn src.api.main:app\` running?`);
  }
  const data = await res.json().catch(() => ({}));
  if (!res.ok) {
    const d = data.detail;
    const err = new Error(typeof d === "string" ? d : d?.message ?? `The backend returned ${res.status}.`);
    err.status = res.status;
    err.detail = d;
    throw err;
  }
  return data;
}

// A time as the person reads it: their own time zone, with its name (IST in India).
export function when(iso) {
  if (!iso) return "";
  const d = new Date(iso);
  if (Number.isNaN(d.getTime())) return iso;
  return d.toLocaleString("en-GB", {
    day: "numeric", month: "short", year: "numeric", hour: "2-digit", minute: "2-digit", timeZoneName: "short",
  });
}

// Where a profile's data goes, in plain words.
export function whereItRuns(p) {
  if (!p) return "";
  if (p.on_premises_effective) {
    const local = ["127.0.0.1", "localhost", "::1"].includes(p.host) || p.host?.endsWith(".localhost");
    return local ? "runs on this computer" : `runs on your own network (${p.host})`;
  }
  return `sends data to ${p.host}`;
}

export const COST_LABEL = { free: "free", paid: "paid", local: "local" };

// The status line of a key, never its value.
export function keyLine(key) {
  if (!key?.needed) return "No key needed";
  if (key.found) return `Key ${key.name} found (${key.source})`;
  if (key.problem) return `Key ${key.name} not found: ${key.problem}`;
  return `Key ${key.name} not found — add it with Save key below`;
}

export const STATUS_LABEL = {
  running: "running",
  done: "finished",
  failed: "stopped",
  cancelled: "cancelled",
  interrupted: "interrupted",
};

// The caution for real plants (proposal §8.1, D56 item 4), as the AI profiles screen shows it.
export const CAUTION = [
  ["Prefer a model on your own hardware.",
    "A local server (Ollama, LM Studio or vLLM) on a machine inside the plant's perimeter sends nothing "
    + "outside. Setting IDECOP_AI_ONPREM_ONLY=1 before starting the backend makes it refuse every other profile. "
    + "A server counts as on-premises only at a private address, or when listed in IDECOP_AI_ONPREM_HOSTS; "
    + "marking a cloud service on-premises here does not make it one."],
  ["If you must use a cloud service, read its current terms first,",
    "for the plan you will actually use: does it train on what you send; can people read it; how long is it "
    + "kept, and can that be switched off; where are the servers, and is there a data processing agreement "
    + "your organisation can sign?"],
  ["Never use a free tier that trains on inputs or allows human review for a real plant.",
    "On 11 December 2026 that included Gemini's free tier and Mistral's Experiment plan."],
  ["Get approval.",
    "The plant's security owner decides, under the site's own policy, whether this data may leave the site, "
    + "and to whom."],
  ["Terms change.",
    "Check them again before each new use. Each run records the profile and the address it used."],
  ["The AI never decides.",
    "A person confirms every card, and only confirmed answers reach the optimiser."],
  ["Which model to use is the plant owner's decision.",
    "This prototype offers several model APIs because it was built without hardware for a large local model. "
    + "A plant owner can usually arrange that hardware: Generate runs only when decoys are first placed and again "
    + "after the network changes, not every day."],
];
