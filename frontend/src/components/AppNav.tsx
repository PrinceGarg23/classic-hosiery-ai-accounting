/** Mobile bottom navigation + desktop top navigation. */
import { A11yLabels, NavLabels } from "../constants";
import { Icon, type IconName } from "./Icon";
export type AppView =
  | "home" | "bills" | "parties" | "items" | "accounts" | "reports" | "inventory" | "settings";
const VIEWS: { view: AppView; label: string; icon: IconName }[] = [
  { view: "home", label: NavLabels.home, icon: "home" },
  { view: "bills", label: NavLabels.bills, icon: "invoice" },
  { view: "parties", label: NavLabels.parties, icon: "users" },
  { view: "items", label: NavLabels.items, icon: "box" },
  { view: "accounts", label: NavLabels.accounts, icon: "accounts" },
  { view: "reports", label: NavLabels.reports, icon: "chart" },
  { view: "inventory", label: NavLabels.inventory, icon: "box" },
  { view: "settings", label: NavLabels.settings, icon: "settings" },
];
export function AppNav({ view, onChange }: { view: AppView; onChange: (v: AppView) => void }) {
  return (
    <>
      <nav className="top-nav" aria-label={A11yLabels.mainNavigation}>
        {VIEWS.map(({ view: v, label }) => (
          <button key={v} aria-current={view === v ? "page" : undefined} onClick={() => onChange(v)}>{label}</button>
        ))}
      </nav>
      <nav className="bottom-nav" aria-label={A11yLabels.mainNavigation}>
        {VIEWS.map(({ view: v, label, icon }) => (
          <button key={v} aria-current={view === v ? "page" : undefined} onClick={() => onChange(v)}>
            <span className="nav-icon" aria-hidden><Icon name={icon} size={21} /></span>{label}
          </button>
        ))}
      </nav>
    </>
  );
}
