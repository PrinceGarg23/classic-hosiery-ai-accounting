"""GST tax-invoice PDF generation (ReportLab).

Branding colours come from ``core.constants`` (navy/orange/cream) so the
invoice matches the Classic Hosiery identity and the frontend theme.
Business header values come from settings — dummy defaults in the repo,
real values only via environment variables.
"""

import io
from decimal import Decimal

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.constants import BRAND_CREAM, BRAND_NAVY, BRAND_ORANGE, INVOICE_TITLE
from app.core.exceptions import NotFoundError
from app.models.entry import LedgerEntry
from app.repositories.entry_repository import EntryRepository
from app.utils.money import format_inr

_NAVY = colors.HexColor(BRAND_NAVY)
_ORANGE = colors.HexColor(BRAND_ORANGE)
_CREAM = colors.HexColor(BRAND_CREAM)


class InvoiceService:
    """Renders a ledger entry as a GST tax-invoice PDF."""

    def __init__(self, db: Session) -> None:
        self.entries = EntryRepository(db)
        self.settings = get_settings()

    def invoice_pdf(self, entry_id: int) -> tuple[bytes, str]:
        """Return ``(pdf_bytes, filename)`` for one entry."""
        entry = self.entries.get_by_id(entry_id)
        if entry is None:
            raise NotFoundError(f"Entry {entry_id} not found.")
        filename = f"invoice-{entry.invoice_number or entry.id}.pdf"
        return self._render(entry), filename

    def _render(self, entry: LedgerEntry) -> bytes:
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=A4, topMargin=15 * mm, bottomMargin=15 * mm)
        title = ParagraphStyle("title", fontSize=20, textColor=_NAVY, spaceAfter=2 * mm)
        normal = ParagraphStyle("normal", fontSize=10, leading=14)
        small = ParagraphStyle("small", fontSize=9, leading=12, textColor=colors.grey)

        party = entry.party
        story = [
            Paragraph(self.settings.business_name, title),
            Paragraph(self.settings.business_address, small),
            Paragraph(f"GSTIN: {self.settings.business_gstin}", small),
            Spacer(1, 4 * mm),
            Paragraph(f"<b>{INVOICE_TITLE}</b>", normal),
            Paragraph(
                f"Invoice No: {entry.invoice_number or entry.id} &nbsp;|&nbsp; "
                f"Date: {entry.entry_date.isoformat()} &nbsp;|&nbsp; "
                f"Type: {entry.entry_type.value.title()}",
                normal,
            ),
            Spacer(1, 3 * mm),
            Paragraph(f"<b>Billed to:</b> {party.name}", normal),
        ]
        if party.address:
            story.append(Paragraph(party.address, small))
        if party.gstin:
            story.append(Paragraph(f"GSTIN: {party.gstin}", small))
        story.append(Spacer(1, 5 * mm))

        rows: list[list[str]] = [["#", "Item", "HSN", "Qty", "Rate", "GST %", "Taxable Value"]]
        for index, line in enumerate(entry.lines, start=1):
            rows.append(
                [
                    str(index),
                    line.item.name,
                    line.item.hsn_code,
                    f"{line.quantity} {line.item.unit}",
                    format_inr(line.unit_price),
                    f"{line.gst_rate}%",
                    format_inr(line.line_total),
                ]
            )
        table = Table(rows, repeatRows=1, hAlign="LEFT")
        table.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), _NAVY),
                    ("TEXTCOLOR", (0, 0), (-1, 0), _CREAM),
                    ("LINEBELOW", (0, 0), (-1, 0), 2, _ORANGE),
                    ("GRID", (0, 0), (-1, -1), 0.4, colors.lightgrey),
                    ("FONTSIZE", (0, 0), (-1, -1), 9),
                    ("TOPPADDING", (0, 0), (-1, -1), 4),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
                ]
            )
        )
        story.append(table)
        story.append(Spacer(1, 5 * mm))

        totals: list[tuple[str, Decimal]] = [("Subtotal (taxable)", entry.subtotal)]
        if entry.cgst_amount:
            totals.append(("CGST", entry.cgst_amount))
        if entry.sgst_amount:
            totals.append(("SGST", entry.sgst_amount))
        if entry.igst_amount:
            totals.append(("IGST", entry.igst_amount))
        totals += [
            ("Grand Total", entry.total_amount),
            ("Amount Paid", entry.amount_paid),
            ("Balance Due", entry.balance_due),
        ]
        totals_table = Table(
            [[label, format_inr(amount)] for label, amount in totals], hAlign="RIGHT"
        )
        totals_table.setStyle(
            TableStyle(
                [
                    ("FONTSIZE", (0, 0), (-1, -1), 10),
                    ("FONTNAME", (0, -3), (-1, -3), "Helvetica-Bold"),
                    ("LINEABOVE", (0, -3), (-1, -3), 1.5, _ORANGE),
                    ("ALIGN", (1, 0), (1, -1), "RIGHT"),
                ]
            )
        )
        story.append(totals_table)
        story.append(Spacer(1, 8 * mm))
        story.append(Paragraph("This is a computer-generated invoice. Demo data only.", small))
        doc.build(story)
        return buffer.getvalue()
