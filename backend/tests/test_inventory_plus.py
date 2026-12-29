"""Inventory-plus tests: purchase orders, notes, labels, closing, assistant."""

from datetime import date

TODAY = date.today().isoformat()


def _supplier(client):
    response = client.post(
        "/api/v1/parties",
        json={"name": "Demo Supplier", "party_type": "supplier", "state_code": "07"},
    )
    assert response.status_code == 201
    return response.json()


def _sale(client, party, item, quantity=10, price="100.00", paid="0.00"):
    response = client.post(
        "/api/v1/entries",
        json={
            "entry_type": "sale",
            "party_id": party["id"],
            "entry_date": TODAY,
            "invoice_number": "INV-PLUS-1",
            "amount_paid": paid,
            "lines": [{"item_id": item["id"], "quantity": quantity, "unit_price": price}],
        },
    )
    assert response.status_code == 201, response.text
    return response.json()


def test_purchase_order_goods_receipt_creates_purchase_bill(client, socks_item):
    supplier = _supplier(client)
    stock_before = client.get(f"/api/v1/items/{socks_item['id']}").json()["stock_quantity"]
    order = client.post(
        "/api/v1/purchase-orders",
        json={
            "party_id": supplier["id"],
            "order_date": TODAY,
            "reference": "PO-1",
            "lines": [{"item_id": socks_item["id"], "quantity": 100, "unit_price": "28.00"}],
        },
    )
    assert order.status_code == 201, order.text
    order = order.json()
    assert order["status"] == "ordered"
    assert order["total_amount"] == "2800.00"
    # Ordering alone must not move stock.
    assert client.get(f"/api/v1/items/{socks_item['id']}").json()["stock_quantity"] == stock_before

    line_id = order["lines"][0]["id"]
    receipt = client.post(
        f"/api/v1/purchase-orders/{order['id']}/receive",
        json={
            "receipt_date": TODAY,
            "invoice_number": "SUP-INV-1",
            "lines": [{"line_id": line_id, "quantity": 40}],
        },
    )
    assert receipt.status_code == 200, receipt.text
    result = receipt.json()
    assert result["purchase_order"]["status"] == "partially_received"
    assert result["purchase_order"]["lines"][0]["quantity_pending"] == 60
    bill = client.get(f"/api/v1/entries/{result['entry_id']}").json()
    assert bill["entry_type"] == "purchase"
    assert bill["subtotal"] == "1120.00"
    assert (
        client.get(f"/api/v1/items/{socks_item['id']}").json()["stock_quantity"]
        == stock_before + 40
    )

    # Over-receipt is rejected; receiving the rest completes the order.
    over = client.post(
        f"/api/v1/purchase-orders/{order['id']}/receive",
        json={"receipt_date": TODAY, "lines": [{"line_id": line_id, "quantity": 61}]},
    )
    assert over.status_code == 422
    rest = client.post(
        f"/api/v1/purchase-orders/{order['id']}/receive",
        json={"receipt_date": TODAY, "lines": [{"line_id": line_id, "quantity": 60}]},
    )
    assert rest.json()["purchase_order"]["status"] == "received"


def test_credit_note_returns_stock_and_reduces_receivable(client, delhi_party, socks_item):
    bill = _sale(client, delhi_party, socks_item)  # 10 x 100 + 5% GST = 1050
    assert bill["total_amount"] == "1050.00"
    stock_after_sale = client.get(f"/api/v1/items/{socks_item['id']}").json()["stock_quantity"]

    note = client.post(
        "/api/v1/notes",
        json={
            "note_type": "credit",
            "entry_id": bill["id"],
            "note_date": TODAY,
            "note_number": "CN-1",
            "reason": "Damaged pieces returned",
            "lines": [{"item_id": socks_item["id"], "quantity": 2}],
        },
    )
    assert note.status_code == 201, note.text
    note = note.json()
    assert note["subtotal"] == "200.00"
    assert note["total_amount"] == "210.00"  # GST reversed at original rate
    assert (
        client.get(f"/api/v1/items/{socks_item['id']}").json()["stock_quantity"]
        == stock_after_sale + 2
    )
    updated = client.get(f"/api/v1/entries/{bill['id']}").json()
    assert updated["balance_due"] == "840.00"

    # Returning more than sold (cumulatively) is rejected.
    too_many = client.post(
        "/api/v1/notes",
        json={
            "note_type": "credit",
            "entry_id": bill["id"],
            "note_date": TODAY,
            "lines": [{"item_id": socks_item["id"], "quantity": 9}],
        },
    )
    assert too_many.status_code == 422
    # Debit note against a sale bill is the wrong direction.
    wrong = client.post(
        "/api/v1/notes",
        json={
            "note_type": "debit",
            "entry_id": bill["id"],
            "note_date": TODAY,
            "lines": [{"item_id": socks_item["id"], "quantity": 1}],
        },
    )
    assert wrong.status_code == 422


