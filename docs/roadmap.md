# Roadmap

Built one focused hour a day. Each phase ships something usable.

## Phase 1 — Foundations (this scaffold)

- [x] Layered FastAPI backend (api → services → repositories → models)
- [x] Parties, items, ledger entries CRUD with GST breakup
- [x] Stock movement through entries only; oversell protection
- [x] Dashboard summary aggregates
- [x] Rule-based natural-language assistant endpoint
- [x] Dummy seed data, pytest suite, Docker Compose
- [x] Alembic migrations + initial schema revision
- [x] Authentication: JWT login, hashed passwords, admin/staff/accountant roles

## Phase 2 — AI + frontend

- [x] LLM-ready provider abstraction (env-key based, rule-based fallback;
      answers grounded in structured queries, Hinglish supported)
- [x] React dashboard wired to the API: stock, receivables, daily sales
- [x] Login page + protected routes + invoice download in the UI
- [x] GST invoice PDF generation from a ledger entry
- [ ] Deployed public demo with dummy data (Render/Railway free tier)
- [ ] Full LLM tool-calling (multi-step) over the service layer

## Phase 3 — Reports, forms, deploy-readiness

- [x] Reports API: monthly GST summary (output vs input), party ledger /
      receivables ageing buckets, item-wise sales for a period
- [x] Frontend forms: sale + purchase/import entry, new party, new item
- [x] Reports section in the dashboard UI
- [x] Deploy config only: `render.yaml` (API + PostgreSQL, `/health` check),
      `frontend/vercel.json`, env checklist in `docs/deployment.md`
- [x] GitHub Actions CI: backend pytest + ruff, frontend build
- [ ] Production deployment and public demo link

## Phase 5 — Ship-ready

- [x] Production hardening: security headers, request IDs, login rate
      limiting, restricted CORS, clean errors, `/ready` probe
- [x] CSV export/import (parties, products, invoices) + backup path
- [x] Multi-line invoice entry UI; dashboard date filters; invoice
      search/filter; toasts, skeletons, accessibility pass
- [x] Ship checklist: deploy, env vars, demo-account removal, domain/SSL
- [ ] Production deployment and public demo link

## Phase 6 — Real-shop ready

- [x] User management UI (create, roles, deactivate, password reset)
- [x] Audit log of who created/edited/deleted records
- [x] Business settings in DB, used on invoice PDFs
- [x] Stock adjustments + per-product low-stock alerts
- [x] Print-friendly invoice view + WhatsApp share link
- [x] Demo-mode banner and admin demo-data reset

## Phase 7 — Accounts complete

- [x] Expenses module with categories, monthly summary, dashboard widget
- [x] Payments ledger (receipts/payments, party/date/mode filters)
- [x] GSTR-1 register + GSTR-3B summary with CSV export
- [x] Party statement PDF/print + WhatsApp outstanding reminder
- [x] Monthly profit estimate (sales − COGS − expenses)
- [x] Global search (Ctrl/Cmd+K) and desktop keyboard shortcuts

## Phase 8 — Automation

- [ ] Document/photo → draft entry extraction with human approval
- [ ] Evaluation set for assistant answers (golden questions + expected data)
- [ ] GST return summaries (GSTR-1 style outward supplies report)
- [ ] Mobile app (React Native) for shop-floor billing — the long-term
      Tally replacement

## Phase 7.5 — Inventory plus

- [x] Deployment guide for the free stack: Vercel + Render + Neon
      (non-expiring) PostgreSQL, step-by-step for first deploy
- [x] Product barcode/SKU label print sheet
- [x] Purchase orders + goods receipt converting to a purchase bill
- [x] Credit/debit notes (sales/purchase returns with GST reversal)
- [x] Daily closing report with cash summary by payment mode
- [x] Assistant intents: expenses, profit, GST payable
