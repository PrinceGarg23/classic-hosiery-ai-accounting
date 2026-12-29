"""Accounts-complete: expenses, payments ledger, GST reports, profit,
party statement/reminder, global search."""

from datetime import date
from decimal import Decimal

from fastapi.testclient import TestClient


def _sale(client: TestClient, party: dict, item: dict, **overrides) -> dict:
    payload = {
        "entry_type": "sale",
        "party_id": party["id"],
        "entry_date": date.today().isoformat(),
        "invoice_number": "ACC-INV-001",
        "lines": [{"item_id": item["id"], "quantity": 100, "unit_price": "45.00"}],
    }
    payload.update(overrides)
    response = client.post("/api/v1/entries", json=payload)
    assert response.status_code == 201, response.text
    return response.json()


def test_expense_crud_and_monthly_summary(client: TestClient) -> None:
    today = date.today()
    created = client.post(
        "/api/v1/expenses",
        json={
            "category": "rent",
            "expense_date": today.isoformat(),
            "amount": "15000.00",
            "payment_mode": "bank_transfer",
            "vendor_name": "Demo Landlord",
        },
    )
    assert created.status_code == 201, created.text
    expense_id = created.json()["id"]
    client.post(
        "/api/v1/expenses",
        json={
            "category": "transport",
            "expense_date": today.isoformat(),
            "amount": "850.00",
        },
    )
    summary = client.get("/api/v1/expenses/summary").json()
    assert Decimal(summary["total_amount"]) == Decimal("15850.00")
    assert summary["expense_count"] == 2
    categories = {row["category"]: row for row in summary["by_category"]}
    assert Decimal(categories["rent"]["amount"]) == Decimal("15000.00")

    listed = client.get("/api/v1/expenses?category=rent").json()
    assert len(listed) == 1
    updated = client.patch(f"/api/v1/expenses/{expense_id}", json={"amount": "15500.00"})
    assert Decimal(updated.json()["amount"]) == Decimal("15500.00")
    assert client.delete(f"/api/v1/expenses/{expense_id}").status_code == 204
    assert client.get("/api/v1/expenses?category=rent").json() == []


def test_payments_ledger_records_mode_and_filters(
    client: TestClient, delhi_party: dict, socks_item: dict
) -> None:
    entry = _sale(
        client,
        delhi_party,
        socks_item,
        amount_paid="1000.00",
        payment_mode="upi",
        payment_reference="UPI-REF-1",
    )
    paid = client.post(
        f"/api/v1/entries/{entry['id']}/payments",
        json={"amount": "500.00", "mode": "cash"},
    )
    assert paid.status_code == 200, paid.text

    ledger = client.get("/api/v1/payments").json()
    assert Decimal(ledger["total_receipts"]) == Decimal("1500.00")
    assert Decimal(ledger["total_payments"]) == Decimal("0.00")
    assert len(ledger["rows"]) == 2
    assert ledger["rows"][0]["party_name"] == delhi_party["name"]

    upi_only = client.get("/api/v1/payments?mode=upi").json()
    assert len(upi_only["rows"]) == 1
    assert upi_only["rows"][0]["reference"] == "UPI-REF-1"

    by_party = client.get(f"/api/v1/payments?party_id={delhi_party['id']}").json()
    assert len(by_party["rows"]) == 2
    wrong_party = client.get("/api/v1/payments?party_id=99999").json()
    assert wrong_party["rows"] == []


