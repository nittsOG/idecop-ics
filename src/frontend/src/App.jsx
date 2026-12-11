import { useEffect, useState } from "react";
import Dashboard from "./Dashboard.jsx";
import PlausibilityReview from "./PlausibilityReview.jsx";
import SensitivitySweep from "./SensitivitySweep.jsx";
import PlantInput from "./PlantInput.jsx";
import AIProfiles from "./AIProfiles.jsx";
import { TESTBED_LABEL, TESTBED_TIP } from "./messages.js";

// The three screens of 02-prototype-architecture.md §3: the Dashboard (Screen 1),
// the sensitivity sweep (Screen 2, D46) and the Plausibility Review (Screen 3),
// the Plant input screen (D55, docs/04-plant-data-input.md §12) and the AI profiles screen (D56,
// docs/04-ai-suggestions-proposal.md §2), which chooses the model behind Screen 3's suggestions. A screen may open another
// (onNavigate), e.g. the Dashboard's "Open Plausibility Review" when no decoy location is confirmed.
const SCREENS = {
  dashboard: { label: "Dashboard", render: (go) => <Dashboard onNavigate={go} /> },
  sweep: { label: "Sensitivity Sweep", render: (go) => <SensitivitySweep onNavigate={go} /> },
  review: { label: "Plausibility Review", render: (go) => <PlausibilityReview onNavigate={go} /> },
  plant: { label: "Plant input", render: (go, setDb) => <PlantInput onNavigate={go} onDatabase={setDb} /> },
  ai: { label: "AI profiles", render: (go) => <AIProfiles onNavigate={go} /> },
};

const API = "http://127.0.0.1:8000";

export default function App() {
  const [screen, setScreen] = useState("dashboard");
  // Every screen names the database the API serves (D55). The switch to a plant lives in the
  // API's memory, so a restart returns it to the testbed; this line shows that before anyone
  // scores a card or runs the optimiser on the wrong plant (review finding F7). The Plant input
  // screen reports its own switch at once, so the line never disagrees with that screen.
  const [database, setDatabase] = useState(null);
  useEffect(() => {
    fetch(`${API}/database`).then((r) => r.json()).then(setDatabase).catch(() => setDatabase(null));
  }, [screen]);
  return (
    <div>
      <nav style={{ display: "flex", gap: 8, padding: 12, borderBottom: "1px solid #eee", alignItems: "center" }}>
        <strong style={{ marginRight: 16 }}>iDECOP-ICS</strong>
        {Object.entries(SCREENS).map(([key, s]) => (
          <button key={key} onClick={() => setScreen(key)} aria-pressed={screen === key}>{s.label}</button>
        ))}
        {database && (
          <span className="db-badge" title={database.testbed ? TESTBED_TIP : database.path}
                style={{ marginLeft: "auto", fontSize: 12, color: database.testbed ? "#555" : "#0F6E56" }}>
            Loaded: {database.testbed ? TESTBED_LABEL : database.plant ?? database.path}
          </span>
        )}
      </nav>
      {SCREENS[screen].render(setScreen, setDatabase)}
    </div>
  );
}
