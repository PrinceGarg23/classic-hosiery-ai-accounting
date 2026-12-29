/**
 * Centralised design tokens — single source of truth for the UI theme.
 *
 * Brand: Classic Hosiery identity (navy / orange / cream).
 * Mirrors the backend brand constants in
 * `backend/app/core/constants.py` — keep the two in sync.
 * Components must consume these tokens (via CSS custom properties in
 * global.css) instead of hard-coding colours, sizes or radii.
 */
export const colors = {
  navy: "#14213D",
  navyLight: "#1F3358",
  orange: "#F59E0B",
  orangeDark: "#D97706",
  cream: "#FAF6EF",
  surface: "#FFFFFF",
  textPrimary: "#1A1A1A",
  textMuted: "#6B7280",
  border: "#E5E0D5",
  success: "#15803D",
  danger: "#B91C1C",
} as const;

export const spacing = {
  xs: "0.25rem",
  sm: "0.5rem",
  md: "1rem",
  lg: "1.5rem",
  xl: "2rem",
} as const;

export const radii = {
  sm: "0.375rem",
  md: "0.75rem",
  lg: "1rem",
} as const;

export const typography = {
  fontFamily:
    "'Inter', system-ui, -apple-system, 'Segoe UI', Roboto, sans-serif",
  sizeSm: "0.875rem",
  sizeMd: "1rem",
  sizeLg: "1.25rem",
  sizeXl: "1.75rem",
  weightNormal: 400,
  weightSemibold: 600,
  weightBold: 700,
} as const;

export const breakpoints = { mobile: "40rem", tablet: "64rem" } as const;
/** Minimum touch target (WCAG / Apple HIG) — every button/input. */
export const touchTarget = "2.75rem"; // 44px
export const layout = { maxWidth: "72rem", bottomNavHeight: "4rem" } as const;
export const theme = { colors, spacing, radii, typography, breakpoints, touchTarget, layout } as const;
export type Theme = typeof theme;
