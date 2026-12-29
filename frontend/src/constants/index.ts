/**
 * Centralised frontend constants — no magic strings/numbers in components.
 * API paths mirror the backend routes under /api/v1.
 */
export const API_BASE = "/api/v1";

export const ApiPaths = {
  health: `${API_BASE}/health`,
  parties: `${API_BASE}/parties`,
  items: `${API_BASE}/items`,
  lowStockItems: `${API_BASE}/items/low-stock`,
  entries: `${API_BASE}/entries`,
  dashboardSummary: `${API_BASE}/dashboard/summary`,
  assistantQuery: `${API_BASE}/assistant/query`,
  login: `${API_BASE}/auth/login`,
  me: `${API_BASE}/auth/me`,
  gstSummary: `${API_BASE}/reports/gst-summary`,
  partyLedger: `${API_BASE}/reports/party-ledger`,
  salesByItem: `${API_BASE}/reports/sales-by-item`,
} as const;

export const APP_NAME = "Classic Hosiery";
export const APP_TAGLINE = "AI Accounting Assistant";

/** Matches backend DEFAULT_LOW_STOCK_THRESHOLD. */
export const LOW_STOCK_THRESHOLD = 50;

export const AssistantPlaceholder =
  "Poochho kuch bhi — jaise: is mahine sabse zyada kya bika?";

export const Labels = {
  stockValue: "Stock Value",
  receivables: "Udhaar (Receivables)",
  payables: "Payables",
  salesToday: "Aaj ki Sale",
  salesThisMonth: "Is Mahine ki Sale",
  lowStock: "Low Stock Items",
  askAssistant: "Assistant se poochho",
  ask: "Poochho",
  loading: "Load ho raha hai…",
  backendOffline:
    "Backend se connect nahi ho paya. Kya API chal rahi hai (uvicorn app.main:app)?",
} as const;

export const invoicePdfPath = (entryId: number) =>
  `${ApiPaths.entries}/${entryId}/invoice.pdf`;

export const StorageKeys = { authToken: "ch_auth_token" } as const;

export const AuthLabels = {
  loginTitle: "Login karo",
  email: "Email",
  password: "Password",
  login: "Login",
  logout: "Logout",
  loginFailed: "Email ya password galat hai.",
  demoHint: "Demo: admin@demo.example.com / admin-demo-123",
  recentEntries: "Recent Bills",
  downloadInvoice: "Invoice PDF",
  noEntries: "Abhi koi bill nahi hai.",
} as const;

export const FormLabels = {
  newEntry: "Nayi Entry (Sale / Purchase-Import)",
  newParty: "Nayi Party",
  newItem: "Naya Item",
  entryType: "Entry type",
  sale: "Sale",
  purchase: "Purchase / Import",
  party: "Party",
  item: "Item",
  quantity: "Quantity",
  unitPrice: "Rate (per piece, GST extra)",
  invoiceNumber: "Invoice / Bill number",
  amountPaid: "Abhi paid amount",
  save: "Save karo",
  saved: "Save ho gaya ✓",
  name: "Naam",
  partyType: "Party type",
  customer: "Customer",
  supplier: "Supplier",
  both: "Dono",
  gstin: "GSTIN (optional)",
  city: "City",
  stateCode: "State code (07 = Delhi)",
  phone: "Phone (optional)",
  sku: "SKU code",
  category: "Category",
  hsn: "HSN code",
  gstRate: "GST rate %",
  unit: "Unit",
  purchasePrice: "Purchase rate",
  salePrice: "Sale rate",
  openingStock: "Opening stock",
  reports: "Reports",
  gstSummary: "GST Summary (is mahine)",
  outputTax: "Output tax (sale par)",
  inputTax: "Input credit (purchase par)",
  netPayable: "Net GST payable",
  udhaarAgeing: "Udhaar Ageing",
  salesByItem: "Item-wise Sale (is mahine)",
  totalDue: "Total udhaar",
  noDues: "Koi udhaar pending nahi 🎉",
} as const;

export const EntryTypes = { sale: "sale", purchase: "purchase" } as const;
export const PartyTypes = ["customer", "supplier", "both"] as const;
export const DefaultStateCode = "07";
export const DefaultGstRate = "5";
export const DefaultUnit = "pair";
