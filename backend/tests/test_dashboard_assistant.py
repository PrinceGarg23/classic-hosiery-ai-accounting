"""Dashboard aggregates + assistant intent tests."""

from datetime import date

from fastapi.testclient import TestClient


def _make_sale(client: TestClient, party_id: int, item_id: int) -> None:
    response = client.post(
        "/api/v1/entries",
        json={
            "entry_type": "sale",
            "party_id": party_id,
            "entry_date": date.today().isoformat(),
            "lines": [{"item_id": item_id, "quantity": 100, "unit_price": "45.00"}],
        },
    )
    assert response.status_code == 201


def test_dashboard_summary(client: TestClient, delhi_party: dict, socks_item: dict) -> None:
    """Summary reflects the sale: receivables and today's sales."""
    _make_sale(client, delhi_party["id"], socks_item["id"])
    summary = client.get("/api/v1/dashboard/summary").json()
    assert summary["total_parties"] == 1
    assert summary["total_items"] == 1
    assert summary["receivables"] == "4725.00"
    assert summary["sales_today"] == "4725.00"
    assert summary["sales_this_month"] == "4725.00"


def test_assistant_top_selling_hinglish(
    client: TestClient, delhi_party: dict, socks_item: dict
) -> None:
    """Hinglish input is accepted; the answer is in professional English."""
    _make_sale(client, delhi_party["id"], socks_item["id"])
    answer = client.post(
        "/api/v1/assistant/query",
        json={"question": "is mahine sabse zyada kya bika?"},
    ).json()
    assert answer["intent"] == "top_selling_item"
    assert answer["data"]["item_name"] == "Test Cotton Socks"
    assert answer["data"]["quantity_sold"] == 100
    assert answer["answer"].startswith("Best-selling item this month:")


def test_assistant_receivables_hinglish_input(
    client: TestClient, delhi_party: dict, socks_item: dict
) -> None:
    """Receivables question returns outstanding dues with an English answer."""
    _make_sale(client, delhi_party["id"], socks_item["id"])
    answer = client.post("/api/v1/assistant/query", json={"question": "udhaar kitna hai?"}).json()
    assert answer["intent"] == "outstanding_dues"
    assert answer["data"]["receivables"] == "4725.00"
    assert answer["data"]["top_dues"][0]["party_name"] == "Demo Customer Delhi"
    assert "Total outstanding receivables" in answer["answer"]


def test_assistant_unknown_question_help(client: TestClient) -> None:
    """Unknown questions return the help intent, not an error."""
    answer = client.post("/api/v1/assistant/query", json={"question": "mausam kaisa hai?"}).json()
    assert answer["intent"] == "help"
