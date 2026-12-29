/**
 * The only place that talks to the backend. Components call these
 * functions; they never use fetch directly. The JWT (from login) is
 * attached here so no component handles tokens itself.
 */
import {
  ApiPaths, StorageKeys, invoicePdfPath, invoiceSharePath,
  itemAdjustmentsPath, partyReminderPath, partyStatementPath,
  partyStatementPdfPath, userPasswordPath, userPath,
} from "../constants";
import type {
  AssistantAnswer,
  AuditEntry,
  BusinessSettings,
  DashboardSummary,
  DemoResetResult,
  InvoiceShare,
  StockAdjustment,
  DataKind,
  EntryFilters,
  ImportResult,
  Entry,
  GstSummary,
  Item,
  Party,
  PartyLedgerReport,
  SalesByItemReport,
  TokenResponse,
  User,
  Expense,
  ExpenseSummary,
  GlobalSearchResult,
  Gstr1Report,
  Gstr3bReport,
  OutstandingReminder,
  PartyStatement,
  PaymentLedger,
  ProfitReport,
  PurchaseOrder,
  CreditDebitNote,
  ProductLabel,
  DailyClosing,
} from "./types";

export function getToken(): string | null {
  return localStorage.getItem(StorageKeys.authToken);
}

export function setToken(token: string | null): void {
  if (token) localStorage.setItem(StorageKeys.authToken, token);
  else localStorage.removeItem(StorageKeys.authToken);
}

function authHeaders(): Record<string, string> {
  const token = getToken();
  return token ? { Authorization: `Bearer ${token}` } : {};
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(path, {
    headers: { "Content-Type": "application/json", ...authHeaders() },
    ...init,
  });
  if (!response.ok) {
    const body = (await response.json().catch(() => null)) as {
      detail?: string;
    } | null;
    throw new Error(body?.detail ?? `Request failed: ${response.status}`);
  }
  return (await response.json()) as T;
}

export async function login(email: string, password: string): Promise<User> {
  const result = await request<TokenResponse>(ApiPaths.login, {
    method: "POST",
    body: JSON.stringify({ email, password }),
  });
  setToken(result.access_token);
  return result.user;
}

export function fetchMe(): Promise<User> {
  return request<User>(ApiPaths.me);
}

export function fetchDashboardSummary(range?: {
  dateFrom?: string;
  dateTo?: string;
}): Promise<DashboardSummary> {
  const params = new URLSearchParams();
  if (range?.dateFrom) params.set("date_from", range.dateFrom);
  if (range?.dateTo) params.set("date_to", range.dateTo);
  const query = params.toString();
  return request<DashboardSummary>(
    query ? `${ApiPaths.dashboardSummary}?${query}` : ApiPaths.dashboardSummary,
  );
}

export function fetchEntries(filters?: EntryFilters): Promise<Entry[]> {
  const params = new URLSearchParams();
  if (filters?.search) params.set("search", filters.search);
  if (filters?.entryType) params.set("entry_type", filters.entryType);
  if (filters?.status) params.set("status", filters.status);
  if (filters?.dateFrom) params.set("date_from", filters.dateFrom);
  if (filters?.dateTo) params.set("date_to", filters.dateTo);
  const query = params.toString();
  return request<Entry[]>(query ? `${ApiPaths.entries}?${query}` : ApiPaths.entries);
}

/** Download a CSV export (auth header required, so no plain link). */
export async function downloadCsv(kind: DataKind): Promise<void> {
  const response = await fetch(ApiPaths.dataExport(kind), { headers: authHeaders() });
  if (!response.ok) throw new Error(`Export failed: ${response.status}`);
  const blob = await response.blob();
  const url = URL.createObjectURL(blob);
  const link = document.createElement("a");
  link.href = url;
  link.download = `${kind}.csv`;
  link.click();
  URL.revokeObjectURL(url);
}

/** Import CSV text read from a chosen file. */
export async function importCsv(kind: DataKind, text: string): Promise<ImportResult> {
  const response = await fetch(ApiPaths.dataImport(kind), {
    method: "POST",
    headers: { "Content-Type": "text/csv", ...authHeaders() },
    body: text,
  });
  const body = (await response.json().catch(() => null)) as
    | (ImportResult & { detail?: string })
    | null;
  if (!response.ok) throw new Error(body?.detail ?? `Import failed: ${response.status}`);
  return body as ImportResult;
}

export function askAssistant(question: string): Promise<AssistantAnswer> {
  return request<AssistantAnswer>(ApiPaths.assistantQuery, {
    method: "POST",
    body: JSON.stringify({ question }),
  });
}

