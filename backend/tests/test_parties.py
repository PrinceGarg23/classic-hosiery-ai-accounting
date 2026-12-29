"""Party CRUD + GSTIN validation tests."""

from fastapi.testclient import TestClient


def test_create_and_get_party(client: TestClient, delhi_party: dict) -> None:
    """Created party can be fetched by id."""
    response = client.get(f"/api/v1/parties/{delhi_party['id']}")
    assert response.status_code == 200
    assert response.json()["name"] == "Demo Customer Delhi"


def test_invalid_gstin_rejected(client: TestClient) -> None:
    """Malformed GSTIN fails validation with 422."""
    response = client.post(
        "/api/v1/parties",
        json={"name": "Bad GSTIN Co", "gstin": "NOT-A-GSTIN", "state_code": "07"},
    )
    assert response.status_code == 422


def test_duplicate_gstin_conflict(client: TestClient, delhi_party: dict) -> None:
    """Same GSTIN twice is a 409 conflict."""
    response = client.post(
        "/api/v1/parties",
        json={"name": "Copycat", "gstin": delhi_party["gstin"], "state_code": "07"},
    )
    assert response.status_code == 409


def test_missing_party_404(client: TestClient) -> None:
    """Unknown party id returns 404."""
    assert client.get("/api/v1/parties/99999").status_code == 404


def test_list_parties_filtered_by_type(client: TestClient, delhi_party: dict) -> None:
    """party_type filter returns matching parties."""
    response = client.get("/api/v1/parties", params={"party_type": "customer"})
    assert response.status_code == 200
    assert any(p["id"] == delhi_party["id"] for p in response.json())
