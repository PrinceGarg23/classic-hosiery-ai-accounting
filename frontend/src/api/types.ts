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
