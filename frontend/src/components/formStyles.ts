/** Shared form/section styles — theme variables only, premium surfaces. */
import type { CSSProperties } from "react";

export const sectionStyle: CSSProperties = {
  background: "linear-gradient(180deg,#ffffff,#fffdf8)",
  border: "1px solid var(--color-border)",
  borderRadius: "var(--radius-lg)",
  padding: "var(--space-lg)",
  boxShadow: "var(--shadow-sm)",
  minWidth: 0,
};
export const headingStyle: CSSProperties = {
  marginTop: 0, color: "var(--color-navy)", fontSize: "1.15rem",
};
export const formGridStyle: CSSProperties = {
  display: "grid",
  gridTemplateColumns: "repeat(auto-fit, minmax(min(11rem, 100%), 1fr))",
  gap: "var(--space-md)", alignItems: "end",
};
export const labelStyle: CSSProperties = {
  display: "grid", gap: "var(--space-xs)",
  fontSize: "0.85rem", fontWeight: 600, color: "var(--color-text-muted)",
};
export const inputStyle: CSSProperties = {
  minHeight: "var(--touch-target)", fontSize: "1rem",
  padding: "var(--space-sm) var(--space-md)",
  borderRadius: "var(--radius-sm)", border: "1px solid var(--color-border)",
  background: "#fff", color: "var(--color-text)", width: "100%",
};
export const primaryButtonStyle: CSSProperties = {
  background: "var(--gradient-gold)", color: "var(--color-navy-deep)",
  border: "none", borderRadius: "var(--radius-sm)",
  padding: "var(--space-sm) var(--space-md)", minHeight: "var(--touch-target)",
  cursor: "pointer", fontWeight: 700,
  boxShadow: "0 8px 20px rgba(245,158,11,.28)",
};
export const secondaryButtonStyle: CSSProperties = {
  ...primaryButtonStyle, background: "#fff", color: "var(--color-navy)",
  border: "1px solid var(--color-border)", boxShadow: "none",
};
export const dangerButtonStyle: CSSProperties = {
  ...secondaryButtonStyle, color: "var(--color-danger)", borderColor: "var(--color-danger)",
};
export const successStyle: CSSProperties = {
  color: "var(--color-success)", fontWeight: 600,
  background: "#dcfce7", padding: "var(--space-sm) var(--space-md)",
  borderRadius: "var(--radius-sm)",
};
export const errorStyle: CSSProperties = {
  color: "var(--color-danger)", fontWeight: 600,
  background: "#fee2e2", padding: "var(--space-sm) var(--space-md)",
  borderRadius: "var(--radius-sm)",
};
