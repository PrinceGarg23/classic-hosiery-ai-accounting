# Classic Hosiery AI Accounting Assistant

A full-stack accounting assistant for a wholesale hosiery business — parties,
items, GST billing entries and stock, with a natural-language layer so the
owner can ask *"What sold the most this month?"* and get an answer
computed from structured data.

> **Demo data only.** The seed data in this repository is fictional.
> No real business data, customer details or secrets are included.

## Why this project

A real wholesale shop still runs on Tally and memory. This project is the
foundation of a modern replacement: a clean REST API over a proper relational
schema, GST-correct billing math, and an assistant layer on top — built one
focused hour a day, in public.

## Stack

| Layer    | Technology                                             |
|----------|--------------------------------------------------------|
| Backend  | Python 3.12, FastAPI, SQLAlchemy 2.0, Pydantic v2      |
| Database | PostgreSQL (SQLite for zero-setup local development)   |
| Frontend | React + TypeScript (Vite)                              |
| Tests    | pytest + FastAPI TestClient                            |
| Tooling  | Ruff (lint/format), Docker Compose                     |

## Architecture

Layered, dependency-inverted backend — each layer only talks to the one
below it:

```
HTTP request
    │
    ▼
api/            FastAPI routers — validation, status codes, response shape
    │
    ▼
services/       Business rules — GST breakup, stock movement, dues
    │
    ▼
repositories/   Data access — the only layer that queries the database
    │
    ▼
models/         SQLAlchemy ORM models (parties, items, ledger entries)
```

Cross-cutting concerns live in `core/` (settings, database session,
exceptions, logging). Request/response contracts live in `schemas/`
(Pydantic), kept separate from ORM models so the API can evolve
independently of the database.

See [`docs/architecture.md`](docs/architecture.md) for the full design and
[`docs/api.md`](docs/api.md) for the endpoint reference. Interactive API
docs are served at `/docs` (Swagger UI) when the backend is running.

## Repository layout

```
.
├── backend/
│   ├── app/
│   │   ├── api/v1/        # Route handlers (parties, items, entries, ...)
│   │   ├── core/          # Settings, database, exceptions
│   │   ├── models/        # SQLAlchemy ORM models
│   │   ├── schemas/       # Pydantic request/response schemas
│   │   ├── services/      # Business logic (GST, stock, assistant)
│   │   ├── repositories/  # Database queries
│   │   ├── main.py        # FastAPI application factory
│   │   └── seed.py        # Dummy demo data loader
│   ├── tests/             # pytest suite
│   ├── Dockerfile
│   ├── pyproject.toml
│   └── requirements.txt
├── frontend/              # React + TypeScript dashboard (Vite)
├── docs/                  # Architecture, API reference, roadmap
└── docker-compose.yml     # PostgreSQL + backend for local development
```

## Quick start (backend, zero setup)

```bash
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt
python -m app.seed            # load dummy demo data (SQLite by default)
uvicorn app.main:app --reload
```

Then open <http://localhost:8000/docs>. All data routes need a login —
the seed creates demo users (fictional, local only):

| Email | Password | Role |
|-------|----------|------|
| admin@demo.example.com | admin-demo-123 | admin |
| staff@demo.example.com | staff-demo-123 | staff |
| accountant@demo.example.com | accountant-demo-123 | accountant |

`POST /api/v1/auth/login` returns a JWT; send it as
`Authorization: Bearer <token>`. Then try:

- `GET /api/v1/dashboard/summary` — stock value, dues, today's sales
- `POST /api/v1/assistant/query` with
  `{"question": "What sold the most this month?"}`
- `GET /api/v1/entries/{id}/invoice.pdf` — GST tax invoice download

Schema changes go through Alembic: `alembic upgrade head`
(config in `backend/alembic.ini`, revisions in `backend/migrations/`).
The assistant uses an LLM only when `LLM_PROVIDER=openai_compatible` and
`LLM_API_KEY` are set in `.env`; otherwise it answers rule-based, offline.

## Quick start (Docker + PostgreSQL)

```bash
docker compose up --build
```

The API is served on <http://localhost:8000>.

## Tests

```bash
cd backend
python -m pytest
```

## GST model

Billing is GST-compliant only. Every item carries an HSN code and GST rate;
every ledger entry stores the tax breakup. If the party's state matches the
business state, tax is split into **CGST + SGST**; otherwise it is charged
as **IGST**. Party GSTINs are format-validated on creation.

## Roadmap

- [x] Phase 1 — FastAPI + database CRUD: parties, items, entries, stock
- [x] Phase 1 — GST breakup (CGST/SGST vs IGST), dashboard summary
- [x] Phase 1 — Natural-language query endpoint (rule-based intent parser)
- [x] Phase 2 — JWT auth with admin/staff/accountant roles, Alembic migrations
- [x] Phase 2 — GST invoice PDF download, login-protected React dashboard
- [x] Phase 2 — LLM-ready assistant provider (env key, rule-based fallback)
- [x] Phase 3 — Reports: monthly GST summary, receivables ageing, sales by item
- [x] Phase 3 — Frontend entry/party/item creation forms (purchase-import flow)
- [x] Phase 3 — Deploy config (Render blueprint + Vercel) and GitHub Actions CI
- [ ] Phase 2 — Deployed public demo with dummy data (config ready, deploy pending)
- [ ] Phase 3 — Invoice draft generation, document-to-entry extraction
      with human approval, evaluation set

