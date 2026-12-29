"""Item CRUD + low-stock tests."""

from fastapi.testclient import TestClient


def test_create_item_and_stock_value(client: TestClient, socks_item: dict) -> None:
    """Stock value = purchase price x quantity (28 x 1000)."""
    assert socks_item["stock_value"] == "28000.00"


def test_duplicate_sku_conflict(client: TestClient, socks_item: dict) -> None:
    """Same SKU twice is a 409 conflict."""
    response = client.post(
        "/api/v1/items",
        json={
            "sku": socks_item["sku"],
            "name": "Duplicate",
            "category": "socks",
            "hsn_code": "6115",
        },
    )
    assert response.status_code == 409


def test_low_stock_listing(client: TestClient, socks_item: dict) -> None:
    """Items at/below threshold appear in /low-stock."""
    client.post(
        "/api/v1/items",
        json={
            "sku": "GLV-LOW-01",
            "name": "Low Stock Gloves",
            "category": "gloves",
            "hsn_code": "6116",
            "stock_quantity": 10,
        },
    )
    response = client.get("/api/v1/items/low-stock", params={"threshold": 50})
    assert response.status_code == 200
    skus = [item["sku"] for item in response.json()]
    assert "GLV-LOW-01" in skus
    assert socks_item["sku"] not in skus