def test_debit_note_purchase_return(client, socks_item):
    supplier = _supplier(client)
    purchase = client.post(
        "/api/v1/entries",
        json={
            "entry_type": "purchase",
            "party_id": supplier["id"],
            "entry_date": TODAY,
            "lines": [{"item_id": socks_item["id"], "quantity": 50, "unit_price": "28.00"}],
        },
    ).json()
    stock = client.get(f"/api/v1/items/{socks_item['id']}").json()["stock_quantity"]
    note = client.post(
        "/api/v1/notes",
        json={
            "note_type": "debit",
            "entry_id": purchase["id"],
            "note_date": TODAY,
            "lines": [{"item_id": socks_item["id"], "quantity": 5}],
        },
    )
    assert note.status_code == 201, note.text
    assert client.get(f"/api/v1/items/{socks_item['id']}").json()["stock_quantity"] == stock - 5
    assert client.get(f"/api/v1/entries/{purchase['id']}").json()["balance_due"] == "1323.00"


def test_product_labels(client, socks_item):
    labels = client.get("/api/v1/product-labels").json()
    assert labels and labels[0]["barcode_value"] == socks_item["sku"]
    one = client.get(f"/api/v1/product-labels?item_ids={socks_item['id']}").json()
    assert len(one) == 1 and one[0]["sale_price"] == "45.00"


def test_daily_closing_cash_summary(client, delhi_party, socks_item):
    _sale(client, delhi_party, socks_item, paid="500.00")
    expense = client.post(
        "/api/v1/expenses",
        json={
            "category": "transport",
            "expense_date": TODAY,
            "amount": "200.00",
            "payment_mode": "cash",
        },
    )
    assert expense.status_code == 201
    report = client.get(f"/api/v1/reports/daily-closing?closing_date={TODAY}").json()
    assert report["sales_count"] == 1
    assert report["sales_total"] == "1050.00"
    assert report["receipts_total"] == "500.00"
    assert report["expenses_total"] == "200.00"
    assert report["cash_in"] == "500.00"
    assert report["cash_out"] == "200.00"
    assert report["net_cash"] == "300.00"


def test_assistant_new_intents(client, delhi_party, socks_item):
    _sale(client, delhi_party, socks_item)
    client.post(
        "/api/v1/expenses",
        json={"category": "rent", "expense_date": TODAY, "amount": "1000.00"},
    )
    expenses = client.post(
        "/api/v1/assistant/query", json={"question": "How much kharcha this month?"}
    ).json()
    assert expenses["intent"] == "expenses_summary"
    assert expenses["data"]["total_amount"] == "1000.00"

    profit = client.post(
        "/api/v1/assistant/query", json={"question": "What is my profit this month?"}
    ).json()
    assert profit["intent"] == "profit_summary"
    # Sales 1000 - COGS 10x28=280 - expenses 1000 = -280 estimate.
    assert profit["data"]["net_profit_estimate"] == "-280.00"

    gst = client.post("/api/v1/assistant/query", json={"question": "GST kitna payable hai?"}).json()
    assert gst["intent"] == "gst_payable"
    assert gst["data"]["net_tax_payable"] == "50.00"
    assert "accountant" in gst["answer"]


def test_neon_database_url_normalised():
    from app.core.config import Settings

    settings = Settings(database_url="postgresql://user:pass@ep-x.neon.tech/db?sslmode=require")
    assert settings.database_url.startswith("postgresql+psycopg://")
    assert Settings(database_url="sqlite:///./x.db").database_url == "sqlite:///./x.db"
