"""Phase 3 report endpoints: GST summary, ageing, sales by item."""

from datetime import date, timedelta
from decimal import Decimal


def _sale(client, party, item, qty=100, price="45.00", paid="0", days_ago=0):
    response = client.post(
        "/api/v1/entries",
        json={
            "entry_type": "sale",
            "party_id": party["id"],
            "entry_date": str(date.today() - timedelta(days=days_ago)),
            "amount_paid": paid,
            "lines": [{"item_id": item["id"], "quantity": qty, "unit_price": price}],
        },
    )
    assert response.status_code == 201, response.text
    return response.json()


def _purchase(client, party, item, qty=100, price="28.00"):
    response = client.post(
        "/api/v1/entries",
        json={
            "entry_type": "purchase",
            "party_id": party["id"],
            "entry_date": str(date.today()),
            "lines": [{"item_id": item["id"], "quantity": qty, "unit_price": price}],
        },
    )
    assert response.status_code == 201, response.text
    return response.json()


def test_gst_summary_output_minus_input(client, delhi_party, socks_item):
    _sale(client, delhi_party, socks_item)  # taxable 4500, tax 225 (112.5+112.5)
    _purchase(client, delhi_party, socks_item)  # taxable 2800, tax 140
    today = date.today()
    body = client.get(f"/api/v1/reports/gst-summary?year={today.year}&month={today.month}").json()
    assert body["sales"]["bill_count"] == 1
    assert Decimal(body["sales"]["total_tax"]) == Decimal("225.00")
    assert Decimal(body["purchases"]["total_tax"]) == Decimal("140.00")
    assert Decimal(body["net_tax_payable"]) == Decimal("85.00")


def test_gst_summary_empty_month_is_zero(client):
    body = client.get("/api/v1/reports/gst-summary?year=2020&month=1").json()
    assert body["sales"]["bill_count"] == 0
    assert Decimal(body["net_tax_payable"]) == Decimal("0.00")


def test_party_ledger_ageing_buckets(client, delhi_party, socks_item):
    _sale(client, delhi_party, socks_item, days_ago=5)  # 4725 due, 0-30 bucket
    _sale(client, delhi_party, socks_item, days_ago=45, paid="4725.00")  # paid, ignored
    _sale(client, delhi_party, socks_item, qty=10, days_ago=100)  # 472.50, 90+ bucket
    body = client.get("/api/v1/reports/party-ledger").json()
    assert Decimal(body["total_balance_due"]) == Decimal("5197.50")
    row = body["rows"][0]
    assert row["party_name"] == delhi_party["name"]
    buckets = {b["label"]: Decimal(b["amount"]) for b in row["buckets"]}
    assert buckets["0-30 days"] == Decimal("4725.00")
    assert buckets["90+ days"] == Decimal("472.50")
    assert buckets["31-60 days"] == Decimal("0.00")


def test_sales_by_item_period(client, delhi_party, socks_item):
    _sale(client, delhi_party, socks_item, qty=100)
    _sale(client, delhi_party, socks_item, qty=50, days_ago=60)
    today = date.today()
    body = client.get(f"/api/v1/reports/sales-by-item?start_date={today}&end_date={today}").json()
    assert body["total_quantity"] == 100
    assert Decimal(body["total_taxable_revenue"]) == Decimal("4500.00")
    assert body["rows"][0]["sku"] == socks_item["sku"]


def test_sales_by_item_rejects_inverted_range(client):
    response = client.get("/api/v1/reports/sales-by-item?start_date=2026-02-01&end_date=2026-01-01")
    assert response.status_code == 422


def test_reports_require_auth(raw_client):
    assert raw_client.get("/api/v1/reports/gst-summary").status_code == 401
