"""Auth: login, protected routes, role guards, password hashing."""

from fastapi.testclient import TestClient

from app.core.security import hash_password, verify_password
from tests.conftest import ADMIN_EMAIL


def test_password_hash_roundtrip() -> None:
    stored = hash_password("correct horse battery")
    assert "correct horse" not in stored
    assert verify_password("correct horse battery", stored)
    assert not verify_password("wrong", stored)
    assert not verify_password("correct horse battery", "garbage")


def test_login_and_me(raw_client: TestClient, admin_token: str) -> None:
    response = raw_client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {admin_token}"})
    assert response.status_code == 200
    body = response.json()
    assert body["email"] == ADMIN_EMAIL
    assert body["role"] == "admin"
    assert "hashed_password" not in body


def test_login_wrong_password_401(raw_client: TestClient, admin_token: str) -> None:
    response = raw_client.post(
        "/api/v1/auth/login",
        json={"email": ADMIN_EMAIL, "password": "not-the-password"},
    )
    assert response.status_code == 401


def test_protected_route_requires_token(raw_client: TestClient) -> None:
    assert raw_client.get("/api/v1/parties").status_code == 401
    assert raw_client.get("/api/v1/dashboard/summary").status_code == 401
    bad = raw_client.get("/api/v1/parties", headers={"Authorization": "Bearer not-a-token"})
    assert bad.status_code == 401


def test_admin_creates_staff_staff_cannot_create_users(
    client: TestClient, raw_client: TestClient
) -> None:
    created = client.post(
        "/api/v1/auth/users",
        json={
            "email": "staff@test.example.com",
            "full_name": "Test Staff",
            "password": "staff-test-123",
            "role": "staff",
        },
    )
    assert created.status_code == 201

    login = raw_client.post(
        "/api/v1/auth/login",
        json={"email": "staff@test.example.com", "password": "staff-test-123"},
    )
    assert login.status_code == 200
    staff_headers = {"Authorization": f"Bearer {login.json()['access_token']}"}

    # Staff can use the app but cannot manage users.
    assert raw_client.get("/api/v1/parties", headers=staff_headers).status_code == 200
    forbidden = raw_client.post(
        "/api/v1/auth/users",
        headers=staff_headers,
        json={
            "email": "x@test.example.com",
            "full_name": "X",
            "password": "x-test-12345",
            "role": "staff",
        },
    )
    assert forbidden.status_code == 403


def test_duplicate_user_email_conflict(client: TestClient) -> None:
    response = client.post(
        "/api/v1/auth/users",
        json={
            "email": ADMIN_EMAIL,
            "full_name": "Clone",
            "password": "clone-test-123",
            "role": "staff",
        },
    )
    assert response.status_code == 409
