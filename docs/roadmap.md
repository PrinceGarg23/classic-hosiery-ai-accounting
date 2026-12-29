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
- [x] React dashboard wired to the API: stock, udhaar, daily sales
- [x] Login page + protected routes + invoice download in the UI
- [x] GST invoice PDF generation from a ledger entry
- [ ] Deployed public demo with dummy data (Render/Railway free tier)
- [ ] Full LLM tool-calling (multi-step) over the service layer

## Phase 3 — Automation

- [ ] Document/photo → draft entry extraction with human approval
- [ ] Evaluation set for assistant answers (golden questions + expected data)
- [ ] GST return summaries (GSTR-1 style outward supplies report)
- [ ] Mobile app (React Native) for shop-floor billing — the long-term
      Tally replacement
