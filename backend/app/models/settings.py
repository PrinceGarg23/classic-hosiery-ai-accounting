"""Business settings model — single-row profile used on invoices."""

from sqlalchemy import Boolean, String
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base
from app.models.base import TimestampMixin


class BusinessSettings(Base, TimestampMixin):
    """Singleton row (id = SETTINGS_SINGLETON_ID) with the shop profile."""

    __tablename__ = "business_settings"

    id: Mapped[int] = mapped_column(primary_key=True)
    business_name: Mapped[str] = mapped_column(String(200))
    gstin: Mapped[str | None] = mapped_column(String(15), nullable=True)
    address: Mapped[str | None] = mapped_column(String(500), nullable=True)
    phone: Mapped[str | None] = mapped_column(String(20), nullable=True)
    email: Mapped[str | None] = mapped_column(String(320), nullable=True)
    state_code: Mapped[str] = mapped_column(String(2))
    demo_mode: Mapped[bool] = mapped_column(Boolean, default=True)
