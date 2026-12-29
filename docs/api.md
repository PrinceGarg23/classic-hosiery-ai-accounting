# API reference

Base URL (local): `http://localhost:8000` · Interactive docs: `/docs`

All endpoints are versioned under `/api/v1`. List endpoints accept
`?skip=0&limit=50` pagination. Errors return
`{"detail": "<message>"}` with 404 (not found), 409 (conflict, e.g.
duplicate SKU or insufficient stock) or 422 (validation).

## Health

| Method | Path          | Description              |
|--------|---------------|--------------------------|
| GET    | `/health`     | Liveness probe           |
| GET    | `/api/v1/health` | Versioned liveness probe |

## Parties

| Method | Path                     | Description                          |
|--------|--------------------------|--------------------------------------|
| POST   | `/api/v1/parties`        | Create a customer/supplier           |
| GET    | `/api/v1/parties`        | List parties (`?party_type=customer`)|
| GET    | `/api/v1/parties/{id}`   | Get one party                        |
| PATCH  | `/api/v1/parties/{id}`   | Update a party                       |
| DELETE | `/api/v1/parties/{id}`   | Delete a party                       |

Party fields: `name`, `party_type` (`customer` | `supplier` | `both`),
`gstin` (optional, format-validated), `phone`, `city`, `state_code`
(two digits, drives CGST/SGST vs IGST), `address`, `opening_balance`.

## Items

| Method | Path                   | Description                     |
|--------|------------------------|---------------------------------|
| POST   | `/api/v1/items`        | Create an item (unique `sku`)   |
| GET    | `/api/v1/items`        | List items (`?category=socks`)  |
| GET    | `/api/v1/items/{id}`   | Get one item                    |
| PATCH  | `/api/v1/items/{id}`   | Update an item                  |
| DELETE | `/api/v1/items/{id}`   | Delete an item                  |
| GET    | `/api/v1/items/low-stock?threshold=50` | Items at/below threshold |

Item fields: `sku`, `name`, `category`, `hsn_code`, `gst_rate` (percent),
`unit` (e.g. `pair`, `dozen`, `piece`), `purchase_price`, `sale_price`,
`stock_quantity`.

## Ledger entries (sale / purchase bills)

| Method | Path                     | Description                              |
|--------|--------------------------|------------------------------------------|
| POST   | `/api/v1/entries`        | Create a bill; adjusts stock, computes GST |
| GET    | `/api/v1/entries`        | List bills (`?entry_type=sale`)          |
| GET    | `/api/v1/entries/{id}`   | Get one bill with lines                  |
| POST   | `/api/v1/entries/{id}/payments` | Record a payment against a bill   |

Create-entry payload:

```json
{
  "entry_type": "sale",
  "party_id": 1,
  "entry_date": "2026-12-29",
  "invoice_number": "INV-1001",
  "amount_paid": "0",
  "lines": [
    {"item_id": 1, "quantity": 100, "unit_price": "45.00"}
  ]
}
```

The response includes `subtotal`, `cgst_amount`, `sgst_amount`,
`igst_amount`, `total_amount`, `balance_due` and `status`
(`paid` | `partial` | `unpaid`). A sale that exceeds available stock is
rejected with 409 and nothing is written.

## Dashboard

| Method | Path                          | Description                          |
|--------|-------------------------------|--------------------------------------|
| GET    | `/api/v1/dashboard/summary`   | Totals: parties, items, stock value, receivables, payables, sales today / this month, low-stock count |

## Assistant

| Method | Path                       | Description                        |
|--------|----------------------------|------------------------------------|
| POST   | `/api/v1/assistant/query`  | Natural-language question → answer |

```json
{"question": "What sold the most this month?"}
```

```json
{
  "intent": "top_selling_item",
  "answer": "Best-selling item this month: Cotton Ankle Socks (Pack of 10) — 320 pair, ₹14,400.00 in sales.",
  "data": {"item_id": 1, "item_name": "...", "quantity_sold": 320, "revenue": "14400.00"}
}
```

Supported intents (Phase 1, rule-based): `top_selling_item`, `low_stock`,
`outstanding_dues`, `sales_summary`, `help`.

## Auth (Phase 2)

All routes except `GET /health` and `POST /api/v1/auth/login` require
`Authorization: Bearer <JWT>`.

| Method | Path | Notes |
|--------|------|-------|
| POST | `/api/v1/auth/login` | Email + password -> JWT + user |
| GET | `/api/v1/auth/me` | Current user |
| POST | `/api/v1/auth/users` | Create user (admin only) |
| GET | `/api/v1/auth/users` | List users (admin only) |
| GET | `/api/v1/entries/{id}/invoice.pdf` | GST tax invoice PDF |

Roles: `admin` (everything incl. user management), `staff`,
`accountant`. Assistant answers include a `provider` field
(`rule_based` unless an LLM key is configured).

## Reports (Phase 3)

All require auth. Money values are decimal strings.