See [`docs/roadmap.md`](docs/roadmap.md) for detail.

## Screenshots

<!-- Add dashboard and reports screenshots under docs/screenshots/. -->
<!-- ![Dashboard](docs/screenshots/dashboard.png) -->
<!-- ![Reports](docs/screenshots/reports.png) -->

_Screenshots: dashboard, entry form, and reports._

## Status

🚧 In progress — built in public, one focused hour a day, by
[Prince Garg](https://github.com/PrinceGarg23) with Chief as coding partner.

## Phase 4 — phone-first

- Mobile-first responsive UI: bottom navigation on phones, top nav on
  desktop, bill/party/item/report lists as cards, 44px touch targets,
  no horizontal scroll at 360px.
- PWA: installable (`manifest.webmanifest` + service worker offline
  shell; API data is never cached).
- Payment recording, party/item search, bill detail, edit/delete with
  confirmation. Bill amounts stay immutable; deleting a bill reverses
  its stock movement.
- `VITE_API_BASE_URL` deploy wiring (see `docs/deployment.md`).

## Ship-ready

- Production hardening: security headers, request IDs, login rate
  limiting, restricted CORS, clean error responses, liveness (`/health`)
  and readiness (`/ready`) probes, API docs disabled in production.
- CSV export/import for parties, products and invoices (admin import,
  duplicates skipped, per-row error report) — also the backup path.
- Multi-line invoice entry, dashboard date-range filters, invoice
  search/filter, toast notifications, loading skeletons, accessibility
  pass (skip link, aria labels/live regions, focus states).
- Launch steps: [`docs/ship-checklist.md`](docs/ship-checklist.md).

## Real-shop ready

- **Settings page**: business profile (name, GSTIN, address, phone, email,
  state code) stored in the database and printed on invoice PDFs; the
  state code also drives the CGST/SGST vs IGST split.
- **Team & access (admin)**: create users, assign admin/staff/accountant
  roles, deactivate/reactivate logins, reset passwords — with lock-out
  guards (you cannot deactivate/demote yourself or the last admin).
- **Audit log (admin)**: every bill/party/product/user/settings change,
  payment, stock adjustment, password reset and demo reset is recorded
  with who did it and when.
- **Stock adjustments**: signed corrections with reason (damage, count
  correction, opening stock, sample, other); per-product reorder level
  drives low-stock alerts on the dashboard.
- **Print & share**: print-friendly tax invoice view plus a WhatsApp
  share link (wa.me) with an invoice summary — the PDF downloads for
  attaching in the chat.
- **Demo mode**: banner while sample data is active; admins can reset
  demo data to the seed. Reset is refused once demo mode is off, so real
  records cannot be wiped by it.

## Accounts complete

- **Expenses module**: rent, salary, transport, packing, utilities,
  marketing, maintenance and other categories with payment mode, monthly
  summary with category breakup, and a dashboard widget.
- **Payments ledger**: every receipt from a customer and payment to a
  supplier is recorded with date, mode (cash/UPI/bank/cheque/card) and
  reference; filter by party, date, direction and mode with
  money-in/out totals. Recording a payment on a bill writes the ledger row.
- **GST filing reports**: GSTR-1 style outward register (B2B/B2C split,
  place of supply, HSN summary) and GSTR-3B style summary (output tax,
  input credit, net payable by head), both with CSV export for the
  accountant. Information only — reconcile before filing.
- **Party statement**: dated bills/payments with running balance, print
  view, PDF download, and a WhatsApp outstanding-balance reminder link.
- **Profit estimate**: monthly sales − cost of goods (purchase price) −
  expenses, with gross/net margins.
- **Global search + keyboard shortcuts**: Ctrl/Cmd+K searches parties,
  products, invoices and expenses; Alt+1–7 switches views on desktop.

## Inventory plus

- Purchase orders to suppliers; goods receipt converts received quantities
  into a purchase bill (GST + stock) and tracks partial receipts.
- Credit notes (sales returns) and debit notes (purchase returns) with GST
  reversal, stock correction, and balance adjustment against the original bill.
- Printable barcode/SKU label sheet with per-product copy counts.
- Daily closing report: sales, purchases, receipts, payments, expenses,
  notes, and net cash by payment mode.
- Assistant answers expenses, profit, and GST payable questions.
- Deployment: recommended free stack is Vercel (frontend) + Render free
  (backend) + Neon free PostgreSQL (non-expiring) — step-by-step in
  [`docs/deployment.md`](docs/deployment.md).
