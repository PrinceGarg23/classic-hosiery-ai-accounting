/** Lightweight SVG/CSS charts — no chart library, theme colours only. */
import { Labels } from "../constants";
import { formatInr } from "../utils/format";

export interface TrendPoint { label: string; value: number; }

export function SalesTrendChart({ points }: { points: TrendPoint[] }) {
  const max = Math.max(...points.map((p) => p.value), 1);
  const width = 560, height = 180, pad = 28;
  const step = points.length > 1 ? (width - pad * 2) / (points.length - 1) : 0;
  const coords = points.map((p, i) => [
    pad + i * step,
    height - pad - (p.value / max) * (height - pad * 2),
  ] as const);
  const line = coords.map(([x, y]) => `${x},${y}`).join(" ");
  const area = `${pad},${height - pad} ${line} ${width - pad},${height - pad}`;
  return (
    <section className="panel chart-wrap" aria-label={Labels.salesTrend}>
      <h2>{Labels.salesTrend}</h2>
      <p className="hint">{Labels.salesTrendHint}</p>
      {points.length === 0 ? (
        <div className="empty-state"><span className="empty-icon">📈</span>{Labels.noChartData}</div>
      ) : (
        <svg viewBox={`0 0 ${width} ${height}`} width="100%" role="img"
          aria-label={`${Labels.salesTrend}: ${points.map((p) => `${p.label} ${formatInr(p.value)}`).join(", ")}`}>
          <defs>
            <linearGradient id="trendFill" x1="0" y1="0" x2="0" y2="1">
              <stop offset="0%" stopColor="#f59e0b" stopOpacity="0.45" />
              <stop offset="100%" stopColor="#f59e0b" stopOpacity="0.02" />
            </linearGradient>
          </defs>
          {[0.25, 0.5, 0.75].map((f) => (
            <line key={f} x1={pad} x2={width - pad} y1={height * f} y2={height * f}
              stroke="#e8e1d3" strokeDasharray="4 5" />
          ))}
          <polygon points={area} fill="url(#trendFill)" />
          <polyline points={line} fill="none" stroke="#14213d" strokeWidth="2.5"
            strokeLinejoin="round" strokeLinecap="round" />
          {coords.map(([x, y], i) => (
            <g key={i}>
              <circle cx={x} cy={y} r="4" fill="#f59e0b" stroke="#fff" strokeWidth="2" />
              <text x={x} y={height - 6} textAnchor="middle" fontSize="11" fill="#68738a">
                {points[i].label}
              </text>
            </g>
          ))}
        </svg>
      )}
    </section>
  );
}

export interface BarRow { label: string; value: number; }
export function BarList({ title, rows }: { title: string; rows: BarRow[] }) {
  const max = Math.max(...rows.map((r) => r.value), 1);
  return (
    <section className="panel" aria-label={title}>
      <h2>{title}</h2>
      {rows.length === 0 ? (
        <div className="empty-state"><span className="empty-icon">✦</span>{Labels.noChartData}</div>
      ) : rows.slice(0, 6).map((row) => (
        <div className="chart-bar-row" key={row.label}>
          <span style={{ overflowWrap: "anywhere" }}>{row.label}</span>
          <span className="chart-track">
            <span className="chart-fill" style={{ display: "block", width: `${(row.value / max) * 100}%` }} />
          </span>
          <strong style={{ fontVariantNumeric: "tabular-nums" }}>{formatInr(row.value)}</strong>
        </div>
      ))}
    </section>
  );
}