/** Download a bill's GST invoice PDF (auth header required, so no plain link). */
export async function downloadInvoice(entry: Entry): Promise<void> {
  const response = await fetch(invoicePdfPath(entry.id), {
    headers: authHeaders(),
  });
  if (!response.ok) throw new Error(`Invoice failed: ${response.status}`);
  const blob = await response.blob();
  const url = URL.createObjectURL(blob);
  const link = document.createElement("a");
  link.href = url;
  link.download = `invoice-${entry.invoice_number ?? entry.id}.pdf`;
  link.click();
  URL.revokeObjectURL(url);
}

export function fetchParties(): Promise<Party[]> {
  return request<Party[]>(ApiPaths.parties);
}

export function fetchItems(): Promise<Item[]> {
  return request<Item[]>(ApiPaths.items);
}

export function createParty(payload: Record<string, unknown>): Promise<Party> {
  return request<Party>(ApiPaths.parties, {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export function createItem(payload: Record<string, unknown>): Promise<Item> {
  return request<Item>(ApiPaths.items, {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export function createEntry(payload: Record<string, unknown>): Promise<Entry> {
  return request<Entry>(ApiPaths.entries, {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export function fetchEntry(id: number): Promise<Entry> {
  return request<Entry>(`${ApiPaths.entries}/${id}`);
}
export function recordPayment(
  id: number, amount: string, mode = "cash", reference?: string,
): Promise<Entry> {
  return request<Entry>(`${ApiPaths.entries}/${id}/payments`, {
    method: "POST",
    body: JSON.stringify({ amount, mode, reference: reference || null }),
  });
}
export function updateEntry(id: number, payload: Record<string, unknown>): Promise<Entry> {
  return request<Entry>(`${ApiPaths.entries}/${id}`, {
    method: "PATCH", body: JSON.stringify(payload),
  });
}
async function remove(path: string): Promise<void> {
  const response = await fetch(path, { method: "DELETE", headers: authHeaders() });
  if (!response.ok) throw new Error(`Delete failed: ${response.status}`);
}
export const deleteEntry = (id: number) => remove(`${ApiPaths.entries}/${id}`);
export const deleteParty = (id: number) => remove(`${ApiPaths.parties}/${id}`);
export const deleteItem = (id: number) => remove(`${ApiPaths.items}/${id}`);
export function updateParty(id: number, payload: Record<string, unknown>): Promise<Party> {
  return request<Party>(`${ApiPaths.parties}/${id}`, {
    method: "PATCH", body: JSON.stringify(payload),
  });
}
export function updateItem(id: number, payload: Record<string, unknown>): Promise<Item> {
  return request<Item>(`${ApiPaths.items}/${id}`, {
    method: "PATCH", body: JSON.stringify(payload),
  });
}
export function fetchGstSummary(): Promise<GstSummary> {
  return request<GstSummary>(ApiPaths.gstSummary);
}

export function fetchPartyLedger(): Promise<PartyLedgerReport> {
  return request<PartyLedgerReport>(ApiPaths.partyLedger);
}

export function fetchSalesByItem(): Promise<SalesByItemReport> {
  return request<SalesByItemReport>(ApiPaths.salesByItem);
}

export function fetchSettings(): Promise<BusinessSettings> {
  return request<BusinessSettings>(ApiPaths.settings);
}
export function updateSettings(payload: Record<string, unknown>): Promise<BusinessSettings> {
  return request<BusinessSettings>(ApiPaths.settings, {
    method: "PATCH", body: JSON.stringify(payload),
  });
}
export function resetDemoData(): Promise<DemoResetResult> {
  return request<DemoResetResult>(ApiPaths.demoReset, { method: "POST" });
}
export function fetchUsers(): Promise<User[]> {
  return request<User[]>(ApiPaths.users);
}
export function createUser(payload: Record<string, unknown>): Promise<User> {
  return request<User>(ApiPaths.users, { method: "POST", body: JSON.stringify(payload) });
}
export function updateUser(id: number, payload: Record<string, unknown>): Promise<User> {
  return request<User>(userPath(id), { method: "PATCH", body: JSON.stringify(payload) });
}
export function resetUserPassword(id: number, newPassword: string): Promise<User> {
  return request<User>(userPasswordPath(id), {
    method: "POST", body: JSON.stringify({ new_password: newPassword }),
  });
}
export function fetchAuditLog(): Promise<AuditEntry[]> {
  return request<AuditEntry[]>(`${ApiPaths.audit}?limit=50`);
}
export function adjustStock(
  itemId: number, payload: Record<string, unknown>,
): Promise<StockAdjustment> {
  return request<StockAdjustment>(itemAdjustmentsPath(itemId), {
    method: "POST", body: JSON.stringify(payload),
  });
}
export function fetchInvoiceShare(entryId: number): Promise<InvoiceShare> {
  return request<InvoiceShare>(invoiceSharePath(entryId));
}


export function fetchExpenses(): Promise<Expense[]> {
  return request<Expense[]>(`${ApiPaths.expenses}?limit=100`);
}
export function createExpense(payload: Record<string, unknown>): Promise<Expense> {
  return request<Expense>(ApiPaths.expenses, { method: "POST", body: JSON.stringify(payload) });
}
export function deleteExpense(id: number): Promise<void> {
  return remove(`${ApiPaths.expenses}/${id}`);
}
export function fetchExpenseSummary(): Promise<ExpenseSummary> {
  return request<ExpenseSummary>(ApiPaths.expenseSummary);
}
export interface PaymentFilters {
  partyId?: number; direction?: string; mode?: string;
  dateFrom?: string; dateTo?: string;
}
export function fetchPayments(filters?: PaymentFilters): Promise<PaymentLedger> {
  const params = new URLSearchParams({ limit: "100" });
  if (filters?.partyId) params.set("party_id", String(filters.partyId));
  if (filters?.direction) params.set("direction", filters.direction);
  if (filters?.mode) params.set("mode", filters.mode);
  if (filters?.dateFrom) params.set("date_from", filters.dateFrom);
  if (filters?.dateTo) params.set("date_to", filters.dateTo);
  return request<PaymentLedger>(`${ApiPaths.payments}?${params.toString()}`);
}
export function fetchGstr1(): Promise<Gstr1Report> {
  return request<Gstr1Report>(ApiPaths.gstr1);
}
export function fetchGstr3b(): Promise<Gstr3bReport> {
  return request<Gstr3bReport>(ApiPaths.gstr3b);
}
export function fetchProfit(): Promise<ProfitReport> {
  return request<ProfitReport>(ApiPaths.profit);
}
/** Download a report CSV (auth header required, so no plain link). */
export async function downloadReportCsv(kind: "gstr1" | "gstr3b"): Promise<void> {
  const path = kind === "gstr1" ? ApiPaths.gstr1Csv : ApiPaths.gstr3bCsv;
  const response = await fetch(path, { headers: authHeaders() });
  if (!response.ok) throw new Error(`Export failed: ${response.status}`);
  const blob = await response.blob();
  const url = URL.createObjectURL(blob);
  const link = document.createElement("a");
  link.href = url;
  link.download = `${kind}.csv`;
  link.click();
  URL.revokeObjectURL(url);
}
export function fetchPartyStatement(partyId: number): Promise<PartyStatement> {
  return request<PartyStatement>(partyStatementPath(partyId));
}
export async function downloadPartyStatement(partyId: number, partyName: string): Promise<void> {
  const response = await fetch(partyStatementPdfPath(partyId), { headers: authHeaders() });
  if (!response.ok) throw new Error(`Statement failed: ${response.status}`);
  const blob = await response.blob();
  const url = URL.createObjectURL(blob);
  const link = document.createElement("a");
  link.href = url;
  link.download = `statement-${partyName.replace(/\s+/g, "-").toLowerCase()}.pdf`;
  link.click();
  URL.revokeObjectURL(url);
}
export function fetchPartyReminder(partyId: number): Promise<OutstandingReminder> {
  return request<OutstandingReminder>(partyReminderPath(partyId));
}
export function globalSearch(query: string): Promise<GlobalSearchResult> {
  return request<GlobalSearchResult>(
    `${ApiPaths.search}?q=${encodeURIComponent(query)}`,
  );
}

export function fetchPurchaseOrders(): Promise<PurchaseOrder[]> {
  return request<PurchaseOrder[]>(`${ApiPaths.purchaseOrders}?limit=100`);
}
export function createPurchaseOrder(payload: Record<string, unknown>): Promise<PurchaseOrder> {
  return request<PurchaseOrder>(ApiPaths.purchaseOrders, {
    method: "POST", body: JSON.stringify(payload),
  });
}
export function receiveGoods(
  orderId: number, payload: Record<string, unknown>,
): Promise<{ purchase_order: PurchaseOrder; entry_id: number }> {
  return request(`${ApiPaths.purchaseOrders}/${orderId}/receive`, {
    method: "POST", body: JSON.stringify(payload),
  });
}
export function cancelPurchaseOrder(orderId: number): Promise<PurchaseOrder> {
  return request<PurchaseOrder>(`${ApiPaths.purchaseOrders}/${orderId}/cancel`, {
    method: "POST",
  });
}
export function fetchNotes(): Promise<CreditDebitNote[]> {
  return request<CreditDebitNote[]>(`${ApiPaths.notes}?limit=100`);
}
export function createNote(payload: Record<string, unknown>): Promise<CreditDebitNote> {
  return request<CreditDebitNote>(ApiPaths.notes, {
    method: "POST", body: JSON.stringify(payload),
  });
}
export function fetchProductLabels(): Promise<ProductLabel[]> {
  return request<ProductLabel[]>(ApiPaths.productLabels);
}
export function fetchDailyClosing(date: string): Promise<DailyClosing> {
  return request<DailyClosing>(
    `${ApiPaths.dailyClosing}?closing_date=${encodeURIComponent(date)}`,
  );
}