def test_gstr1_gstr3b_and_csv(client: TestClient, delhi_party: dict, socks_item: dict) -> None:
    _sale(client, delhi_party, socks_item)  # 100 x 45 = 4500 taxable, 5% GST = 225
    gstr1 = client.get("/api/v1/reports/gstr1").json()
    assert gstr1["invoice_count"] == 1
    assert Decimal(gstr1["b2b_taxable_value"]) == Decimal("4500.00")  # party has GSTIN
    assert Decimal(gstr1["total_tax"]) == Decimal("225.00")
    assert gstr1["rows"][0]["supply_type"] == "B2B"
    assert gstr1["hsn_summary"][0]["hsn_code"] == "6115"

    csv_response = client.get("/api/v1/reports/gstr1.csv")
    assert csv_response.status_code == 200
    assert "ACC-INV-001" in csv_response.text
    assert "invoice_date" in csv_response.text.splitlines()[0]

    gstr3b = client.get("/api/v1/reports/gstr3b").json()
    assert Decimal(gstr3b["outward"]["total_tax"]) == Decimal("225.00")
    assert Decimal(gstr3b["net_tax_payable"]) == Decimal("225.00")
    assert Decimal(gstr3b["net_cgst_payable"]) == Decimal("112.50")
    assert client.get("/api/v1/reports/gstr3b.csv").status_code == 200


def test_profit_estimate(client: TestClient, delhi_party: dict, socks_item: dict) -> None:
    _sale(client, delhi_party, socks_item)  # sales 4500, COGS 100 x 28 = 2800
    client.post(
        "/api/v1/expenses",
        json={
            "category": "packing",
            "expense_date": date.today().isoformat(),
            "amount": "200.00",
        },
    )
    profit = client.get("/api/v1/reports/profit").json()
    assert Decimal(profit["sales_taxable_value"]) == Decimal("4500.00")
    assert Decimal(profit["cost_of_goods_sold"]) == Decimal("2800.00")
    assert Decimal(profit["gross_profit"]) == Decimal("1700.00")
    assert Decimal(profit["net_profit_estimate"]) == Decimal("1500.00")


def test_party_statement_reminder_and_pdf(
    client: TestClient, delhi_party: dict, socks_item: dict
) -> None:
    entry = _sale(client, delhi_party, socks_item, amount_paid="1000.00")
    client.post(f"/api/v1/entries/{entry['id']}/payments", json={"amount": "725.00"})
    statement = client.get(f"/api/v1/reports/party-statement/{delhi_party['id']}").json()
    # Bill total 4725, paid 1725, closing 3000.
    assert Decimal(statement["closing_balance"]) == Decimal("3000.00")
    assert Decimal(statement["rows"][-1]["balance"]) == Decimal("3000.00")

    reminder = client.get(f"/api/v1/reports/party-statement/{delhi_party['id']}/reminder").json()
    assert Decimal(reminder["outstanding_amount"]) == Decimal("3000.00")
    assert reminder["whatsapp_url"].startswith("https://wa.me/")

    pdf = client.get(f"/api/v1/reports/party-statement/{delhi_party['id']}/statement.pdf")
    assert pdf.status_code == 200
    assert pdf.content.startswith(b"%PDF")


def test_global_search(client: TestClient, delhi_party: dict, socks_item: dict) -> None:
    _sale(client, delhi_party, socks_item)
    client.post(
        "/api/v1/expenses",
        json={
            "category": "transport",
            "expense_date": date.today().isoformat(),
            "amount": "300.00",
            "vendor_name": "Searchable Transport",
        },
    )
    result = client.get("/api/v1/search?q=Demo").json()
    assert any(hit["id"] == delhi_party["id"] for hit in result["parties"])
    invoice_hits = client.get("/api/v1/search?q=ACC-INV").json()
    assert len(invoice_hits["entries"]) == 1
    expense_hits = client.get("/api/v1/search?q=Searchable").json()
    assert len(expense_hits["expenses"]) == 1
    assert client.get("/api/v1/search?q=x").json()["parties"] == []


def test_dashboard_includes_expenses(client: TestClient) -> None:
    client.post(
        "/api/v1/expenses",
        json={
            "category": "utilities",
            "expense_date": date.today().isoformat(),
            "amount": "999.00",
        },
    )
    summary = client.get("/api/v1/dashboard/summary").json()
    assert Decimal(summary["expenses_this_month"]) == Decimal("999.00")
    assert Decimal(summary["expenses_in_range"]) == Decimal("999.00")
