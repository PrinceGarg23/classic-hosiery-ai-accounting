"""Ledger entry tests: GST breakup, stock movement, payments."""

from datetime import date

from fastapi.testclient import TestClient


def _sale_payload(party_id: int, item_id: int, quantity: int = 100) -> dict:
    return {
        "entry_type": "sale",
        "party_id": party_id,
        "entry_date": date.today().isoformat(),
        "invoice_number": "TEST-INV-1",
        "lines": [{"item_id": item_id, "quantity": quantity, "unit_price": "45.00"}],
    }


def test_intra_state_sale_cgst_sgst(
    client: TestClient, delhi_party: dict, socks_item: dict
) -> None:
    """Delhi-to-Delhi: 5% GST splits into CGST 2.5% + SGST 2.5%."""
    response = client.post(
        "/api/v1/entries", json=_sale_payload(delhi_party["id"], socks_item["id"])
    )
    assert response.status_code == 201
    bill = response.json()
    assert bill["subtotal"] == "4500.00"
    assert bill["cgst_amount"] == "112.50"
    assert bill["sgst_amount"] == "112.50"
    assert bill["igst_amount"] == "0.00"
    assert bill["total_amount"] == "4725.00"
    assert bill["status"] == "unpaid"
    assert bill["balance_due"] == "4725.00"


def test_inter_state_sale_igst(client: TestClient, up_party: dict, socks_item: dict) -> None:
    """Delhi-to-UP: full 5% charged as IGST, no CGST/SGST."""
    response = client.post("/api/v1/entries", json=_sale_payload(up_party["id"], socks_item["id"]))
    assert response.status_code == 201
    bill = response.json()
    assert bill["igst_amount"] == "225.00"
    assert bill["cgst_amount"] == "0.00"
    assert bill["sgst_amount"] == "0.00"
    assert bill["total_amount"] == "4725.00"


def test_sale_decrements_stock(client: TestClient, delhi_party: dict, socks_item: dict) -> None:
    """Stock drops by the sold quantity."""
    client.post("/api/v1/entries", json=_sale_payload(delhi_party["id"], socks_item["id"], 100))
    item = client.get(f"/api/v1/items/{socks_item['id']}").json()
    assert item["stock_quantity"] == 900


def test_oversell_rejected(client: TestClient, delhi_party: dict, socks_item: dict) -> None:
    """Selling more than stock is a 409 and writes nothing."""
    response = client.post(
        "/api/v1/entries", json=_sale_payload(delhi_party["id"], socks_item["id"], 5000)
    )
    assert response.status_code == 409
    item = client.get(f"/api/v1/items/{socks_item['id']}").json()
    assert item["stock_quantity"] == 1000


def test_purchase_increments_stock(client: TestClient, delhi_party: dict, socks_item: dict) -> None:
    """Purchase entry adds to stock."""
    payload = _sale_payload(delhi_party["id"], socks_item["id"], 50)
    payload["entry_type"] = "purchase"
    response = client.post("/api/v1/entries", json=payload)
    assert response.status_code == 201
    item = client.get(f"/api/v1/items/{socks_item['id']}").json()
    assert item["stock_quantity"] == 1050


def test_record_payment_updates_status(
    client: TestClient, delhi_party: dict, socks_item: dict
) -> None:
    """Partial then full payment moves status unpaid -> partial -> paid."""
    bill = client.post(
        "/api/v1/entries", json=_sale_payload(delhi_party["id"], socks_item["id"])
    ).json()
    partial = client.post(
        f"/api/v1/entries/{bill['id']}/payments", json={"amount": "2000.00"}
    ).json()
    assert partial["status"] == "partial"
    assert partial["balance_due"] == "2725.00"

    paid = client.post(f"/api/v1/entries/{bill['id']}/payments", json={"amount": "2725.00"}).json()
    assert paid["status"] == "paid"
    assert paid["balance_due"] == "0.00"


def test_overpayment_rejected(client: TestClient, delhi_party: dict, socks_item: dict) -> None:
    """Paying more than the balance due is a 422."""
    bill = client.post(
        "/api/v1/entries", json=_sale_payload(delhi_party["id"], socks_item["id"])
    ).json()
    response = client.post(f"/api/v1/entries/{bill['id']}/payments", json={"amount": "99999.00"})
    assert response.status_code == 422


def test_update_entry_notes_only(client, delhi_party, socks_item) -> None:
    """PATCH edits notes/invoice; amounts stay untouched."""
    bill = client.post(
        "/api/v1/entries", json=_sale_payload(delhi_party["id"], socks_item["id"], 10)
    ).json()
    updated = client.patch(
        f"/api/v1/entries/{bill['id']}", json={"notes": "Payment due in 15 days"}
    ).json()
    assert updated["notes"] == "Payment due in 15 days"
    assert updated["total_amount"] == bill["total_amount"]


def test_delete_sale_restores_stock(client, delhi_party, socks_item) -> None:
    """Deleting a sale bill puts the stock back."""
    bill = client.post(
        "/api/v1/entries", json=_sale_payload(delhi_party["id"], socks_item["id"], 100)
    ).json()
    assert client.delete(f"/api/v1/entries/{bill['id']}").status_code == 204
    item = client.get(f"/api/v1/items/{socks_item['id']}").json()
    assert item["stock_quantity"] == 1000
    assert client.get(f"/api/v1/entries/{bill['id']}").status_code == 404
