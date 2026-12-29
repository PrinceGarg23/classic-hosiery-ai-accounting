/** Headline metric card with icon and accent rail. */
import { Icon, type IconName } from "./Icon";
interface StatCardProps { label: string; value: string; accent?: boolean; icon?: IconName; }
export function StatCard({ label, value, accent = false, icon = "chart" }: StatCardProps) {
  return (
    <div className={`stat-card${accent ? " accent" : ""}`}>
      <span className="stat-icon"><Icon name={icon} size={20} /></span>
      <div className="stat-label">{label}</div>
      <div className="stat-value">{value}</div>
    </div>
  );
}