| Method | Path | Notes |
|---|---|---|
| GET | `/reports/gst-summary?year=&month=` | Monthly output tax (sales) vs input credit (purchases), net payable. Defaults to current month. |
| GET | `/reports/party-ledger?entry_type=sale&as_of=` | Per-party outstanding balance with ageing buckets (0-30 / 31-60 / 61-90 / 90+ days). `entry_type=purchase` for supplier dues. |
| GET | `/reports/sales-by-item?start_date=&end_date=` | Item-wise quantity + taxable revenue, best sellers first. Defaults to current month. |

## Production hardening & data exchange

| Method | Path | Notes |
|---|---|---|
| GET | `/ready` | Readiness probe (database check), 503 when unavailable |
| GET | `/api/v1/data/export/parties.csv` | Parties CSV download (auth) |
| GET | `/api/v1/data/export/items.csv` | Products CSV download (auth) |
| GET | `/api/v1/data/export/entries.csv` | Invoices CSV, line-level (auth) |
| POST | `/api/v1/data/import/parties` | Import parties CSV body (admin; duplicates skipped) |
| POST | `/api/v1/data/import/items` | Import products CSV body (admin; duplicate SKUs skipped) |
| POST | `/api/v1/data/import/entries` | Import invoices CSV body (admin; grouped by invoice) |

- Security headers and `X-Request-ID` on every response; login is
  rate-limited per IP (`LOGIN_RATE_LIMIT_ATTEMPTS` / window env vars).
- `GET /api/v1/entries` filters: `search`, `entry_type`, `status`
  (`paid`/`partial`/`unpaid`), `date_from`, `date_to`, `party_id`.
- `GET /api/v1/dashboard/summary?date_from=&date_to=` adds
  `sales_in_range` and `purchases_in_range`.
- CSV import order: parties → products → invoices. Import returns
  `{created, skipped, errors[]}`; valid rows import even if others fail.

## Real-shop readiness

- `GET /api/v1/settings` — business profile (any signed-in user);
  `PATCH /api/v1/settings` — update profile / demo mode (admin).
  Profile is printed on invoice PDFs; state code drives GST split.
- `POST /api/v1/settings/demo/reset` — clear + reseed demo data
  (admin, demo mode must be on; users/settings/audit preserved).
- `PATCH /api/v1/auth/users/{id}` — name/role/is_active (admin);
  `POST /api/v1/auth/users/{id}/password` — set a new password (admin).
- `GET /api/v1/audit?entity_type=&action=&entity_id=` — audit trail,
  newest first (admin).
- `POST /api/v1/items/{id}/adjustments` — signed stock correction with
  reason; `GET /api/v1/items/{id}/adjustments` — adjustment history.
  Items carry `reorder_level`; dashboard summary includes
  `low_stock_items` alerts.
- `GET /api/v1/entries/{id}/share` — WhatsApp (wa.me) share link +
  invoice summary message.

## Accounts complete

| Method | Path | Notes |
| --- | --- | --- |
| POST/GET | `/expenses` | Create/list expenses; filters `category`, `date_from`, `date_to`, `search` |
| GET | `/expenses/summary?year=&month=` | Monthly total + category breakup |
| PATCH/DELETE | `/expenses/{id}` | Edit/delete an expense |
| GET | `/payments` | Payments ledger; filters `party_id`, `direction` (receipt/payment), `mode`, `date_from`, `date_to`; returns totals |
| GET | `/reports/gstr1?year=&month=` | GSTR-1 style outward register + HSN summary |
| GET | `/reports/gstr1.csv` | GSTR-1 CSV download |
| GET | `/reports/gstr3b?year=&month=` | GSTR-3B style summary, net payable by head |
| GET | `/reports/gstr3b.csv` | GSTR-3B CSV download |
| GET | `/reports/profit?year=&month=` | Sales − COGS − expenses estimate with margins |
| GET | `/reports/party-statement/{party_id}` | Statement rows with running balance |
| GET | `/reports/party-statement/{party_id}/statement.pdf` | Statement PDF |
| GET | `/reports/party-statement/{party_id}/reminder` | WhatsApp outstanding reminder link |
| GET | `/search?q=` | Global search: parties, products, invoices, expenses |

Recording a payment (`POST /entries/{id}/payments`) accepts `amount`,
`mode`, `payment_date`, `reference` and `notes`; creating a bill with
`amount_paid > 0` also writes the first ledger row (`payment_mode`,
`payment_date`, `payment_reference`).

## Inventory plus

| Method | Path | Notes |
| --- | --- | --- |
| POST/GET | `/purchase-orders` | Create/list purchase orders; filter `status` |
| POST | `/purchase-orders/{id}/receive` | Goods receipt → creates purchase bill (GST + stock in), returns `entry_id` |
| POST | `/purchase-orders/{id}/cancel` | Cancel an order with nothing received |
| POST/GET | `/notes` | Credit note (sales return) / debit note (purchase return); filter `note_type` |
| GET | `/product-labels?item_ids=1,2` | Barcode/SKU label data for the print sheet |
| GET | `/reports/daily-closing?closing_date=` | Daily closing: bills, receipts, payments, expenses, cash by mode |

Assistant intents now also include `expenses_summary`, `profit_summary`
and `gst_payable` (English or Hinglish questions; English answers).
