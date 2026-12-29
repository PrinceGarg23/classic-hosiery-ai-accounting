/** Mobile bottom nav + desktop top nav (CSS switches at 40rem). */
import { NavLabels } from "../constants";

export type AppView = "home" | "bills" | "parties" | "items" | "reports";
const VIEWS: { view: AppView; label: string; icon: string }[] = [
  { view: "home", label: NavLabels.home, icon: "⌂" },
  { view: "bills", label: NavLabels.bills, icon: "🧾" },
  { view: "parties", label: NavLabels.parties, icon: "👥" },
  { view: "items", label: NavLabels.items, icon: "🧦" },
  { view: "reports", label: NavLabels.reports, icon: "📊" },
];
export function AppNav({ view, onChange }: { view: AppView; onChange: (v: AppView) => void }) {
  return (
    <>
      <nav className="top-nav" aria-label="Main">
        {VIEWS.map(({ view: v, label }) => (
          <button key={v} aria-current={view === v ? "page" : undefined} onClick={() => onChange(v)}>{label}</button>
        ))}
      </nav>
      <nav className="bottom-nav" aria-label="Main">
        {VIEWS.map(({ view: v, label, icon }) => (
          <button key={v} aria-current={view === v ? "page" : undefined} onClick={() => onChange(v)}>
            <span className="nav-icon" aria-hidden>{icon}</span>{label}
          </button>
        ))}
      </nav>
    </>
  );
}
