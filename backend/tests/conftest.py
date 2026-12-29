"""Shared fixtures: isolated in-memory DB + TestClient per test."""

from collections.abc import Generator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app import models  # noqa: F401  (register tables incl. users)
from app.core.constants import UserRole
from app.core.database import Base, get_db
from app.main import create_app
from app.schemas.auth import UserCreate
from app.services.auth_service import AuthService

ADMIN_EMAIL = "admin@test.example.com"
ADMIN_PASSWORD = "admin-test-123"


@pytest.fixture()
def db_session() -> Generator[Session, None, None]:
    """Fresh in-memory database session."""
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=engine)
    session = sessionmaker(bind=engine, autoflush=False, autocommit=False)()
    try:
        yield session
    finally:
        session.close()


@pytest.fixture()
def raw_client(db_session: Session) -> Generator[TestClient, None, None]:
    """Unauthenticated TestClient (for auth tests)."""
    app = create_app()

    def override_get_db() -> Generator[Session, None, None]:
        yield db_session

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture()
def admin_token(raw_client: TestClient, db_session: Session) -> str:
    """Create the test admin directly and log in via the API."""
    AuthService(db_session).create_user(
        UserCreate(
            email=ADMIN_EMAIL,
            full_name="Test Admin",
            password=ADMIN_PASSWORD,
            role=UserRole.ADMIN,
        )
    )
    response = raw_client.post(
        "/api/v1/auth/login", json={"email": ADMIN_EMAIL, "password": ADMIN_PASSWORD}
    )
    assert response.status_code == 200
    return response.json()["access_token"]


@pytest.fixture()
def client(raw_client: TestClient, admin_token: str) -> TestClient:
    """Authenticated TestClient (admin bearer token attached)."""
    raw_client.headers["Authorization"] = f"Bearer {admin_token}"
    return raw_client


@pytest.fixture()
def delhi_party(client: TestClient) -> dict:
    """A same-state (Delhi, 07) customer — CGST+SGST case."""
    response = client.post(
        "/api/v1/parties",
        json={
            "name": "Demo Customer Delhi",
            "party_type": "customer",
            "gstin": "07ABCDE1234F1Z5",
            "city": "Delhi",
            "state_code": "07",
        },
    )
    assert response.status_code == 201
    return response.json()


@pytest.fixture()
def up_party(client: TestClient) -> dict:
    """An other-state (UP, 09) customer — IGST case."""
    response = client.post(
        "/api/v1/parties",
        json={
            "name": "Demo Customer Lucknow",
            "party_type": "customer",
            "gstin": "09FGHIJ5678K2Z6",
            "city": "Lucknow",
            "state_code": "09",
        },
    )
    assert response.status_code == 201
    return response.json()


@pytest.fixture()
def socks_item(client: TestClient) -> dict:
    """A stocked item: 1000 pairs, 5% GST."""
    response = client.post(
        "/api/v1/items",
        json={
            "sku": "SOC-TEST-01",
            "name": "Test Cotton Socks",
            "category": "socks",
            "hsn_code": "6115",
            "gst_rate": "5",
            "unit": "pair",
            "purchase_price": "28.00",
            "sale_price": "45.00",
            "stock_quantity": 1000,
        },
    )
    assert response.status_code == 201
    return response.json()
