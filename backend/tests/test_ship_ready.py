"""Ship-ready tests: hardening, CSV exchange, filters, date ranges."""

from fastapi.testclient import TestClient


def test_security_headers_and_request_id(client: TestClient) -> None:
    response = client.get("/health")
    assert response.headers["x-content-type-options"] == "nosniff"
    assert response.headers["x-frame-options"] == "DENY"
    assert response.headers["x-request-id"]


def test_readiness_reports_database(client: TestClient) -> None:
    response = client.get("/ready")
    assert response.status_code in (200, 503)
    assert "database" in response.json()


def test_login_rate_limit(raw_client: TestClient) -> None:
    last = None
    for _ in range(12):
        last = raw_client.post(
            "/api/v1/auth/login",
            json={"email": "nobody@test.example.com", "password": "wrong-password"},
        )
    assert last is not None
    assert last.status_code == 429
    assert last.headers.get("retry-after")


def test_validation_error_is_readable(client: TestClient) -> None:
    response = client.post("/api/v1/parties", json={"name": ""})
    assert response.status_code == 422
    assert "name" in response.json()["detail"]


def test_csv_export_import_round_trip(
    client: TestClient, delhi_party: dict, socks_item: dict
) -> None:
    parties_csv = client.get("/api/v1/data/export/parties.csv")
    assert parties_csv.status_code == 200
    assert "Demo Customer Delhi" in parties_csv.text

    # Re-importing the same file skips duplicates.
    again = client.post(
        "/api/v1/data/import/parties",
        content=parties_csv.text,
        headers={"Content-Type": "text/csv"},
    )
    assert again.status_code == 200
    assert again.json()["created"] == 0
    assert again.json()["skipped"] >= 1

    new_party = (
        "name,party_type,gstin,phone,city,state_code,address,opening_balance\n"
        "CSV Imported Traders,customer,,9999999999,Delhi,07,,0\n"
        ",customer,,,,,,\n"
    )
    imported = client.post(
        "/api/v1/data/import/parties",
        content=new_party,
        headers={"Content-Type": "text/csv"},
    )
    body = imported.json()
    assert body["created"] == 1
    assert body["errors"]

    items_csv = client.get("/api/v1/data/export/items.csv")
    assert "SOC-TEST-01" in items_csv.text


def test_csv_import_entries_multi_line(
    client: TestClient, delhi_party: dict, socks_item: dict
) -> None:
    csv_text = (
        "entry_type,entry_date,invoice_number,party_name,party_gstin,item_sku,"
        "quantity,unit_price,amount_paid,notes\n"
        "sale,2026-12-20,CSV-1,Demo Customer Delhi,07ABCDE1234F1Z5,SOC-TEST-01,10,45,0,Imported\n"
        "sale,2026-12-20,CSV-1,Demo Customer Delhi,07ABCDE1234F1Z5,SOC-TEST-01,5,45,0,Imported\n"
    )
    response = client.post(
        "/api/v1/data/import/entries",
        content=csv_text,
        headers={"Content-Type": "text/csv"},
    )
    assert response.status_code == 200
    assert response.json()["created"] == 1

    entries = client.get("/api/v1/entries", params={"search": "CSV-1"}).json()
    assert len(entries) == 1
    assert len(entries[0]["lines"]) == 2

    # Same invoice again: skipped, not duplicated.
    again = client.post(
        "/api/v1/data/import/entries",
        content=csv_text,
        headers={"Content-Type": "text/csv"},
    )
    assert again.json()["skipped"] == 1

    exported = client.get("/api/v1/data/export/entries.csv")
    assert "CSV-1" in exported.text


def test_entry_search_and_filters(client: TestClient, delhi_party: dict, socks_item: dict) -> None:
    client.post(
        "/api/v1/entries",
        json={
            "entry_type": "sale",
            "party_id": delhi_party["id"],
            "entry_date": "2026-12-15",
            "invoice_number": "INV-FILTER-1",
            "amount_paid": "0",
            "lines": [{"item_id": socks_item["id"], "quantity": 2, "unit_price": "45"}],
        },
    )
    by_search = client.get("/api/v1/entries", params={"search": "filter-1"}).json()
    assert len(by_search) == 1
    by_party = client.get("/api/v1/entries", params={"search": "Demo Customer"}).json()
    assert len(by_party) == 1
    unpaid = client.get("/api/v1/entries", params={"status": "unpaid"}).json()
    assert len(unpaid) == 1
    paid = client.get("/api/v1/entries", params={"status": "paid"}).json()
    assert paid == []
    in_range = client.get(
        "/api/v1/entries", params={"date_from": "2026-12-01", "date_to": "2026-12-31"}
    ).json()
    assert len(in_range) == 1
    out_range = client.get(
        "/api/v1/entries", params={"date_from": "2026-11-01", "date_to": "2026-11-30"}
    ).json()
    assert out_range == []
    bad_range = client.get(
        "/api/v1/entries", params={"date_from": "2026-12-31", "date_to": "2026-12-01"}
    )
    assert bad_range.status_code == 422


def test_dashboard_date_range(client: TestClient, delhi_party: dict, socks_item: dict) -> None:
    client.post(
        "/api/v1/entries",
        json={
            "entry_type": "sale",
            "party_id": delhi_party["id"],
            "entry_date": "2026-12-15",
            "invoice_number": "INV-RANGE-1",
            "lines": [{"item_id": socks_item["id"], "quantity": 10, "unit_price": "100"}],
        },
    )
    summary = client.get(
        "/api/v1/dashboard/summary",
        params={"date_from": "2026-12-01", "date_to": "2026-12-31"},
    ).json()
    assert float(summary["sales_in_range"]) == 1050.0  # 1000 + 5% GST
    assert float(summary["purchases_in_range"]) == 0.0
    bad = client.get(
        "/api/v1/dashboard/summary",
        params={"date_from": "2026-12-31", "date_to": "2026-12-01"},
    )
    assert bad.status_code == 422
