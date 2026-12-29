# Frontend — Classic Hosiery AI Accounting Assistant

React + TypeScript (Vite) dashboard. Phase 1 scaffold: dashboard summary
cards and the natural-language assistant box, wired to the backend API.

## Run

```bash
npm install
npm run dev        # http://localhost:5173 (proxies /api to :8000)
```

Start the backend first (see the root README).

## Conventions (maintainability)

- **Theme tokens** live in `src/theme/tokens.ts` — brand colours
  (navy/orange/cream), spacing, radii, typography. Components never
  hard-code hex values or pixel sizes; they consume tokens (exposed as
  CSS custom properties from `src/theme/global.css`).
- **Constants** live in `src/constants/` — API paths, labels, thresholds.
  No magic strings in components.
- **Utilities** live in `src/utils/` — currency/number formatting and
  other pure helpers shared across components.
- **API access** goes through `src/api/client.ts` only; components never
  call `fetch` directly.
- Types mirroring backend schemas live in `src/api/types.ts`.
