"""Centralised constants — the single source of truth for shared values.

No magic strings or numbers elsewhere in the codebase: API prefixes, enum
values, GST parameters, pagination bounds and brand tokens are defined here
and imported wherever needed. The frontend mirrors the brand tokens in
``frontend/src/theme/tokens.ts`` — keep the two in sync.
"""

from decimal import Decimal
from enum import StrEnum

# --- API -------------------------------------------------------------------
API_V1_PREFIX = "/api/v1"
HEALTH_PATH = "/health"

# --- Pagination --------------------------------------------------------------
DEFAULT_PAGE_SKIP = 0
DEFAULT_PAGE_LIMIT = 50
MAX_PAGE_LIMIT = 200

# --- Money / GST -------------------------------------------------------------
MONEY_QUANTIZE = Decimal("0.01")  # paise precision
ZERO_MONEY = Decimal("0.00")
GST_RATE_MIN = Decimal("0")
GST_RATE_MAX = Decimal("28")
DEFAULT_GST_RATE = Decimal("5")  # most hosiery items fall in the 5% slab
DEFAULT_BUSINESS_STATE_CODE = "07"  # Delhi
STATE_CODE_LENGTH = 2
GSTIN_LENGTH = 15
# Standard GSTIN format: 2-digit state, 10-char PAN, entity code, 'Z', checksum.
GSTIN_PATTERN = r"^[0-9]{2}[A-Z]{5}[0-9]{4}[A-Z][1-9A-Z]Z[0-9A-Z]$"

# --- Inventory ---------------------------------------------------------------
DEFAULT_LOW_STOCK_THRESHOLD = 50
DEFAULT_UNIT = "pair"

# --- Brand (Classic Hosiery identity: navy / orange / cream) -----------------
BRAND_NAME = "Classic Hosiery"
BRAND_NAVY = "#14213D"
BRAND_ORANGE = "#F59E0B"
BRAND_CREAM = "#FAF6EF"


class PartyType(StrEnum):
    """Whether a party buys from us, sells to us, or both."""

    CUSTOMER = "customer"
    SUPPLIER = "supplier"
    BOTH = "both"


class EntryType(StrEnum):
    """Direction of a ledger entry (bill)."""

    SALE = "sale"
    PURCHASE = "purchase"


class PaymentStatus(StrEnum):
    """Derived from amount paid vs bill total; never stored as free text."""

    PAID = "paid"
    PARTIAL = "partial"
    UNPAID = "unpaid"


class AssistantIntent(StrEnum):
    """Intents the natural-language assistant can answer (Phase 1 parser)."""

    TOP_SELLING_ITEM = "top_selling_item"
    LOW_STOCK = "low_stock"
    OUTSTANDING_DUES = "outstanding_dues"
    SALES_SUMMARY = "sales_summary"
    HELP = "help"
