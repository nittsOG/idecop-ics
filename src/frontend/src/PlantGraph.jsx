// The plant as a graph (D55; docs/04-plant-data-input.md §12 and §7 (e)).
// One horizontal band per zone, in the order the zones are recorded (outside
// first, then inward); each zone's assets sit in its band in asset order;
// connections are arrows in their recorded direction. Plain SVG, as Screen 1
// has always drawn the network, so no package is added.
//
// The Dashboard passes `testbedLayout` so that the testbed keeps the picture it
// has always had (the fixed positions below), and any other plant is laid out
// by zone bands.

const TESTBED_LAYOUT = {
  "Attacker": [190, 20], "OT Firewall": [190, 80],
  "DMZ Jump Host": [110, 150], "Historian": [270, 150],
  "Engineering WS": [60, 230], "Engineering WS-2": [160, 230], "HMI": [260, 230],
  "PLC-01": [60, 310], "PLC-02": [160, 310], "PLC-03 (RTU)": [260, 310],
  "Backup Control Switch": [330, 270],
};

const TYPE_LETTER = {
  "Attacker": "A", "Firewall": "F", "Jump host": "J", "Jump Server": "J", "Historian": "Hs",
  "Engineering workstation": "W", "Engineering Workstation": "W", "HMI": "H", "PLC": "P", "RTU": "R",
  "Switch": "S", "Other": "?",
};

const ROW_H = 64;        // height of one row of nodes in a band
const LABEL_W = 92;      // left margin for the zone names

const NO_ZONE = "(no zone)";

function bandLayout(zones, assets, width) {
  const byZone = new Map(zones.map((z) => [z.name ?? NO_ZONE, []]));
  for (const a of assets) {
    // An asset whose zone is blank or not listed gets a band of its own, which the checks
    // flag (review finding F16).
    const z = a.zone ?? NO_ZONE;
    if (!byZone.has(z)) byZone.set(z, []);
    byZone.get(z).push(a);
  }
  const usable = width - LABEL_W - 20;
  const perRow = Math.max(1, Math.floor(usable / 96));
  const pos = {};
  const bands = [];
  let y = 0;
  for (const [zone, list] of byZone) {
    const rows = Math.max(1, Math.ceil(list.length / perRow));
    const h = rows * ROW_H;
    bands.push({ name: zone, y, h });
    list.forEach((a, i) => {
      const row = Math.floor(i / perRow);
      const inRow = Math.min(perRow, list.length - row * perRow);
      const col = i % perRow;
      const x = LABEL_W + 10 + (usable / inRow) * (col + 0.5);
      pos[a.name] = [x, y + row * ROW_H + 26];
    });
    y += h;
  }
  return { pos, bands, height: Math.max(y, ROW_H) };
}

function shorten(x1, y1, x2, y2, r) {
  const dx = x2 - x1, dy = y2 - y1;
  const d = Math.hypot(dx, dy) || 1;
  return [x1 + (dx / d) * r, y1 + (dy / d) * r, x2 - (dx / d) * (r + 3), y2 - (dy / d) * (r + 3)];
}

