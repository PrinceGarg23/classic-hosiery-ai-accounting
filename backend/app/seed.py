"""Load dummy demo data so the API/dashboard have something to show.

ALL data here is fictional — invented parties, invented GSTINs, round
numbers. Real business data never enters this repository.

Usage (from backend/):  python -m app.seed
Safe to re-run: existing seed SKUs/GSTINs are skipped.
"""

import logging
from datetime import date, timedelta
from decimal import Decimal

from sqlalchemy.orm import Session

from app.core.constants import EntryType, ExpenseCategory, PartyType, PaymentMode, UserRole
from app.core.database import SessionLocal, init_db
from app.core.logging import configure_logging
from app.models.user import User
from app.repositories.item_repository import ItemRepository
from app.repositories.party_repository import PartyRepository
from app.repositories.user_repository import UserRepository
from app.schemas.auth import UserCreate
from app.schemas.entry import EntryCreate, EntryLineCreate
from app.schemas.expense import ExpenseCreate
from app.schemas.item import ItemCreate
from app.schemas.party import PartyCreate
from app.services.auth_service import AuthService
from app.services.entry_service import EntryService
from app.services.expense_service import ExpenseService
from app.services.item_service import ItemService
from app.services.party_service import PartyService

logger = logging.getLogger(__name__)

DEMO_PARTIES = [
    PartyCreate(
        name="Sharma General Store (Demo)",
        party_type=PartyType.CUSTOMER,
        gstin="07ABCDE1234F1Z5",  # fictional, format-valid only
        city="Delhi",
        state_code="07",
    ),
    PartyCreate(
        name="Gupta Hosiery Mart (Demo)",
        party_type=PartyType.CUSTOMER,
        gstin="09FGHIJ5678K2Z6",  # fictional; UP -> IGST example
        city="Lucknow",
        state_code="09",
    ),
    PartyCreate(
        name="Demo Knitwear Supplier",
        party_type=PartyType.SUPPLIER,
        gstin="07KLMNO9012P3Z7",  # fictional
        city="Delhi",
        state_code="07",
    ),
]

DEMO_ITEMS = [
    ItemCreate(
        sku="SOC-ANK-10",
        name="Cotton Ankle Socks (Pack of 10)",
        category="socks",
        hsn_code="6115",
        gst_rate=Decimal("5"),
        unit="pair",
        purchase_price=Decimal("28.00"),
        sale_price=Decimal("45.00"),
        stock_quantity=1200,
    ),
    ItemCreate(
        sku="SOC-YOG-01",
        name="Yoga Grip Socks",
        category="socks",
        hsn_code="6115",
        gst_rate=Decimal("5"),
        unit="pair",
        purchase_price=Decimal("70.00"),
        sale_price=Decimal("120.00"),
        stock_quantity=720,
    ),
    ItemCreate(
        sku="GLV-WIN-01",
        name="Winter Gloves",
        category="gloves",
        hsn_code="6116",
        gst_rate=Decimal("5"),
        unit="pair",
        purchase_price=Decimal("55.00"),
        sale_price=Decimal("90.00"),
        stock_quantity=40,  # deliberately low: shows up in low-stock queries
    ),
    ItemCreate(
        sku="CAP-WOL-01",
        name="Woollen Cap",
        category="caps",
        hsn_code="6505",
        gst_rate=Decimal("5"),
        unit="piece",
        purchase_price=Decimal("60.00"),
        sale_price=Decimal("99.00"),
        stock_quantity=300,
    ),
]


# Demo logins (fictional; change/remove before any real deployment).
DEMO_USERS = [
    UserCreate(
        email="admin@demo.example.com",
        full_name="Demo Admin",
        password="admin-demo-123",
        role=UserRole.ADMIN,
    ),
    UserCreate(
        email="staff@demo.example.com",
        full_name="Demo Staff",
        password="staff-demo-123",
        role=UserRole.STAFF,
    ),
    UserCreate(
        email="accountant@demo.example.com",
        full_name="Demo Accountant",
        password="accountant-demo-123",
        role=UserRole.ACCOUNTANT,
    ),
]


