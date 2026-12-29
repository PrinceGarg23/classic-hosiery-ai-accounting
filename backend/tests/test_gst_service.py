"""Unit tests for the GST computation service."""

from decimal import Decimal

from app.services.gst_service import compute_gst


def test_intra_state_split() -> None:
    """Same state: tax splits equally into CGST and SGST."""
    breakup = compute_gst(
        [(Decimal("1000"), Decimal("5"))],
        party_state_code="07",
        business_state_code="07",
    )
    assert breakup.cgst == Decimal("25.00")
    assert breakup.sgst == Decimal("25.00")
    assert breakup.igst == Decimal("0.00")


def test_inter_state_igst() -> None:
    """Different state: full tax as IGST."""
    breakup = compute_gst(
        [(Decimal("1000"), Decimal("12"))],
        party_state_code="09",
        business_state_code="07",
    )
    assert breakup.igst == Decimal("120.00")
    assert breakup.total_tax == Decimal("120.00")
