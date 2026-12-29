"""accounts complete: expenses and payments ledger

Revision ID: c8d5e3f02b14
Revises: b7c4d2e91a03
Create Date: 2026-12-29
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "c8d5e3f02b14"
down_revision: str | Sequence[str] | None = "b7c4d2e91a03"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def _timestamps() -> list[sa.Column]:
    return [
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("(CURRENT_TIMESTAMP)"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("(CURRENT_TIMESTAMP)"),
            nullable=False,
        ),
    ]


def upgrade() -> None:
    """Create expenses + payments; backfill payments from amount_paid."""
    op.create_table(
        "expenses",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column(
            "category",
            sa.Enum(
                "RENT",
                "SALARY",
                "TRANSPORT",
                "PACKING",
                "UTILITIES",
                "MARKETING",
                "MAINTENANCE",
                "OTHER",
                name="expensecategory",
                native_enum=False,
                length=30,
            ),
            nullable=False,
        ),
        sa.Column("expense_date", sa.Date(), nullable=False),
        sa.Column("amount", sa.Numeric(12, 2), nullable=False),
        sa.Column(
            "payment_mode",
            sa.Enum(
                "CASH",
                "UPI",
                "BANK_TRANSFER",
                "CHEQUE",
                "CARD",
                "OTHER",
                name="paymentmode",
                native_enum=False,
                length=30,
            ),
            nullable=False,
        ),
        sa.Column("vendor_name", sa.String(length=200), nullable=True),
        sa.Column("notes", sa.String(length=500), nullable=True),
        sa.Column("created_by_user_id", sa.Integer(), nullable=True),
        *_timestamps(),
        sa.ForeignKeyConstraint(["created_by_user_id"], ["users.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    for column in ("category", "expense_date", "payment_mode", "created_by_user_id"):
        op.create_index(op.f(f"ix_expenses_{column}"), "expenses", [column])

    op.create_table(
        "payments",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("entry_id", sa.Integer(), nullable=False),
        sa.Column("party_id", sa.Integer(), nullable=False),
        sa.Column(
            "direction",
            sa.Enum(
                "RECEIPT",
                "PAYMENT",
                name="paymentdirection",
                native_enum=False,
                length=20,
            ),
            nullable=False,
        ),
        sa.Column("payment_date", sa.Date(), nullable=False),
        sa.Column("amount", sa.Numeric(12, 2), nullable=False),
        sa.Column(
            "mode",
            sa.Enum(
                "CASH",
                "UPI",
                "BANK_TRANSFER",
                "CHEQUE",
                "CARD",
                "OTHER",
                name="paymentmode",
                native_enum=False,
                length=30,
            ),
            nullable=False,
        ),
        sa.Column("reference", sa.String(length=100), nullable=True),
        sa.Column("notes", sa.String(length=500), nullable=True),
        sa.Column("created_by_user_id", sa.Integer(), nullable=True),
        *_timestamps(),
        sa.ForeignKeyConstraint(["entry_id"], ["ledger_entries.id"]),
        sa.ForeignKeyConstraint(["party_id"], ["parties.id"]),
        sa.ForeignKeyConstraint(["created_by_user_id"], ["users.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    for column in (
        "entry_id",
        "party_id",
        "direction",
        "payment_date",
        "mode",
        "created_by_user_id",
    ):
        op.create_index(op.f(f"ix_payments_{column}"), "payments", [column])

    # Backfill: bills paid before this migration get one payment row each
    # (mode unknown historically, recorded as cash on the bill date).
    op.execute(
        """
        INSERT INTO payments
            (entry_id, party_id, direction, payment_date, amount, mode,
             reference, notes, created_by_user_id, created_at, updated_at)
        SELECT id, party_id,
               CASE WHEN entry_type = 'SALE' THEN 'RECEIPT' ELSE 'PAYMENT' END,
               entry_date, amount_paid, 'CASH',
               NULL, 'Backfilled from bill amount paid', NULL,
               CURRENT_TIMESTAMP, CURRENT_TIMESTAMP
        FROM ledger_entries
        WHERE amount_paid > 0
        """
    )


def downgrade() -> None:
    """Drop payments and expenses."""
    op.drop_table("payments")
    op.drop_table("expenses")
