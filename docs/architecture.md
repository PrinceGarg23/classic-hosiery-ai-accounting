# Architecture

## Overview

The system is a classic layered web application. The backend exposes a
versioned REST API (`/api/v1/...`); the frontend is a React SPA that consumes
it; the assistant layer answers natural-language questions by calling the
same services the REST API uses — never by querying the database directly
and never by inventing numbers.

## Backend layers

| Layer          | Responsibility                                            | May import        |
|----------------|-----------------------------------------------------------|-------------------|
| `api/v1`       | HTTP concerns: routing, status codes, pagination          | services, schemas |
| `services`     | Business rules: GST breakup, stock movement, dues, intents| repositories      |
| `repositories` | All SQLAlchemy queries; no business rules                 | models            |
| `models`       | ORM table definitions                                     | core.database     |
| `schemas`      | Pydantic API contracts (separate from ORM models)         | —                 |
| `core`         | Settings, DB session, exceptions, logging                 | —                 |

Rules that keep the codebase maintainable:

1. **Routers never query the database.** They validate input, call one
   service method, and shape the response.
2. **Services never see HTTP.** They raise domain exceptions
   (`NotFoundError`, `ConflictError`, `ValidationError`) which the API layer
   maps to status codes in one place (`app/main.py`).
3. **Money is `Decimal`** end to end — `Numeric(12, 2)` columns, `Decimal`
   in schemas and services, rounded half-up to paise.
4. **Stock moves only through entries.** Creating a sale entry decrements
   stock; a purchase entry increments it. There is no endpoint that edits
   stock directly, so stock always reconciles with the ledger.

## Data model

```
parties ──< ledger_entries ──< entry_lines >── items
```

- **parties** — customers and suppliers (`party_type`: customer / supplier /
  both), GSTIN, state code, opening balance.
- **items** — SKU, category, HSN code, GST rate, unit, purchase/sale price,
  current stock quantity.
- **ledger_entries** — one sale or purchase bill: party, date, invoice
  number, subtotal, CGST/SGST/IGST breakup, total, amount paid, status
  (paid / partial / unpaid — derived from `amount_paid` vs `total`).
- **entry_lines** — line items of a bill with quantity, unit price, GST rate
  and line total; price and rate are snapshotted so historical bills never
  change when item master data changes.

## GST logic

`services/gst_service.py` is the single place tax is computed:

- Line taxable value = quantity × unit price.
- If `party.state_code == settings.business_state_code` → CGST = SGST =
  half the GST rate each; otherwise IGST = full rate.
- Amounts are rounded half-up to 2 decimals per entry.

GSTINs are validated against the standard 15-character format in the
Pydantic schema layer.

## Assistant layer

`POST /api/v1/assistant/query` accepts a plain-language question (English or
Hinglish). Phase 1 uses a deterministic intent parser
(`services/assistant_service.py`) mapping questions to structured queries:
top-selling item, low stock, outstanding dues (receivables), sales summary.
Phase 2 replaces the parser with LLM tool-calling over the **same** service
methods, so answers stay grounded in real numbers.

## Configuration

All configuration is environment-driven via `core/config.py`
(pydantic-settings). Defaults are safe for local development (SQLite);
production sets `DATABASE_URL` to PostgreSQL. Secrets never live in code —
see `.env.example`.

## Testing

`backend/tests/` uses pytest with an isolated in-memory SQLite database and
FastAPI's `TestClient`, covering CRUD, GSTIN validation, intra/inter-state
GST breakup, stock movement, dashboard aggregates and assistant intents.

## Phase 2 additions

- **Auth**: `core/security.py` (PBKDF2 password hashing + JWT),
  `services/auth_service.py`, role guards in `api/deps.py`
  (`get_current_user`, `require_roles`). Routers are protected in
  `api/v1/router.py`; only health + login are public.
- **Migrations**: Alembic (`backend/migrations/`), URL from settings,
  initial revision covers parties/items/entries/users.
- **Invoice PDF**: `services/invoice_service.py` (ReportLab), brand
  colours from `core/constants.py`, header from settings.
- **LLM abstraction**: `services/llm_provider.py` — a provider only
  classifies intent; numbers always come from structured queries.
  No key configured means rule-based, offline, zero network.