export default function PlantGraph({
  zones = [], assets = [], edges = [], width = 400, testbedLayout = false, showTypes = false,
  placed = new Set(), selected = null, marks = {}, connectFrom = null,
  onNodeClick, onEdgeClick, onBandClick,
}) {
  const names = assets.map((a) => a.name);
  const fixed = testbedLayout && names.length > 0 && names.every((n) => TESTBED_LAYOUT[n]);
  let pos, bands, height, w;
  if (fixed) {
    pos = TESTBED_LAYOUT; bands = []; height = 350; w = 400;
  } else {
    ({ pos, bands, height } = bandLayout(zones, assets, width));
    w = width;
  }
  const r = 10;
  const sel = (kind, key) => selected && selected.kind === kind && selected.key === key;
  const colour = (m) => (m === "error" ? "#b3261e" : m === "warning" ? "#c77700" : null);

  return (
    <svg width="100%" viewBox={`0 0 ${w} ${height}`} role="img" aria-label="Network graph" style={{ userSelect: "none" }}>
      <defs>
        <marker id="pg-arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
          <path d="M 0 0 L 10 5 L 0 10 z" fill="#9a9a9a" />
        </marker>
        <marker id="pg-arrow-sel" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
          <path d="M 0 0 L 10 5 L 0 10 z" fill="#1a5fb4" />
        </marker>
      </defs>
      {bands.map((b, i) => (
        <g key={`${b.name}-${i}`} onClick={() => onBandClick?.(b.name)} style={{ cursor: onBandClick ? "pointer" : "default" }}
           data-zone={b.name}>
          <rect x={0} y={b.y} width={w} height={b.h} fill={sel("zone", b.name) ? "#e8f0fb" : i % 2 ? "#fafafa" : "#f3f4f5"}
                stroke={colour(marks[`zone:${b.name}`]) || "none"} />
          <text x={8} y={b.y + 16} fontSize="10" fill="#555" fontWeight="600">{b.name}</text>
        </g>
      ))}
      {edges.map((e, i) => {
        const a = pos[e.from], b = pos[e.to];
        if (!a || !b) return null;
        const [x1, y1, x2, y2] = shorten(a[0], a[1], b[0], b[1], r);
        const isSel = sel("connection", i);
        const m = colour(marks[`connection:${e.from}→${e.to}`]);
        // Two assets on the same row: an arc above the row, so the arrow does not run through the nodes between.
        const arc = !fixed && Math.abs(a[1] - b[1]) < 1 && Math.abs(a[0] - b[0]) > 1;
        const lift = arc ? 14 + 0.12 * Math.abs(a[0] - b[0]) : 0;
        const d = arc ? `M ${x1} ${y1 - 4} Q ${(a[0] + b[0]) / 2} ${a[1] - lift} ${x2} ${y2 - 4}` : `M ${x1} ${y1} L ${x2} ${y2}`;
        return (
          <g key={i} onClick={(ev) => { ev.stopPropagation(); onEdgeClick?.(i); }}
             style={{ cursor: onEdgeClick ? "pointer" : "default" }} data-edge={`${e.from}→${e.to}`}>
            <path d={d} fill="none" stroke="transparent" strokeWidth="10" />
            <path d={d} fill="none" stroke={isSel ? "#1a5fb4" : m || (fixed ? "#d0d0d0" : "#b5b5b5")}
                  strokeWidth={isSel ? 2.2 : 1} strokeDasharray={e.outside ? "4 3" : undefined}
                  markerEnd={fixed ? undefined : isSel ? "url(#pg-arrow-sel)" : "url(#pg-arrow)"} />
          </g>
        );
      })}
      {assets.map((a, i) => {
        const p = pos[a.name];
        if (!p) return null;
        const [x, y] = p;
        const isPlaced = placed.has(a.name);
        const isSel = sel("asset", a.name);
        const m = colour(marks[`asset:${a.name}`]);
        const from = connectFrom === a.name;
        return (
          <g key={`${a.name}-${i}`} onClick={(ev) => { ev.stopPropagation(); onNodeClick?.(a.name); }}
             style={{ cursor: onNodeClick ? "pointer" : "default" }} data-asset={a.name}>
            <circle cx={x} cy={y} r={isPlaced ? (fixed ? 12 : r + 3) : fixed ? 9 : r}
                    fill={isPlaced ? "#1D9E75" : a.type === "Attacker" && !fixed ? "#e7d6d6" : "#b9b9b9"}
                    stroke={from ? "#1a5fb4" : isSel ? "#1a5fb4" : m || "none"} strokeWidth={from || isSel ? 3 : m ? 2.5 : 0} />
            {showTypes && (
              <text x={x} y={y + 3.5} textAnchor="middle" fontSize="9" fill="#222" pointerEvents="none">
                {TYPE_LETTER[a.type] ?? "?"}
              </text>
            )}
            <text x={x} y={y + (fixed ? 22 : 24)} textAnchor="middle" fontSize="9" fill="#555" pointerEvents="none">{a.name}</text>
          </g>
        );
      })}
    </svg>
  );
}
