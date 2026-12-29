"""Invoice PDF endpoint + LLM provider abstraction + migrations."""

from pathlib import Path

from fastapi.testclient import TestClient
from sqlalchemy import create_engine, inspect

from app.core.config import Settings
from app.core.constants import AssistantIntent
from app.services.llm_provider import RuleBasedProvider, get_llm_provider


def _make_sale(client: TestClient, party: dict, item: dict) -> dict:
    response = client.post(
        "/api/v1/entries",
        json={
            "entry_type": "sale",
            "party_id": party["id"],
            "entry_date": "2026-12-29",
            "invoice_number": "TEST-INV-1",
            "lines": [{"item_id": item["id"], "quantity": 10, "unit_price": "45.00"}],
        },
    )
    assert response.status_code == 201
    return response.json()


def test_invoice_pdf_download(client: TestClient, delhi_party: dict, socks_item: dict) -> None:
    entry = _make_sale(client, delhi_party, socks_item)
    response = client.get(f"/api/v1/entries/{entry['id']}/invoice.pdf")
    assert response.status_code == 200
    assert response.headers["content-type"] == "application/pdf"
    assert "TEST-INV-1" in response.headers["content-disposition"]
    assert response.content.startswith(b"%PDF")
    assert len(response.content) > 1000


def test_invoice_pdf_missing_entry_404(client: TestClient) -> None:
    assert client.get("/api/v1/entries/9999/invoice.pdf").status_code == 404


def test_llm_provider_falls_back_without_key() -> None:
    provider = get_llm_provider(Settings(llm_provider="openai_compatible", llm_api_key=""))
    assert isinstance(provider, RuleBasedProvider)
    assert provider.classify_intent("udhaar kitna hai?") is AssistantIntent.OUTSTANDING_DUES
    assert provider.classify_intent("random baat") is AssistantIntent.HELP


def test_assistant_answer_reports_provider(client: TestClient) -> None:
    response = client.post("/api/v1/assistant/query", json={"question": "aaj ki sale kitni hai?"})
    assert response.status_code == 200
    assert response.json()["provider"] == "rule_based"


def test_alembic_upgrade_creates_all_tables(tmp_path: Path, monkeypatch) -> None:
    from alembic import command
    from alembic.config import Config

    db_path = tmp_path / "mig.db"
    monkeypatch.setenv("DATABASE_URL", f"sqlite:///{db_path}")
    from app.core.config import get_settings

    get_settings.cache_clear()
    try:
        config = Config("alembic.ini")
        command.upgrade(config, "head")
    finally:
        get_settings.cache_clear()
    tables = set(inspect(create_engine(f"sqlite:///{db_path}")).get_table_names())
    assert {"parties", "items", "ledger_entries", "entry_lines", "users"} <= tables
