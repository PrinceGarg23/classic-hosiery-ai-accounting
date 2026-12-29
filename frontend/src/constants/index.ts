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
  users: `${API_BASE}/auth/users`,
  settings: `${API_BASE}/settings`,
  demoReset: `${API_BASE}/settings/demo/reset`,
  audit: `${API_BASE}/audit`,
  expenses: `${API_BASE}/expenses`,
  expenseSummary: `${API_BASE}/expenses/summary`,
  payments: `${API_BASE}/payments`,
  search: `${API_BASE}/search`,
  gstr1: `${API_BASE}/reports/gstr1`,
  gstr1Csv: `${API_BASE}/reports/gstr1.csv`,
  gstr3b: `${API_BASE}/reports/gstr3b`,
  gstr3bCsv: `${API_BASE}/reports/gstr3b.csv`,
  profit: `${API_BASE}/reports/profit`,
  purchaseOrders: `${API_BASE}/purchase-orders`,
  notes: `${API_BASE}/notes`,
  productLabels: `${API_BASE}/product-labels`,
  dailyClosing: `${API_BASE}/reports/daily-closing`,
} as const;

export const APP_NAME = "Classic Hosiery";
export const APP_TAGLINE = "AI Accounting Assistant";
export const LOW_STOCK_THRESHOLD = 50;
export const AssistantPlaceholder =
  "Ask about sales, expenses, profit, GST payable, or low stock.";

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
  settings: "Settings", accounts: "Accounts", inventory: "Inventory",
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

export const userPath = (id: number) => `${ApiPaths.users}/${id}`;
export const userPasswordPath = (id: number) => `${ApiPaths.users}/${id}/password`;
export const itemAdjustmentsPath = (id: number) => `${ApiPaths.items}/${id}/adjustments`;
export const invoiceSharePath = (id: number) => `${ApiPaths.entries}/${id}/share`;

export const SettingsLabels = {
  title: "Settings",
  subtitle: "Business profile, team access, and activity history.",
  businessProfile: "Business Profile",
  profileHint: "Printed on every tax invoice. State code decides CGST/SGST vs IGST.",
  businessName: "Business name",
  address: "Address",
  email: "Email (optional)",
  stateCode: "State code (07 = Delhi)",
  saveProfile: "Save Profile",
  demoMode: "Demo mode",
  demoBanner: "Demo mode is on — you are viewing sample data, not real shop records.",
  demoHint: "Turn demo mode off before entering real data. Demo reset is disabled while it is off.",
  resetDemo: "Reset Demo Data",
  confirmReset: "Reset all demo data back to the sample dataset? Current demo records will be cleared.",
  users: "Team & Access",
  usersHint: "Create logins, assign roles, deactivate access, or reset passwords.",
  fullName: "Full name",
  role: "Role",
  admin: "Admin",
  staff: "Staff",
  accountant: "Accountant",
  active: "Active",
  inactive: "Inactive",
  addUser: "Add User",
  deactivate: "Deactivate",
  reactivate: "Reactivate",
  resetPassword: "Reset Password",
  newPassword: "New password (min. 8 characters)",
  auditLog: "Audit Log",
  auditHint: "Who created, edited, or deleted records — newest first.",
  noAudit: "No activity recorded yet.",
  adminOnly: "This section is available to administrators only.",
} as const;

export const UserRoles = ["admin", "staff", "accountant"] as const;

export const StockLabels = {
  adjust: "Adjust Stock",
  adjustmentDelta: "Change (+ add / − remove)",
  reason: "Reason",
  damage: "Damage",
  countCorrection: "Count correction",
  openingStock: "Opening stock",
  sample: "Sample / display",
  other: "Other",
  applyAdjustment: "Apply Adjustment",
  reorderLevel: "Low-stock alert level",
  lowStockAlerts: "Low-Stock Alerts",
  lowStockHint: "Products at or below their alert level — time to reorder.",
  remaining: "left",
} as const;

export const AdjustmentReasons = [
  "damage", "count_correction", "opening_stock", "sample", "other",
] as const;

export const ShareLabels = {
  printInvoice: "Print Invoice",
  shareWhatsApp: "Share on WhatsApp",
  taxInvoice: "TAX INVOICE",
  billedTo: "Billed to",
  print: "Print",
  close: "Close",
  item: "Item",
  qty: "Qty",
  rate: "Rate",
  gst: "GST",
  amount: "Amount",
  grandTotal: "Grand Total",
  balanceDue: "Balance Due",
  computerGenerated: "This is a computer-generated invoice.",
} as const;

export const partyStatementPath = (id: number) => `${API_BASE}/reports/party-statement/${id}`;
export const partyStatementPdfPath = (id: number) => `${partyStatementPath(id)}/statement.pdf`;
export const partyReminderPath = (id: number) => `${partyStatementPath(id)}/reminder`;

export const ExpenseCategories = [
  "rent", "salary", "transport", "packing", "utilities", "marketing", "maintenance", "other",
] as const;
export const PaymentModes = ["cash", "upi", "bank_transfer", "cheque", "card", "other"] as const;

