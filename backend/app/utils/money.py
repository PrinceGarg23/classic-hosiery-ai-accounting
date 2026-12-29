"""Money helpers. All money in this codebase is ``Decimal``, never float."""

from decimal import ROUND_HALF_UP, Decimal

from app.core.constants import MONEY_QUANTIZE, ZERO_MONEY


def to_money(value: Decimal | int | str) -> Decimal:
    """Coerce a value to a paise-precise ``Decimal`` (round half-up)."""
    return Decimal(value).quantize(MONEY_QUANTIZE, rounding=ROUND_HALF_UP)


def format_inr(value: Decimal) -> str:
    """Format money for display, e.g. ``₹14,400.00``."""
    return f"₹{to_money(value):,.2f}"


__all__ = ["ZERO_MONEY", "format_inr", "to_money"]
