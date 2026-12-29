/**
 * One headline number on the dashboard.
 * Styling consumes theme tokens via CSS custom properties only.
 */
interface StatCardProps {
  label: string;
  value: string;
  accent?: boolean;
}

export function StatCard({ label, value, accent = false }: StatCardProps) {
  return (
    <div
      style={{
        background: "var(--color-surface)",
        border: "1px solid var(--color-border)",
        borderTop: `4px solid ${accent ? "var(--color-orange)" : "var(--color-navy)"}`,
        borderRadius: "var(--radius-md)",
        padding: "var(--space-lg)",
      }}
    >
      <div style={{ color: "var(--color-text-muted)", fontSize: "0.875rem" }}>
        {label}
      </div>
      <div
        style={{
          color: "var(--color-navy)",
          fontSize: "1.75rem",
          fontWeight: 700,
          marginTop: "var(--space-xs)",
        }}
      >
        {value}
      </div>
    </div>
  );
}
