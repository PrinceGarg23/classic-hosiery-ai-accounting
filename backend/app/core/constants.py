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
    EXPENSES_SUMMARY = "expenses_summary"
    PROFIT_SUMMARY = "profit_summary"
    GST_PAYABLE = "gst_payable"
    HELP = "help"


# --- Auth --------------------------------------------------------------------
JWT_ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60 * 12
PASSWORD_MIN_LENGTH = 8
PBKDF2_ITERATIONS = 600_000
TOKEN_TYPE_BEARER = "bearer"

# --- Assistant / LLM ---------------------------------------------------------
LLM_PROVIDER_RULE_BASED = "rule_based"
LLM_PROVIDER_OPENAI_COMPATIBLE = "openai_compatible"
DEFAULT_LLM_MODEL = "gpt-4o-mini"
DEFAULT_LLM_BASE_URL = "https://api.openai.com/v1"
LLM_TIMEOUT_SECONDS = 20

# --- Invoice -----------------------------------------------------------------
INVOICE_TITLE = "TAX INVOICE"
DEMO_BUSINESS_GSTIN = "07ABCDE1234F1Z5"  # fictional, format-valid only
DEMO_BUSINESS_ADDRESS = "Demo Market, Delhi (dummy address)"


class UserRole(StrEnum):
    """Access roles: owner, shop staff, external accountant."""

    ADMIN = "admin"
    STAFF = "staff"
    ACCOUNTANT = "accountant"


# --- Reports -----------------------------------------------------------------
# Receivables ageing bands: (label, max age in days inclusive; None = older than all).
AGEING_BUCKETS: list[tuple[str, int | None]] = [
    ("0-30 days", 30),
    ("31-60 days", 60),
    ("61-90 days", 90),
    ("90+ days", None),
]

# --- Production hardening ----------------------------------------------------
READINESS_PATH = "/ready"
REQUEST_ID_HEADER = "X-Request-ID"
LOGIN_PATH_SUFFIX = "/auth/login"
DEFAULT_LOGIN_RATE_LIMIT_ATTEMPTS = 10
DEFAULT_LOGIN_RATE_LIMIT_WINDOW_SECONDS = 300
SECURITY_HEADERS: dict[str, str] = {
    "X-Content-Type-Options": "nosniff",
    "X-Frame-Options": "DENY",
    "Referrer-Policy": "no-referrer",
    "Permissions-Policy": "camera=(), microphone=(), geolocation=()",
    "Cross-Origin-Opener-Policy": "same-origin",
}
HSTS_HEADER_VALUE = "max-age=31536000; includeSubDomains"
CORS_ALLOW_METHODS = ["GET", "POST", "PATCH", "DELETE", "OPTIONS"]
CORS_ALLOW_HEADERS = ["Authorization", "Content-Type", REQUEST_ID_HEADER]
APP_VERSION = "0.2.0"

# --- CSV data exchange -------------------------------------------------------
CSV_MEDIA_TYPE = "text/csv; charset=utf-8"
MAX_CSV_IMPORT_BYTES = 2 * 1024 * 1024
MAX_CSV_IMPORT_ROWS = 5000
PARTY_CSV_FIELDS = [
    "name",
    "party_type",
    "gstin",
    "phone",
    "city",
    "state_code",
    "address",
    "opening_balance",
]
ITEM_CSV_FIELDS = [
    "sku",
    "name",
    "category",
    "hsn_code",
    "gst_rate",
    "unit",
    "purchase_price",
    "sale_price",
    "stock_quantity",
]
ENTRY_CSV_FIELDS = [
    "entry_type",
    "entry_date",
    "invoice_number",
    "party_name",
    "party_gstin",
    "item_sku",
    "quantity",
    "unit_price",
    "amount_paid",
    "notes",
]

# --- Real-shop readiness: audit, settings, stock adjustments -----------------
SETTINGS_SINGLETON_ID = 1
SYSTEM_ACTOR_EMAIL = "system"
WHATSAPP_SHARE_BASE_URL = "https://wa.me"
DEFAULT_COUNTRY_CODE = "91"  # India; prepended to 10-digit party phones
APP_VERSION = "0.4.0"


class AuditAction(StrEnum):
    """What happened to a record."""

    CREATED = "created"
    UPDATED = "updated"
    DELETED = "deleted"
    PAYMENT = "payment"
    STOCK_ADJUSTMENT = "stock_adjustment"
    PASSWORD_RESET = "password_reset"
    DEMO_RESET = "demo_reset"
    IMPORTED = "imported"


class AuditEntity(StrEnum):
    """Record kinds tracked in the audit trail."""

    ENTRY = "entry"
    PARTY = "party"
    ITEM = "item"
    USER = "user"
    SETTINGS = "settings"
    EXPENSE = "expense"
    PAYMENT = "payment"
    PURCHASE_ORDER = "purchase_order"
    NOTE = "note"


class AdjustmentReason(StrEnum):
    """Why stock was corrected outside a sale/purchase bill."""

    DAMAGE = "damage"
    COUNT_CORRECTION = "count_correction"
    OPENING_STOCK = "opening_stock"
    SAMPLE = "sample"
    OTHER = "other"


# --- Accounts: expenses, payments, GST filing reports ------------------------
class ExpenseCategory(StrEnum):
    """Operating expense categories for a wholesale shop."""

    RENT = "rent"
    SALARY = "salary"
    TRANSPORT = "transport"
    PACKING = "packing"
    UTILITIES = "utilities"
    MARKETING = "marketing"
    MAINTENANCE = "maintenance"
    OTHER = "other"


class PaymentMode(StrEnum):
    """How money moved for a receipt, payment, or expense."""

    CASH = "cash"
    UPI = "upi"
    BANK_TRANSFER = "bank_transfer"
    CHEQUE = "cheque"
    CARD = "card"
    OTHER = "other"


class PaymentDirection(StrEnum):
    """Receipt = money in from a customer; payment = money out to a supplier."""

    RECEIPT = "receipt"
    PAYMENT = "payment"


GSTR1_CSV_FIELDS = [
    "invoice_date",
    "invoice_number",
    "party_name",
    "party_gstin",
    "supply_type",
    "place_of_supply",
    "taxable_value",
    "cgst_amount",
    "sgst_amount",
    "igst_amount",
    "total_tax",
    "total_amount",
]
GSTR3B_CSV_FIELDS = [
    "section",
    "taxable_value",
    "cgst_amount",
    "sgst_amount",
    "igst_amount",
    "total_tax",
]
STATEMENT_TITLE = "PARTY STATEMENT"
SEARCH_RESULT_LIMIT = 8

# --- Inventory plus: purchase orders, notes, labels, daily closing -----------
APP_VERSION = "0.5.0"
LABEL_COPIES_DEFAULT = 1
LABEL_COPIES_MAX = 100


class PurchaseOrderStatus(StrEnum):
    """Lifecycle of a purchase order to a supplier."""

    DRAFT = "draft"
    ORDERED = "ordered"
    PARTIALLY_RECEIVED = "partially_received"
    RECEIVED = "received"
    CANCELLED = "cancelled"


class NoteType(StrEnum):
    """Credit note = sales return; debit note = purchase return."""

    CREDIT = "credit"
    DEBIT = "debit"
