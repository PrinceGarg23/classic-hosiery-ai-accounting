/**
 * TypeScript mirrors of the backend Pydantic schemas.
 * Keep in sync with backend/app/schemas/.
 */
export interface DashboardSummary {
  total_parties: number;
  total_items: number;
  stock_value: string; // Decimal serialised as string
  receivables: string;
  payables: string;
  sales_today: string;
  sales_this_month: string;
  sales_in_range: string;
  purchases_in_range: string;
  low_stock_count: number;
  expenses_in_range: string;
  expenses_this_month: string;
  low_stock_items: LowStockAlert[];
}

export interface LowStockAlert {
  item_id: number; sku: string; name: string;
  stock_quantity: number; reorder_level: number; unit: string;
}

export type AssistantIntent =
  | "top_selling_item"
  | "low_stock"
  | "outstanding_dues"
  | "sales_summary"
  | "expenses_summary"
  | "profit_summary"
  | "gst_payable"
  | "help";

export interface AssistantAnswer {
  intent: AssistantIntent;
  answer: string;
  data: Record<string, unknown>;
  provider: string;
}

export type UserRole = "admin" | "staff" | "accountant";

export interface User {
  id: number;
  email: string;
  full_name: string;
  role: UserRole;
  is_active: boolean;
}

export interface TokenResponse {
  access_token: string;
  token_type: string;
  user: User;
}

export interface EntryLine {
  id: number; item_id: number; quantity: number;
  unit_price: string; gst_rate: string; line_total: string;
}
export interface Entry {
  id: number;
  entry_type: "sale" | "purchase";
  party_id: number;
  entry_date: string;
  invoice_number: string | null;
  total_amount: string;
  amount_paid: string;
  balance_due: string;
  status: "paid" | "partial" | "unpaid";
  subtotal: string; cgst_amount: string; sgst_amount: string;
  igst_amount: string; notes: string | null; lines: EntryLine[];
}

export interface Party {
  id: number;
  name: string;
  party_type: "customer" | "supplier" | "both";
  gstin: string | null;
  city: string | null;
  state_code: string;
  phone: string | null;
}

export interface Item {
  id: number;
  sku: string;
  name: string;
  category: string;
  stock_quantity: number;
  purchase_price: string;
  sale_price: string;
  hsn_code: string; gst_rate: string; unit: string; reorder_level: number;
}

export interface ImportResult {
  created: number;
  skipped: number;
  errors: string[];
}

export type DataKind = "parties" | "items" | "entries";

export interface EntryFilters {
  search?: string;
  entryType?: string;
  status?: string;
  dateFrom?: string;
  dateTo?: string;
}

export interface GstSummaryRow {
  entry_type: string;
  bill_count: number;
  taxable_value: string;
  total_tax: string;
  total_amount: string;
}

export interface GstSummary {
  year: number;
  month: number;
  sales: GstSummaryRow;
  purchases: GstSummaryRow;
  net_tax_payable: string;
}

export interface AgeingBucket {
  label: string;
  amount: string;
  bill_count: number;
}

export interface PartyLedgerRow {
  party_id: number;
  party_name: string;
  balance_due: string;
  buckets: AgeingBucket[];
}

export interface PartyLedgerReport {
  as_of: string;
  total_balance_due: string;
  rows: PartyLedgerRow[];
}

export interface SalesByItemRow {
  item_id: number;
  sku: string;
  name: string;
  quantity_sold: number;
  taxable_revenue: string;
}

export interface SalesByItemReport {
  total_quantity: number;
  total_taxable_revenue: string;
  rows: SalesByItemRow[];
}

export interface BusinessSettings {
  business_name: string;
  gstin: string | null;
  address: string | null;
  phone: string | null;
  email: string | null;
  state_code: string;
  demo_mode: boolean;
}

export interface AuditEntry {
  id: number;
  user_id: number | null;
  user_email: string;
  action: string;
  entity_type: string;
  entity_id: number | null;
  summary: string;
  details: string | null;
  created_at: string;
}

export interface StockAdjustment {
  id: number;
  item_id: number;
  quantity_delta: number;
  resulting_stock: number;
  reason: string;
  notes: string | null;
  created_at: string;
}

