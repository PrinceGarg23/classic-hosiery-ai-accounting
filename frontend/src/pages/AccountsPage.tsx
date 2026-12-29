/** Accounts: expenses module + payments ledger (receipts/payments). */
import { useCallback, useEffect, useState } from "react";
import {
  createExpense,
  deleteExpense,
  fetchExpenseSummary,
  fetchExpenses,
  fetchParties,
  fetchPayments,
} from "../api/client";
import type { Expense, ExpenseSummary, Party, PaymentLedger } from "../api/types";
import {
  dangerButtonStyle,
  errorStyle,
  formGridStyle,
  inputStyle,
  labelStyle,
  primaryButtonStyle,
  secondaryButtonStyle,
} from "../components/formStyles";
import { SkeletonList } from "../components/Skeleton";
import { useToast } from "../components/Toast";
import {
  AccountLabels,
  ActionLabels,
  ExpenseCategories,
  FilterLabels,
  FormLabels,
  Labels,
  PaymentModes,
} from "../constants";
import { formatInr } from "../utils/format";

const todayIso = () => new Date().toISOString().slice(0, 10);

export function AccountsPage() {
  const toast = useToast();
  const [expenses, setExpenses] = useState<Expense[]>([]);
  const [summary, setSummary] = useState<ExpenseSummary | null>(null);
  const [ledger, setLedger] = useState<PaymentLedger | null>(null);
  const [parties, setParties] = useState<Party[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const [category, setCategory] = useState<string>(ExpenseCategories[0]);
  const [expenseDate, setExpenseDate] = useState(todayIso());
  const [amount, setAmount] = useState("");
  const [mode, setMode] = useState<string>(PaymentModes[0]);
  const [vendor, setVendor] = useState("");
  const [notes, setNotes] = useState("");

  const [partyFilter, setPartyFilter] = useState("");
  const [directionFilter, setDirectionFilter] = useState("");
  const [modeFilter, setModeFilter] = useState("");
  const [dateFrom, setDateFrom] = useState("");
  const [dateTo, setDateTo] = useState("");

  const loadExpenses = useCallback(() => {
    fetchExpenses().then(setExpenses).catch(() => setExpenses([]));
    fetchExpenseSummary().then(setSummary).catch(() => setSummary(null));
  }, []);

  const loadPayments = useCallback(() => {
    fetchPayments({
      partyId: partyFilter ? Number(partyFilter) : undefined,
      direction: directionFilter || undefined,
      mode: modeFilter || undefined,
      dateFrom: dateFrom || undefined,
      dateTo: dateTo || undefined,
    })
      .then(setLedger)
      .catch(() => setLedger(null));
  }, [partyFilter, directionFilter, modeFilter, dateFrom, dateTo]);

  useEffect(() => {
    loadExpenses();
    loadPayments();
    fetchParties().then(setParties).catch(() => setParties([]))
      .finally(() => setLoading(false));
    // Initial load; filter changes reload payments via effect below.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  useEffect(() => {
    loadPayments();
  }, [loadPayments]);

  async function submitExpense(event: React.FormEvent) {
    event.preventDefault();
    setError(null);
    if (!amount || Number(amount) <= 0) {
      setError(Labels.invalidAmount);
      return;
    }
    try {
      await createExpense({
        category,
        expense_date: expenseDate,
        amount,
        payment_mode: mode,
        vendor_name: vendor.trim() || null,
        notes: notes.trim() || null,
      });
      setAmount("");
      setVendor("");
      setNotes("");
      toast.success(FormLabels.saved);
      loadExpenses();
    } catch (err) {
      const text = err instanceof Error ? err.message : Labels.saveFailed;
      setError(text);
      toast.error(text);
    }
  }

  return (
    <>
      <div className="page-head">
        <div>
          <div className="eyebrow">{AccountLabels.title}</div>
          <h1 className="page-title">{AccountLabels.subtitle}</h1>
        </div>
      </div>

      <section className="panel" aria-label={AccountLabels.expenses}>
        <h2>{AccountLabels.expenses}</h2>
        <p className="hint">{AccountLabels.expensesHint}</p>
        {summary && (
          <p>
            <strong>
              {AccountLabels.monthlyTotal}: {formatInr(summary.total_amount)}
            </strong>
            {summary.by_category.length > 0 && (
              <>
                {" · "}
                {summary.by_category
                  .map(
                    (row) =>
                      `${AccountLabels.categoryLabels[row.category] ?? row.category}: ${formatInr(row.amount)}`,
                  )
                  .join(" · ")}
              </>
            )}
          </p>
        )}
        {error && (
          <p style={errorStyle} role="alert">
            {error}
          </p>
        )}
        <form style={formGridStyle} onSubmit={submitExpense} aria-label={AccountLabels.addExpense}>
          <label style={labelStyle}>
            {AccountLabels.category}
            <select style={inputStyle} value={category} onChange={(e) => setCategory(e.target.value)}>
              {ExpenseCategories.map((value) => (
                <option key={value} value={value}>
                  {AccountLabels.categoryLabels[value]}
                </option>
              ))}
            </select>
          </label>
          <label style={labelStyle}>
            {AccountLabels.expenseDate}
            <input
              style={inputStyle}
              type="date"
              required
              value={expenseDate}
              onChange={(e) => setExpenseDate(e.target.value)}
            />
          </label>
          <label style={labelStyle}>
            {AccountLabels.amount}
            <input
              style={inputStyle}
              type="number"
              min="0.01"
              step="0.01"
              required
              value={amount}
              onChange={(e) => setAmount(e.target.value)}
            />
          </label>
          <label style={labelStyle}>
            {AccountLabels.paymentMode}
            <select style={inputStyle} value={mode} onChange={(e) => setMode(e.target.value)}>
              {PaymentModes.map((value) => (
                <option key={value} value={value}>
                  {AccountLabels.modeLabels[value]}
                </option>
              ))}
            </select>
          </label>
          <label style={labelStyle}>
            {AccountLabels.vendor}
            <input style={inputStyle} value={vendor} onChange={(e) => setVendor(e.target.value)} />
          </label>
          <label style={labelStyle}>
            {ActionLabels.notes}
            <input style={inputStyle} value={notes} onChange={(e) => setNotes(e.target.value)} />
          </label>
          <button type="submit" style={primaryButtonStyle}>
            {AccountLabels.addExpense}
          </button>
        </form>

        {loading && <SkeletonList />}
        {!loading && expenses.length === 0 && (
          <div className="empty-state" style={{ marginTop: "var(--space-md)" }}>
            {AccountLabels.noExpenses}
          </div>
        )}
        <div className="card-list" style={{ marginTop: "var(--space-md)" }}>
          {expenses.map((expense) => (
            <article key={expense.id} className="list-card">
              <strong>
                {AccountLabels.categoryLabels[expense.category] ?? expense.category}{" "}
                <span className="badge">{AccountLabels.modeLabels[expense.payment_mode] ?? expense.payment_mode}</span>
              </strong>
              <span>
                {expense.expense_date} · {formatInr(expense.amount)}
                {expense.vendor_name ? ` · ${expense.vendor_name}` : ""}
                {expense.notes ? ` · ${expense.notes}` : ""}
              </span>
              <div className="card-actions">
                <button
                  style={dangerButtonStyle}
                  onClick={() => {
                    if (window.confirm(ActionLabels.confirmDelete)) {
                      void deleteExpense(expense.id)
                        .then(() => {
                          toast.success(FormLabels.saved);
                          loadExpenses();
                        })
                        .catch(() => toast.error(Labels.saveFailed));
                    }
                  }}
                >
                  {ActionLabels.delete}
                </button>
              </div>
            </article>
          ))}
        </div>
      </section>

      <section className="panel" aria-label={AccountLabels.paymentsLedger}>
        <h2>{AccountLabels.paymentsLedger}</h2>
        <p className="hint">{AccountLabels.paymentsHint}</p>
        {ledger && (
          <p>
            <strong>
              {AccountLabels.totalReceipts}: {formatInr(ledger.total_receipts)}
            </strong>{" "}
            · {AccountLabels.totalPayments}: {formatInr(ledger.total_payments)} ·{" "}
            {AccountLabels.netMovement}: {formatInr(ledger.net_movement)}
          </p>
        )}
        <div className="filter-row">
          <label style={labelStyle}>
            {FormLabels.party}
            <select style={inputStyle} value={partyFilter} onChange={(e) => setPartyFilter(e.target.value)}>
              <option value="">{AccountLabels.allParties}</option>
              {parties.map((party) => (
                <option key={party.id} value={party.id}>
                  {party.name}
                </option>
              ))}
            </select>
          </label>
          <label style={labelStyle}>
            {AccountLabels.paymentsLedger}
            <select
              style={inputStyle}
              value={directionFilter}
              onChange={(e) => setDirectionFilter(e.target.value)}
            >
              <option value="">{AccountLabels.allDirections}</option>
              <option value="receipt">{AccountLabels.receipt}</option>
              <option value="payment">{AccountLabels.payment}</option>
            </select>
          </label>
          <label style={labelStyle}>
            {AccountLabels.paymentMode}
            <select style={inputStyle} value={modeFilter} onChange={(e) => setModeFilter(e.target.value)}>
              <option value="">{AccountLabels.allModes}</option>
              {PaymentModes.map((value) => (
                <option key={value} value={value}>
                  {AccountLabels.modeLabels[value]}
                </option>
              ))}
            </select>
          </label>
          <label style={labelStyle}>
            {FilterLabels.from}
            <input style={inputStyle} type="date" value={dateFrom} onChange={(e) => setDateFrom(e.target.value)} />
          </label>
          <label style={labelStyle}>
            {FilterLabels.to}
            <input style={inputStyle} type="date" value={dateTo} onChange={(e) => setDateTo(e.target.value)} />
          </label>
          <button
            type="button"
            style={secondaryButtonStyle}
            onClick={() => {
              setPartyFilter("");
              setDirectionFilter("");
              setModeFilter("");
              setDateFrom("");
              setDateTo("");
            }}
          >
            {FilterLabels.clear}
          </button>
        </div>

        {ledger && ledger.rows.length === 0 && (
          <div className="empty-state" style={{ marginTop: "var(--space-md)" }}>
            {AccountLabels.noPayments}
          </div>
        )}
        <div className="card-list" style={{ marginTop: "var(--space-md)" }}>
          {ledger?.rows.map((row) => (
            <article key={row.id} className="list-card">
              <strong>
                {row.direction === "receipt" ? AccountLabels.receipt : AccountLabels.payment}{" "}
                <span className={`badge ${row.direction === "receipt" ? "paid" : "unpaid"}`}>
                  {AccountLabels.modeLabels[row.mode] ?? row.mode}
                </span>
              </strong>
              <span>
                {row.payment_date} · {row.party_name} · {formatInr(row.amount)}
                {row.invoice_number ? ` · ${row.invoice_number}` : ""}
                {row.reference ? ` · ${row.reference}` : ""}
              </span>
            </article>
          ))}
        </div>
      </section>
    </>
  );
}
