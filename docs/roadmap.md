# Roadmap

Built one focused hour a day. Each phase ships something usable.

## Phase 1 — Foundations (this scaffold)

- [x] Layered FastAPI backend (api → services → repositories → models)
- [x] Parties, items, ledger entries CRUD with GST breakup
- [x] Stock movement through entries only; oversell protection
- [x] Dashboard summary aggregates
- [x] Rule-based natural-language assistant endpoint
- [x] Dummy seed data, pytest suite, Docker Compose
- [ ] Alembic migrations (schema currently created via `create_all`)
- [ ] Authentication (single-owner JWT) before any real deployment

## Phase 2 — AI + frontend

- [ ] LLM tool-calling assistant over the existing service layer
      (answers grounded in structured queries, Hinglish supported)
- [ ] React dashboard wired to the API: stock, udhaar, daily sales
- [ ] Deployed public demo with dummy data (Render/Railway free tier)
- [ ] Invoice PDF generation from a ledger entry

## Phase 3 — Automation

- [ ] Document/photo → draft entry extraction with human approval
- [ ] Evaluation set for assistant answers (golden questions + expected data)
- [ ] GST return summaries (GSTR-1 style outward supplies report)
- [ ] Mobile app (React Native) for shop-floor billing — the long-term
      Tally replacement