export interface InvoiceShare {
  whatsapp_url: string;
  message: string;
  party_phone: string | null;
  note: string;
}

export interface DemoResetResult {
  message: string;
  parties: number;
  items: number;
  entries: number;
}

export interface Expense {
  id: number;
  category: string;
  expense_date: string;
  amount: string;
  payment_mode: string;
  vendor_name: string | null;
  notes: string | null;
}

export interface ExpenseSummary {
  year: number;
  month: number;
  total_amount: string;
  expense_count: number;
  by_category: { category: string; amount: string; count: number }[];
}

export interface PaymentRow {
  id: number;
  entry_id: number;
  party_id: number;
  party_name: string;
  entry_type: string;
  invoice_number: string | null;
  direction: "receipt" | "payment";
  payment_date: string;
  amount: string;
  mode: string;
  reference: string | null;
  notes: string | null;
}

export interface PaymentLedger {
  total_receipts: string;
  total_payments: string;
  net_movement: string;
  rows: PaymentRow[];
}

export interface Gstr1Report {
  year: number; month: number; invoice_count: number;
  b2b_taxable_value: string; b2c_taxable_value: string;
  total_taxable_value: string; total_tax: string; total_amount: string;
  rows: {
    entry_id: number; invoice_date: string; invoice_number: string | null;
    party_name: string; party_gstin: string | null; supply_type: string;
    place_of_supply: string; taxable_value: string; total_tax: string;
    total_amount: string;
  }[];
  hsn_summary: { hsn_code: string; quantity: number; taxable_value: string; total_tax: string }[];
}

export interface Gstr3bReport {
  year: number; month: number;
  outward: { section: string; taxable_value: string; total_tax: string };
  input_credit: { section: string; taxable_value: string; total_tax: string };
  net_cgst_payable: string; net_sgst_payable: string;
  net_igst_payable: string; net_tax_payable: string;
}

export interface ProfitReport {
  year: number; month: number;
  sales_taxable_value: string; cost_of_goods_sold: string;
  gross_profit: string; total_expenses: string;
  net_profit_estimate: string;
  gross_margin_percent: string; net_margin_percent: string;
}

export interface PartyStatement {
  party_id: number; party_name: string; party_type: string;
  party_gstin: string | null; party_phone: string | null;
  opening_balance: string; total_billed: string; total_paid: string;
  closing_balance: string;
  rows: { row_date: string; description: string; debit: string; credit: string; balance: string }[];
}

export interface OutstandingReminder {
  party_id: number; party_name: string; outstanding_amount: string;
  whatsapp_url: string; message: string; party_phone: string | null; note: string;
}

export interface SearchHit { kind: string; id: number; title: string; subtitle: string; }
export interface GlobalSearchResult {
  query: string; parties: SearchHit[]; items: SearchHit[];
  entries: SearchHit[]; expenses: SearchHit[];
}

export interface PurchaseOrderLine {
  id: number; item_id: number; quantity_ordered: number;
  quantity_received: number; quantity_pending: number;
  unit_price: string; line_total: string;
}
export interface PurchaseOrder {
  id: number; party_id: number; order_date: string;
  expected_date: string | null; status: string;
  reference: string | null; notes: string | null;
  total_amount: string; lines: PurchaseOrderLine[];
}
export interface CreditDebitNote {
  id: number; note_type: "credit" | "debit"; entry_id: number;
  party_id: number; note_date: string; note_number: string | null;
  reason: string | null; subtotal: string; total_amount: string;
  cgst_amount: string; sgst_amount: string; igst_amount: string;
  lines: { id: number; item_id: number; quantity: number; unit_price: string }[];
}
export interface ProductLabel {
  item_id: number; sku: string; name: string; category: string;
  sale_price: string; unit: string; barcode_value: string;
}
export interface DailyClosing {
  closing_date: string; sales_count: number; sales_total: string;
  purchases_count: number; purchases_total: string;
  receipts_total: string; payments_total: string; expenses_total: string;
  credit_notes_total: string; debit_notes_total: string;
  cash_in: string; cash_out: string; net_cash: string;
  by_mode: { mode: string; money_in: string; money_out: string; net: string }[];
}
