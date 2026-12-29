/** Shared inline styles for form/report sections (theme vars only). */
import type { CSSProperties } from "react";

export const sectionStyle: CSSProperties = {
  background: "var(--color-surface)",
  borderRadius: "var(--radius-md)",
  padding: "var(--space-md)",
  minWidth: 0,
};

export const headingStyle: CSSProperties = {
  marginTop: 0,
  color: "var(--color-navy)",
};

export const formGridStyle: CSSProperties = {
  display: "grid",
  gridTemplateColumns: "repeat(auto-fit, minmax(min(11rem, 100%), 1fr))",
  gap: "var(--space-md)",
  alignItems: "end",
};

export const labelStyle: CSSProperties = {
  display: "grid",
  gap: "var(--space-xs)",
  fontSize: "0.875rem",
  color: "var(--color-text-muted)",
};

export const inputStyle: CSSProperties = {
  minHeight: "var(--touch-target)",
  fontSize: "1rem",
  padding: "var(--space-sm)",
  borderRadius: "var(--radius-sm)",
  border: "1px solid var(--color-border)",
  background: "var(--color-cream)",
  color: "var(--color-text)",
  width: "100%",
};

export const primaryButtonStyle: CSSProperties = {
  background: "var(--color-orange)",
  color: "var(--color-navy)",
  border: "none",
  borderRadius: "var(--radius-sm)",
  padding: "var(--space-sm) var(--space-md)",
  minHeight: "var(--touch-target)",
  cursor: "pointer",
  fontWeight: 600,
};

export const secondaryButtonStyle: CSSProperties = {
  ...primaryButtonStyle,
  background: "var(--color-cream)",
  color: "var(--color-navy)",
  border: "1px solid var(--color-border)",
};

export const dangerButtonStyle: CSSProperties = {
  ...secondaryButtonStyle,
  color: "var(--color-danger)",
  borderColor: "var(--color-danger)",
};

export const successStyle: CSSProperties = { color: "var(--color-success)" };
export const errorStyle: CSSProperties = { color: "var(--color-danger)" };
