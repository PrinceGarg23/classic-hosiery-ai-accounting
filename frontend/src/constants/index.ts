/**
 * Centralised frontend constants — no magic strings/numbers in components.
 * All user-facing copy is professional English.
 */
const envBase = (import.meta.env.VITE_API_BASE_URL as string | undefined)?.replace(/\/$/, "");
export const API_BASE = envBase ? `${envBase}/api/v1` : "/api/v1";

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
  dataExport: (kind: string) => `${API_BASE}/data/export/${kind}.csv`,
  dataImport: (kind: string) => `${API_BASE}/data/import/${kind}`,
} as const;

export const APP_NAME = "Classic Hosiery";
export const APP_TAGLINE = "AI Accounting Assistant";
export const LOW_STOCK_THRESHOLD = 50;
export const AssistantPlaceholder =
  "Ask about sales, receivables, or low stock — e.g. What sold the most this month?";

export const Labels = {
  dashboard: "Dashboard",
  dashboardSubtitle: "Business performance at a glance",
  stockValue: "Inventory Value",
  receivables: "Receivables",
  payables: "Payables",
  salesToday: "Sales Today",
  salesThisMonth: "Sales This Month",
  lowStock: "Low-Stock Items",
  askAssistant: "Business Assistant",
  assistantHint: "Answers are computed from your ledger data.",
  ask: "Ask",
  loading: "Loading…",
  backendOffline:
    "Unable to connect to the server. Please check that the API is running and try again.",
  salesTrend: "Sales Trend",
  salesTrendHint: "Daily sales from recent invoices",
  receivablesByParty: "Receivables by Party",
  topProducts: "Top Products This Month",
  noChartData: "No data available yet. Record your first sale to see insights here.",
  requiredField: "This field is required.",
  invalidAmount: "Enter a valid amount greater than zero.",
  saveFailed: "Unable to save. Please review the details and try again.",
} as const;

export const invoicePdfPath = (entryId: number) =>
  `${ApiPaths.entries}/${entryId}/invoice.pdf`;

export const NavLabels = {
  home: "Home", bills: "Invoices", parties: "Parties", items: "Products", reports: "Reports",
} as const;

export const ActionLabels = {
  search: "Search…", edit: "Edit", delete: "Delete", cancel: "Cancel",
  saveChanges: "Save Changes", details: "Details", hideDetails: "Hide Details",
  recordPayment: "Record Payment", paymentAmount: "Payment amount (₹)",
  balanceDue: "Balance Due", paid: "Paid", total: "Total", stock: "Stock",
  confirmDelete: "Delete this record permanently? This action cannot be undone.",
  noResults: "No results found.", notes: "Notes",
  subtotal: "Subtotal", invoice: "Invoice",
} as const;

export const StorageKeys = { authToken: "ch_auth_token" } as const;

export const AuthLabels = {
  loginTitle: "Sign in to your account",
  loginSubtitle: "GST billing, inventory, and receivables — in one place.",
  email: "Email address",
  password: "Password",
  login: "Sign In",
  signingIn: "Signing in…",
  logout: "Sign Out",
  loginFailed: "Invalid email or password. Please try again.",
  demoHint: "Demo access: admin@demo.example.com / admin-demo-123",
  recentEntries: "Invoices",
  downloadInvoice: "Download Invoice PDF",
  noEntries: "No invoices yet. Create your first sale or purchase entry from the dashboard.",
} as const;

export const FormLabels = {
  newEntry: "New Entry",
  newEntryHint: "Record a sale or purchase. GST and stock update automatically.",
  editEntry: "Edit Invoice",
  newParty: "Add Party",
  editParty: "Edit Party",
  newItem: "Add Product",
  editItem: "Edit Product",
  entryType: "Entry type",
  sale: "Sale",
  purchase: "Purchase / Import",
  party: "Party",
  item: "Product",
  selectParty: "Select a party",
  selectItem: "Select a product",
  quantity: "Quantity",
  unitPrice: "Unit price (₹, excluding GST)",
  invoiceNumber: "Invoice number",
  amountPaid: "Amount paid (₹)",
  save: "Save",
  saved: "Saved successfully.",
  name: "Name",
  partyType: "Party type",
  customer: "Customer",
  supplier: "Supplier",
  both: "Customer & Supplier",
  gstin: "GSTIN (optional)",
  city: "City",
  stateCode: "State code (07 = Delhi)",
  phone: "Phone (optional)",
  sku: "SKU",
  category: "Category",
  hsn: "HSN code",
  gstRate: "GST rate (%)",
  unit: "Unit",
  purchasePrice: "Purchase price (₹)",
  salePrice: "Sale price (₹)",
  openingStock: "Opening stock",
  reports: "Reports",
  reportsHint: "GST, receivables ageing, and product performance.",
  gstSummary: "GST Summary — This Month",
  outputTax: "Output tax (sales)",
  inputTax: "Input credit (purchases)",
  netPayable: "Net GST payable",
  receivablesAgeing: "Receivables Ageing",
  salesByItem: "Sales by Product — This Month",
  totalDue: "Total receivables",
  noDues: "No outstanding receivables.",
  noSales: "No sales recorded this month.",
} as const;

export const EntryTypes = { sale: "sale", purchase: "purchase" } as const;

export const FilterLabels = {
  dateRange: "Date range",
  today: "Today",
  last7Days: "Last 7 days",
  thisMonth: "This month",
  custom: "Custom",
  from: "From",
  to: "To",
  apply: "Apply",
  clear: "Clear filters",
  salesInRange: "Sales in Range",
  purchasesInRange: "Purchases in Range",
  searchInvoices: "Search invoice, party, or notes…",
  allTypes: "All types",
  allStatuses: "All statuses",
  paid: "Paid",
  partial: "Partially paid",
  unpaid: "Unpaid",
  sale: "Sales",
  purchase: "Purchases",
} as const;

export const LineLabels = {
  lines: "Invoice lines",
  addLine: "Add line",
  removeLine: "Remove line",
  lineTotal: "Line total",
  estimatedSubtotal: "Estimated subtotal (excluding GST)",
  entryDate: "Date",
  notes: "Notes (optional)",
} as const;

export const DataLabels = {
  title: "Data Export & Import",
  hint: "Download CSV backups, or import parties, products, and invoices. Duplicates are skipped automatically.",
  exportParties: "Export Parties",
  exportItems: "Export Products",
  exportEntries: "Export Invoices",
  importParties: "Import Parties CSV",
  importItems: "Import Products CSV",
  importEntries: "Import Invoices CSV",
  adminOnly: "Import is available to administrators only.",
  imported: "Import complete",
  created: "created",
  skipped: "skipped",
  backupNote: "Tip: export all three files regularly and keep them as your backup.",
} as const;

export const ToastLabels = { dismiss: "Dismiss notification" } as const;
export const A11yLabels = {
  skipToContent: "Skip to main content",
  mainNavigation: "Main navigation",
} as const;
export const PartyTypes = ["customer", "supplier", "both"] as const;
export const DefaultStateCode = "07";
export const DefaultGstRate = "5";
export const DefaultUnit = "pair";
