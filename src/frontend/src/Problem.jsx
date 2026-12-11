import { plain } from "./messages.js";

// A refusal or failure, worded for a person. `onNavigate` opens another screen; with it, a
// refusal that the Plausibility Review resolves gets a button that goes there.
export default function Problem({ message, onNavigate }) {
  const p = plain(message);
  if (!p.title) return <p className="error">{p.text}</p>;
  return (
    <div className="problem" role="alert">
      <p className="problem-title" title={p.technical}>{p.title}</p>
      <p className="problem-text">{p.text}</p>
      {p.action === "review" && onNavigate && (
        <button className="btn problem-action" onClick={() => onNavigate("review")}>Open Plausibility Review</button>
      )}
      <details className="problem-details">
        <summary>Details</summary>
        <p>{p.technical}</p>
      </details>
    </div>
  );
}
