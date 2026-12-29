"""Real-shop readiness: users, audit, settings, stock, share, demo reset."""

from fastapi.testclient import TestClient


def _make_staff(client: TestClient) -> dict:
    response = client.post(
        "/api/v1/auth/users",
        json={
            "email": "staff2@test.example.com",
            "full_name": "Staff Two",
            "password": "staff-pass-123",
            "role": "staff",
        },
    )
    assert response.status_code == 201
    return response.json()


def _login(raw_client: TestClient, email: str, password: str) -> dict:
    response = raw_client.post("/api/v1/auth/login", json={"email": email, "password": password})
    assert response.status_code == 200
    return response.json()


def test_admin_manages_users_role_deactivate_password(
    client: TestClient, raw_client: TestClient
) -> None:
    staff = _make_staff(client)
    # Role assignment.
    response = client.patch(f"/api/v1/auth/users/{staff['id']}", json={"role": "accountant"})
    assert response.status_code == 200 and response.json()["role"] == "accountant"
    # Password reset works for login.
    response = client.post(
        f"/api/v1/auth/users/{staff['id']}/password",
        json={"new_password": "new-staff-pass-456"},
    )
    assert response.status_code == 200
    _login(raw_client, "staff2@test.example.com", "new-staff-pass-456")
    # Deactivation blocks login.
    response = client.patch(f"/api/v1/auth/users/{staff['id']}", json={"is_active": False})
    assert response.status_code == 200 and response.json()["is_active"] is False
    response = raw_client.post(
        "/api/v1/auth/login",
        json={"email": "staff2@test.example.com", "password": "new-staff-pass-456"},
    )
    assert response.status_code == 401


def test_admin_cannot_deactivate_or_demote_self(client: TestClient) -> None:
    me = client.get("/api/v1/auth/me").json()
    assert (
        client.patch(f"/api/v1/auth/users/{me['id']}", json={"is_active": False}).status_code == 422
    )
    assert client.patch(f"/api/v1/auth/users/{me['id']}", json={"role": "staff"}).status_code == 422


