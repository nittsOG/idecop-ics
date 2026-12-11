// Plain-language versions of the backend's refusals (the user's request of 11 December 2026).
// The backend's own text, which names the decisions and the specification, is kept word for
// word in the tooltip and under "Details", so nothing is hidden; only what a person reads
// first changes. Nothing here decides anything: the backend still refuses exactly as before
// (D26), and this file only words the refusal.

export const UNREACHABLE = "Can't reach the backend";

// One word for choosing which plant every screen shows: "load" (user, 11 December 2026). The
// testbed is named for what it is, the built-in demo plant, with a tooltip for anyone who asks.
export const TESTBED_LABEL = "demo plant (testbed)";
export const TESTBED_TIP = "The testbed is the project's built-in demo plant: the small reference network this "
  + "optimiser was built and tested on (10 assets and 5 attack paths; testbed-architecture.md), with its "
  + "Plausibility Review already done. Loading it changes no plant's data.";
export const LOAD_TIP = "Every screen (the Dashboard, the Sensitivity Sweep and the Plausibility Review) then "
  + "shows this plant's data.";

// The part of a backend message between two fixed phrases, e.g. the asset names it lists.
function between(text, start, end) {
  const i = text.indexOf(start);
  if (i < 0) return "";
  const from = i + start.length;
  const j = text.indexOf(end, from);
  return text.slice(from, j < 0 ? undefined : j);
}

export function plain(message) {
  const m = message ?? "";
  if (m.startsWith("No candidate locations yet")) {
    return {
      title: "No decoy locations are confirmed yet",
      text: "The optimiser places decoys only on assets that a person has confirmed as believable decoy "
        + "sites. Open the Plausibility Review and, on at least one asset's card, answer the four questions, "
        + "write a reason and press Confirm. Then come back here and run again.",
      action: "review",
      technical: m,
    };
  }
  if (m.startsWith("These candidates did not come through Filter 1")) {
    const names = between(m, "human review: ", ". Rebuild");
    return {
      title: "Some decoy locations were never confirmed by a person",
      text: `The database lists ${names || "some assets"} as decoy locations, but no confirmed Plausibility `
        + "Review answers back them. For a plant, build it again on the Plant input screen; for the testbed, "
        + "rebuild the database and restore the review (see Details).",
      action: null,
      technical: m,
    };
  }
  if (m.startsWith("These candidates have no Filter 2")) {
    const names = between(m, "detectability score: ", ". A32");
    return {
      title: "Some confirmed assets have no detectability score",
      text: `${names || "Some assets"} passed the Plausibility Review but have no detectability score (how `
        + "easily an attacker would spot a decoy there), so the optimiser cannot weigh them. Rebuild the "
        + "database (see Details).",
      action: null,
      technical: m,
    };
  }
  if (m.startsWith("Explanations are not available on this plant's database")) {
    return {
      title: "No written explanation for this plant yet",
      text: "The written explanation works only on the testbed's layout for now, because it reads the "
        + "testbed's zone connections. The placement and the scores shown here are not affected.",
      action: null,
      technical: m,
    };
  }
  if (m.startsWith(UNREACHABLE) || m.startsWith("Can't reach backend")) {
    return {
      title: "The backend is not running",
      text: "This screen could not reach the backend at http://127.0.0.1:8000. Start it as the setup guide "
        + "says (docs/04-setup-guide.md), then reload this page.",
      action: null,
      technical: m,
    };
  }
  return { title: null, text: m, action: null, technical: null };
}
