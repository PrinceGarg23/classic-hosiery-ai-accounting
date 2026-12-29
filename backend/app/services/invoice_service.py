"""GST tax-invoice PDF generation (ReportLab).

Branding colours come from ``core.constants`` (navy/orange/cream) so the
invoice matches the Classic Hosiery identity and the frontend theme.
Business header values come from the DB business profile (Settings page),
falling back to environment defaults before the profile is saved.
"""

import io
import re
from decimal import Decimal
from urllib.parse import quote

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.constants import (
    BRAND_CREAM,
    BRAND_NAVY,
    BRAND_ORANGE,
    DEFAULT_COUNTRY_CODE,
    INVOICE_TITLE,
    STATEMENT_TITLE,
    WHATSAPP_SHARE_BASE_URL,
)
from app.core.exceptions import NotFoundError
from app.models.entry import LedgerEntry
from app.repositories.entry_repository import EntryRepository
from app.schemas.entry import InvoiceShare
from app.services.settings_service import SettingsService
from app.utils.money import format_inr

_NAVY = colors.HexColor(BRAND_NAVY)
_ORANGE = colors.HexColor(BRAND_ORANGE)
_CREAM = colors.HexColor(BRAND_CREAM)


class InvoiceService:
    """Renders a ledger entry as a GST tax-invoice PDF."""

    def __init__(self, db: Session) -> None:
        self.db = db
        self.entries = EntryRepository(db)
        self.settings = get_settings()

    def _business_header(self) -> tuple[str, str, str]:
        profile = SettingsService(self.db).peek()
        if profile is not None:
            return (
                profile.business_name,
                profile.address or "",
                profile.gstin or "",
            )
        return (
            self.settings.business_name,
            self.settings.business_address,
            self.settings.business_gstin,
        )

    def invoice_pdf(self, entry_id: int) -> tuple[bytes, str]:
        """Return ``(pdf_bytes, filename)`` for one entry."""
        entry = self.entries.get_by_id(entry_id)
        if entry is None:
            raise NotFoundError(f"Entry {entry_id} not found.")
        filename = f"invoice-{entry.invoice_number or entry.id}.pdf"
        return self._render(entry), filename

    def whatsapp_share(self, entry_id: int) -> InvoiceShare:
        """Build a wa.me link with an invoice summary message.

        WhatsApp links cannot attach files, so the message asks the
        sender to attach the downloaded invoice PDF in the chat.
        """
        entry = self.entries.get_by_id(entry_id)
        if entry is None:
            raise NotFoundError(f"Entry {entry_id} not found.")
        business_name, _, _ = self._business_header()
        invoice_label = entry.invoice_number or str(entry.id)
        message = (
            f"Hello {entry.party.name},\n"
            f"Invoice {invoice_label} from {business_name} dated "
            f"{entry.entry_date.isoformat()}.\n"
            f"Total: {format_inr(entry.total_amount)} | "
            f"Paid: {format_inr(entry.amount_paid)} | "
            f"Balance due: {format_inr(entry.balance_due)}.\n"
            "Please find the invoice PDF attached."
        )
        phone = re.sub(r"\D", "", entry.party.phone or "")
        if len(phone) == 10:
            phone = DEFAULT_COUNTRY_CODE + phone
        url = (
            f"{WHATSAPP_SHARE_BASE_URL}/{phone}?text={quote(message)}"
            if phone
            else (f"{WHATSAPP_SHARE_BASE_URL}/?text={quote(message)}")
        )
        return InvoiceShare(
            whatsapp_url=url,
            message=message,
            party_phone=entry.party.phone,
            note="Download the invoice PDF and attach it in the WhatsApp chat.",
        )

    def _render(self, entry: LedgerEntry) -> bytes:
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=A4, topMargin=15 * mm, bottomMargin=15 * mm)
        title = ParagraphStyle("title", fontSize=20, textColor=_NAVY, spaceAfter=2 * mm)
        normal = ParagraphStyle("normal", fontSize=10, leading=14)
        small = ParagraphStyle("small", fontSize=9, leading=12, textColor=colors.grey)

        party = entry.party
        business_name, business_address, business_gstin = self._business_header()
        story = [
            Paragraph(business_name, title),
            Paragraph(business_address, small),
            Paragraph(f"GSTIN: {business_gstin}", small),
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
        story.append(Paragraph("This is a computer-generated invoice.", small))
        doc.build(story)
        return buffer.getvalue()

    def statement_pdf(self, party_id: int) -> tuple[bytes, str]:
        """Render a party statement (bills, payments, closing balance)."""
        from app.services.report_service import ReportService

        statement = ReportService(self.db).party_statement(party_id)
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=A4, topMargin=15 * mm, bottomMargin=15 * mm)
        title = ParagraphStyle("stmt-title", fontSize=20, textColor=_NAVY, spaceAfter=2 * mm)
        normal = ParagraphStyle("stmt-normal", fontSize=10, leading=14)
        small = ParagraphStyle("stmt-small", fontSize=9, leading=12, textColor=colors.grey)
        business_name, business_address, business_gstin = self._business_header()
        story = [
            Paragraph(business_name, title),
            Paragraph(business_address, small),
            Paragraph(f"GSTIN: {business_gstin}", small),
            Spacer(1, 4 * mm),
            Paragraph(f"<b>{STATEMENT_TITLE}</b>", normal),
            Paragraph(
                f"Party: {statement.party_name}"
                + (
                    f" &nbsp;|&nbsp; GSTIN: {statement.party_gstin}"
                    if statement.party_gstin
                    else ""
                ),
                normal,
            ),
            Spacer(1, 4 * mm),
        ]
        rows: list[list[str]] = [["Date", "Description", "Debit", "Credit", "Balance"]]
        for row in statement.rows:
            rows.append(
                [
                    row.row_date.isoformat(),
                    row.description,
                    format_inr(row.debit) if row.debit else "-",
                    format_inr(row.credit) if row.credit else "-",
                    format_inr(row.balance),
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
                    ("ALIGN", (2, 0), (-1, -1), "RIGHT"),
                ]
            )
        )
        story.append(table)
        story.append(Spacer(1, 5 * mm))
        story.append(
            Paragraph(
                f"<b>Closing balance due: {format_inr(statement.closing_balance)}</b>",
                normal,
            )
        )
        story.append(Spacer(1, 6 * mm))
        story.append(Paragraph("This is a computer-generated statement.", small))
        doc.build(story)
        filename = f"statement-{statement.party_name.replace(' ', '-').lower()}.pdf"
        return buffer.getvalue(), filename