export const AccountLabels = {
  title: "Accounts",
  subtitle: "Expenses and every receipt or payment, in one place.",
  expenses: "Expenses",
  expensesHint: "Rent, salary, transport, packing and other operating costs.",
  addExpense: "Add Expense",
  category: "Category",
  expenseDate: "Date",
  amount: "Amount (₹)",
  paymentMode: "Payment mode",
  vendor: "Paid to (optional)",
  monthlyTotal: "Expenses This Month",
  noExpenses: "No expenses recorded yet.",
  paymentsLedger: "Payments Ledger",
  paymentsHint: "All receipts from customers and payments to suppliers.",
  totalReceipts: "Receipts",
  totalPayments: "Payments",
  netMovement: "Net Movement",
  receipt: "Receipt",
  payment: "Payment",
  allParties: "All parties",
  allModes: "All modes",
  allDirections: "Receipts & payments",
  reference: "Reference (optional)",
  noPayments: "No payments recorded yet.",
  categoryLabels: {
    rent: "Rent", salary: "Salary", transport: "Transport", packing: "Packing",
    utilities: "Utilities", marketing: "Marketing", maintenance: "Maintenance", other: "Other",
  } as Record<string, string>,
  modeLabels: {
    cash: "Cash", upi: "UPI", bank_transfer: "Bank Transfer",
    cheque: "Cheque", card: "Card", other: "Other",
  } as Record<string, string>,
} as const;

export const ReportLabels = {
  gstr1: "GSTR-1 — Outward Supplies (This Month)",
  gstr1Hint: "Invoice-wise sales register with B2B/B2C split and HSN summary. Reconcile with your accountant before filing.",
  gstr3b: "GSTR-3B — Summary (This Month)",
  gstr3bHint: "Output tax, input tax credit, and net payable by head.",
  profit: "Profit Estimate (This Month)",
  profitHint: "Sales minus cost of goods (purchase price) minus expenses. An estimate for decisions, not audited profit.",
  downloadCsv: "Download CSV",
  invoices: "Invoices",
  b2b: "B2B taxable",
  b2c: "B2C taxable",
  taxable: "Taxable value",
  totalTax: "Total tax",
  outward: "Outward supplies",
  inputCredit: "Input tax credit",
  netPayable: "Net tax payable",
  sales: "Sales (taxable)",
  cogs: "Cost of goods sold",
  grossProfit: "Gross profit",
  expenses: "Expenses",
  netProfit: "Net profit estimate",
  margin: "margin",
  statement: "Statement",
  downloadStatement: "Statement PDF",
  printStatement: "Print Statement",
  sendReminder: "WhatsApp Reminder",
  closingBalance: "Closing balance due",
  openingBalance: "Opening balance",
  totalBilled: "Total billed",
  totalPaid: "Total paid",
  date: "Date",
  description: "Description",
  debit: "Debit",
  credit: "Credit",
  balance: "Balance",
  noStatementRows: "No bills or payments for this party yet.",
} as const;

export const SearchLabels = {
  placeholder: "Search parties, products, invoices…",
  hint: "Ctrl+K",
  parties: "Parties",
  items: "Products",
  entries: "Invoices",
  expenses: "Expenses",
  noResults: "No matches found.",
  shortcutsTitle: "Keyboard shortcuts",
  shortcutsHint: "Ctrl/Cmd+K search · Alt+1–8 switch views · Esc close",
} as const;

export const InventoryLabels = {
  title: "Inventory Plus",
  subtitle: "Purchase orders, returns, labels, and daily closing.",
  purchaseOrders: "Purchase Orders",
  purchaseOrdersHint: "Order from a supplier; receiving goods creates the purchase bill and adds stock.",
  newOrder: "New Purchase Order",
  supplier: "Supplier",
  selectSupplier: "Select a supplier",
  orderDate: "Order date",
  reference: "Reference (optional)",
  createOrder: "Create Order",
  receive: "Receive Goods",
  receiveHint: "Enter quantities received now. A purchase bill is created automatically.",
  receiptInvoice: "Supplier invoice number (optional)",
  confirmReceipt: "Confirm Receipt",
  cancelOrder: "Cancel Order",
  pending: "pending",
  received: "received",
  noOrders: "No purchase orders yet.",
  notes: "Credit / Debit Notes",
  notesHint: "Credit note for a sales return, debit note for a purchase return. Stock and balance adjust automatically.",
  noteType: "Note type",
  creditNote: "Credit Note (Sales Return)",
  debitNote: "Debit Note (Purchase Return)",
  bill: "Original bill",
  selectBill: "Select a bill",
  returnQuantity: "Return quantity",
  reason: "Reason (optional)",
  createNote: "Create Note",
  noNotes: "No credit or debit notes yet.",
  labels: "Barcode / SKU Labels",
  labelsHint: "Choose copies per product, then print the label sheet.",
  copies: "Copies",
  printLabels: "Print Label Sheet",
  dailyClosing: "Daily Closing",
  dailyClosingHint: "Sales, purchases, receipts, payments, expenses, and net cash for the day.",
  closingDate: "Closing date",
  sales: "Sales",
  purchases: "Purchases",
  receipts: "Receipts",
  payments: "Payments",
  expenses: "Expenses",
  cashIn: "Cash In",
  cashOut: "Cash Out",
  netCash: "Net Cash",
  byMode: "Money movement by mode",
  mode: "Mode",
  moneyIn: "In",
  moneyOut: "Out",
  net: "Net",
  statusLabels: {
    draft: "Draft", ordered: "Ordered", partially_received: "Partially Received",
    received: "Received", cancelled: "Cancelled",
  } as Record<string, string>,
} as const;
