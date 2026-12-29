"""GST computation — the single place tax breakup is calculated.

Intra-state sale (party state == business state): CGST + SGST, half the
rate each. Inter-state: IGST at the full rate. Billing is GST-compliant
only; there is no "without bill" path in this codebase.
"""

from dataclasses import dataclass
from decimal import Decimal

from app.utils.money import to_money


@dataclass(frozen=True)
class GstBreakup:
    """Tax amounts for one bill."""

    cgst: Decimal
    sgst: Decimal
    igst: Decimal

    @property
    def total_tax(self) -> Decimal:
        """Combined tax across all heads."""
        return self.cgst + self.sgst + self.igst


def compute_gst(
    taxable_lines: list[tuple[Decimal, Decimal]],
    *,
    party_state_code: str,
    business_state_code: str,
) -> GstBreakup:
    """Compute GST for a bill.

    Args:
        taxable_lines: (taxable_value, gst_rate_percent) per line.
        party_state_code: Two-digit state code of the party.
        business_state_code: Two-digit state code of the business.
    """
    cgst = sgst = igst = Decimal("0.00")
    intra_state = party_state_code == business_state_code
    for taxable_value, rate_percent in taxable_lines:
        tax = taxable_value * rate_percent / Decimal("100")
        if intra_state:
            half = tax / Decimal("2")
            cgst += half
            sgst += half
        else:
            igst += tax
    return GstBreakup(cgst=to_money(cgst), sgst=to_money(sgst), igst=to_money(igst))