def test_staff_cannot_manage_users_or_read_audit(
    client: TestClient, raw_client: TestClient
) -> None:
    _make_staff(client)
    token = _login(raw_client, "staff2@test.example.com", "staff-pass-123")["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    assert raw_client.get("/api/v1/auth/users", headers=headers).status_code == 403
    assert raw_client.get("/api/v1/audit", headers=headers).status_code == 403
    assert (
        raw_client.patch(
            "/api/v1/settings", json={"business_name": "Nope"}, headers=headers
        ).status_code
        == 403
    )


def test_audit_trail_records_entry_lifecycle(
    client: TestClient, delhi_party: dict, socks_item: dict
) -> None:
    entry = client.post(
        "/api/v1/entries",
        json={
            "entry_type": "sale",
            "party_id": delhi_party["id"],
            "entry_date": "2026-12-29",
            "invoice_number": "AUD-1",
            "lines": [{"item_id": socks_item["id"], "quantity": 10, "unit_price": "45.00"}],
        },
    ).json()
    client.patch(f"/api/v1/entries/{entry['id']}", json={"notes": "checked"})
    client.post(f"/api/v1/entries/{entry['id']}/payments", json={"amount": "100.00"})
    client.delete(f"/api/v1/entries/{entry['id']}")

    rows = client.get(
        "/api/v1/audit", params={"entity_type": "entry", "entity_id": entry["id"]}
    ).json()
    actions = [row["action"] for row in rows]
    assert actions == ["deleted", "payment", "updated", "created"]  # newest first
    assert all(row["user_email"] == "admin@test.example.com" for row in rows)
    assert "AUD-1" in rows[-1]["summary"]


def test_settings_profile_used_on_invoice_pdf(
    client: TestClient, delhi_party: dict, socks_item: dict
) -> None:
    settings = client.get("/api/v1/settings").json()
    assert settings["demo_mode"] is True
    updated = client.patch(
        "/api/v1/settings",
        json={
            "business_name": "Classic Hosiery Test Shop",
            "gstin": "07ABCDE1234F1Z5",
            "address": "Test Market, Delhi",
            "phone": "9810000000",
            "state_code": "07",
        },
    )
    assert updated.status_code == 200
    assert updated.json()["business_name"] == "Classic Hosiery Test Shop"
    entry = client.post(
        "/api/v1/entries",
        json={
            "entry_type": "sale",
            "party_id": delhi_party["id"],
            "entry_date": "2026-12-29",
            "invoice_number": "SET-1",
            "lines": [{"item_id": socks_item["id"], "quantity": 5, "unit_price": "45.00"}],
        },
    ).json()
    pdf = client.get(f"/api/v1/entries/{entry['id']}/invoice.pdf")
    assert pdf.status_code == 200 and pdf.content.startswith(b"%PDF")


def test_stock_adjustment_and_low_stock_alerts(client: TestClient, socks_item: dict) -> None:
    # Reorder level above current stock after a damage write-off.
    client.patch(f"/api/v1/items/{socks_item['id']}", json={"reorder_level": 990})
    response = client.post(
        f"/api/v1/items/{socks_item['id']}/adjustments",
        json={"quantity_delta": -25, "reason": "damage", "notes": "Water damage"},
    )
    assert response.status_code == 201
    assert response.json()["resulting_stock"] == 975
    history = client.get(f"/api/v1/items/{socks_item['id']}/adjustments").json()
    assert len(history) == 1 and history[0]["reason"] == "damage"
    # Zero delta and over-adjustment are rejected.
    assert (
        client.post(
            f"/api/v1/items/{socks_item['id']}/adjustments",
            json={"quantity_delta": 0},
        ).status_code
        == 422
    )
    assert (
        client.post(
            f"/api/v1/items/{socks_item['id']}/adjustments",
            json={"quantity_delta": -5000},
        ).status_code
        == 409
    )
    summary = client.get("/api/v1/dashboard/summary").json()
    assert summary["low_stock_count"] == 1
    assert summary["low_stock_items"][0]["sku"] == socks_item["sku"]
    assert summary["low_stock_items"][0]["reorder_level"] == 990


def test_whatsapp_share_link(client: TestClient, socks_item: dict) -> None:
    party = client.post(
        "/api/v1/parties",
        json={
            "name": "Share Customer",
            "party_type": "customer",
            "phone": "9812345678",
            "state_code": "07",
        },
    ).json()
    entry = client.post(
        "/api/v1/entries",
        json={
            "entry_type": "sale",
            "party_id": party["id"],
            "entry_date": "2026-12-29",
            "invoice_number": "WA-1",
            "lines": [{"item_id": socks_item["id"], "quantity": 2, "unit_price": "45.00"}],
        },
    ).json()
    share = client.get(f"/api/v1/entries/{entry['id']}/share").json()
    assert share["whatsapp_url"].startswith("https://wa.me/919812345678?text=")
    assert "WA-1" in share["message"] and "Balance due" in share["message"]


def test_demo_reset_reseeds_and_respects_demo_mode(client: TestClient) -> None:
    result = client.post("/api/v1/settings/demo/reset")
    assert result.status_code == 200
    body = result.json()
    assert body["parties"] == 3 and body["items"] == 4 and body["entries"] == 4
    assert len(client.get("/api/v1/entries").json()) == 4
    audit = client.get("/api/v1/audit", params={"action": "demo_reset"}).json()
    assert len(audit) == 1
    # With demo mode off, reset is refused (real data protection).
    client.patch("/api/v1/settings", json={"demo_mode": False})
    assert client.post("/api/v1/settings/demo/reset").status_code == 409
    assert len(client.get("/api/v1/entries").json()) == 4