def seed_demo_data(db: Session, actor: User | None = None) -> dict[str, int]:
    """Insert demo users/parties/items/bills if absent; return counts."""
    if True:
        auth_service, users_repo = AuthService(db), UserRepository(db)
        for payload in DEMO_USERS:
            if users_repo.get_by_email(payload.email) is None:
                auth_service.create_user(payload, actor=actor)
        logger.info("Demo users ready: %s", ", ".join(u.email for u in DEMO_USERS))

        party_service, item_service = PartyService(db), ItemService(db)
        parties_repo, items_repo = PartyRepository(db), ItemRepository(db)

        parties = []
        for payload in DEMO_PARTIES:
            existing = parties_repo.get_by_gstin(payload.gstin) if payload.gstin else None
            parties.append(existing or party_service.create_party(payload, actor=actor))

        items = []
        for payload in DEMO_ITEMS:
            existing = items_repo.get_by_sku(payload.sku)
            items.append(existing or item_service.create_item(payload, actor=actor))

        entry_service = EntryService(db)
        today = date.today()
        demo_bills = [
            EntryCreate(
                entry_type=EntryType.SALE,
                party_id=parties[0].id,
                entry_date=today,
                invoice_number="DEMO-INV-001",
                lines=[
                    EntryLineCreate(item_id=items[0].id, quantity=200, unit_price=Decimal("45.00"))
                ],
            ),
            EntryCreate(
                entry_type=EntryType.SALE,
                party_id=parties[1].id,
                entry_date=today - timedelta(days=2),
                invoice_number="DEMO-INV-002",
                amount_paid=Decimal("5000.00"),
                payment_mode=PaymentMode.UPI,
                payment_reference="DEMO-UPI-001",
                lines=[
                    EntryLineCreate(item_id=items[1].id, quantity=100, unit_price=Decimal("120.00"))
                ],
            ),
            EntryCreate(
                entry_type=EntryType.SALE,
                party_id=parties[0].id,
                entry_date=today - timedelta(days=45),
                invoice_number="DEMO-INV-000",
                lines=[
                    EntryLineCreate(item_id=items[2].id, quantity=30, unit_price=Decimal("90.00"))
                ],
            ),
            EntryCreate(
                entry_type=EntryType.PURCHASE,
                party_id=parties[2].id,
                entry_date=today - timedelta(days=5),
                invoice_number="DEMO-PUR-001",
                lines=[
                    EntryLineCreate(item_id=items[3].id, quantity=100, unit_price=Decimal("60.00"))
                ],
            ),
        ]
        created = 0
        for bill in demo_bills:
            try:
                entry_service.create_entry(bill, actor=actor)
                created += 1
            except Exception as exc:  # re-run safety: skip bills that fail
                logger.info("Skipping demo bill %s: %s", bill.invoice_number, exc)
        # Demo operating expenses (skip if any already exist: re-run safety).
        from sqlalchemy import select as _select

        from app.models.expense import Expense

        if db.scalar(_select(Expense.id).limit(1)) is None:
            expense_service = ExpenseService(db)
            for payload in [
                ExpenseCreate(
                    category=ExpenseCategory.RENT,
                    expense_date=today.replace(day=1),
                    amount=Decimal("15000.00"),
                    payment_mode=PaymentMode.BANK_TRANSFER,
                    vendor_name="Demo Landlord",
                    notes="Monthly shop rent (demo)",
                ),
                ExpenseCreate(
                    category=ExpenseCategory.TRANSPORT,
                    expense_date=today - timedelta(days=1),
                    amount=Decimal("850.00"),
                    payment_mode=PaymentMode.CASH,
                    vendor_name="Demo Transport Co",
                    notes="Goods delivery (demo)",
                ),
                ExpenseCreate(
                    category=ExpenseCategory.PACKING,
                    expense_date=today - timedelta(days=3),
                    amount=Decimal("1200.00"),
                    payment_mode=PaymentMode.UPI,
                    vendor_name="Demo Packing Supplier",
                    notes="Cartons and poly bags (demo)",
                ),
            ]:
                expense_service.create_expense(payload, actor=actor)

        logger.info(
            "Seed complete: %d parties, %d items, %d demo bills created.",
            len(parties),
            len(items),
            created,
        )
        return {"parties": len(parties), "items": len(items), "entries": created}


def seed() -> None:
    """CLI entry point: initialise tables and load demo data."""
    configure_logging()
    init_db()
    db = SessionLocal()
    try:
        seed_demo_data(db)
    finally:
        db.close()


if __name__ == "__main__":
    seed()
