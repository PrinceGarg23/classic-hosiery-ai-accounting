/** Invoices as mobile cards: detail, payment, inline edit form, delete. */
import { useCallback, useEffect, useState } from "react";
import {
  deleteEntry, downloadInvoice, fetchEntries, fetchInvoiceShare, fetchParties,
  recordPayment, updateEntry,
} from "../api/client";
import type { Entry, Party } from "../api/types";
import {
  AccountLabels, ActionLabels, AuthLabels, FilterLabels, FormLabels, Labels,
  PaymentModes, ShareLabels,
} from "../constants";
import { InvoicePrint } from "./InvoicePrint";
import { SkeletonList } from "./Skeleton";
import { useToast } from "./Toast";
import { formatInr } from "../utils/format";
import {
  dangerButtonStyle, errorStyle, formGridStyle, headingStyle, inputStyle, labelStyle,
  primaryButtonStyle, secondaryButtonStyle, sectionStyle, successStyle,
} from "./formStyles";

export function RecentEntries() {
  const toast = useToast();
  const [entries, setEntries] = useState<Entry[]>([]);
  const [loading, setLoading] = useState(true);
  const [search, setSearch] = useState("");
  const [entryType, setEntryType] = useState("");
  const [status, setStatus] = useState("");
  const [dateFrom, setDateFrom] = useState("");
  const [dateTo, setDateTo] = useState("");
  const [parties, setParties] = useState<Record<number, string>>({});
  const [openId, setOpenId] = useState<number | null>(null);
  const [printEntry, setPrintEntry] = useState<Entry | null>(null);
  const [editingId, setEditingId] = useState<number | null>(null);
  const [editInvoice, setEditInvoice] = useState("");
  const [editNotes, setEditNotes] = useState("");
  const [payAmount, setPayAmount] = useState("");
  const [payMode, setPayMode] = useState<string>(PaymentModes[0]);
  const [message, setMessage] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  const load = useCallback(() => {
    setLoading(true);
    fetchEntries({
      search: search || undefined,
      entryType: entryType || undefined,
      status: status || undefined,
      dateFrom: dateFrom || undefined,
      dateTo: dateTo || undefined,
    })
      .then(setEntries)
      .catch(() => setEntries([]))
      .finally(() => setLoading(false));
    fetchParties().then((ps: Party[]) =>
      setParties(Object.fromEntries(ps.map((p) => [p.id, p.name])))).catch(() => {});
  }, [search, entryType, status, dateFrom, dateTo]);
  useEffect(() => {
    const timer = window.setTimeout(load, search ? 300 : 0);
    return () => window.clearTimeout(timer);
  }, [load, search]);

  async function act(action: () => Promise<unknown>): Promise<boolean> {
    setMessage(null); setError(null);
    try {
      await action();
      setMessage(FormLabels.saved);
      toast.success(FormLabels.saved);
      load();
      return true;
    } catch (err) {
      const message = err instanceof Error ? err.message : Labels.saveFailed;
      setError(message);
      toast.error(message);
      return false;
    }
  }

  return (
    <section style={sectionStyle}>
      <h2 style={headingStyle}>{AuthLabels.recentEntries}</h2>
      {message && <p style={successStyle} role="status">{message}</p>}
      {error && <p style={errorStyle} role="alert">{error}</p>}
      <div className="filter-bar" role="search" aria-label={FilterLabels.searchInvoices}>
        <input style={inputStyle} type="search" placeholder={FilterLabels.searchInvoices}
          aria-label={FilterLabels.searchInvoices} value={search}
          onChange={(e) => setSearch(e.target.value)} />
        <div className="filter-row">
          <select style={inputStyle} aria-label={FormLabels.entryType} value={entryType}
            onChange={(e) => setEntryType(e.target.value)}>
            <option value="">{FilterLabels.allTypes}</option>
            <option value="sale">{FilterLabels.sale}</option>
            <option value="purchase">{FilterLabels.purchase}</option>
          </select>
          <select style={inputStyle} aria-label={FilterLabels.allStatuses} value={status}
            onChange={(e) => setStatus(e.target.value)}>
            <option value="">{FilterLabels.allStatuses}</option>
            <option value="paid">{FilterLabels.paid}</option>
            <option value="partial">{FilterLabels.partial}</option>
            <option value="unpaid">{FilterLabels.unpaid}</option>
          </select>
          <input style={inputStyle} type="date" aria-label={FilterLabels.from} value={dateFrom}
            onChange={(e) => setDateFrom(e.target.value)} />
          <input style={inputStyle} type="date" aria-label={FilterLabels.to} value={dateTo}
            onChange={(e) => setDateTo(e.target.value)} />
          {(search || entryType || status || dateFrom || dateTo) && (
            <button type="button" style={secondaryButtonStyle} onClick={() => {
              setSearch(""); setEntryType(""); setStatus(""); setDateFrom(""); setDateTo("");
            }}>{FilterLabels.clear}</button>
          )}
        </div>
      </div>
      {loading && <SkeletonList />}
      {!loading && entries.length === 0 && (
        <div className="empty-state"><span className="empty-icon">🧾</span>{AuthLabels.noEntries}</div>
      )}
      <div className="card-list">
        {entries.map((entry) => (
          <article key={entry.id} className="list-card">
            <strong>
              {entry.invoice_number ?? `#${entry.id}`}
              {parties[entry.party_id] ? ` · ${parties[entry.party_id]}` : ""}{" "}
              <span className={`badge ${entry.status}`}>{entry.status}</span>{" "}
              <span className="badge">{entry.entry_type}</span>
            </strong>
            <span>{entry.entry_date}</span>
            <span>
              {ActionLabels.total}: {formatInr(entry.total_amount)} · {ActionLabels.paid}:{" "}
              {formatInr(entry.amount_paid)} ·{" "}
              <strong>{ActionLabels.balanceDue}: {formatInr(entry.balance_due)}</strong>
            </span>
            <div className="card-actions">
              <button style={secondaryButtonStyle}
                onClick={() => setOpenId(openId === entry.id ? null : entry.id)}>
                {openId === entry.id ? ActionLabels.hideDetails : ActionLabels.details}
              </button>
              <button style={primaryButtonStyle} onClick={() => void downloadInvoice(entry)}>
                {AuthLabels.downloadInvoice}
              </button>
              <button style={secondaryButtonStyle} onClick={() => setPrintEntry(entry)}>
                {ShareLabels.printInvoice}
              </button>
              <button style={secondaryButtonStyle} onClick={() => void act(async () => {
                const share = await fetchInvoiceShare(entry.id);
                await downloadInvoice(entry);
                window.open(share.whatsapp_url, "_blank", "noopener");
                toast.success(share.note);
              })}>
                {ShareLabels.shareWhatsApp}
              </button>
            </div>
            {openId === entry.id && (
              <div style={{ display: "grid", gap: "var(--space-sm)" }}>
                <span>
                  {ActionLabels.subtotal} {formatInr(entry.subtotal)} · CGST {formatInr(entry.cgst_amount)}
                  {" "}· SGST {formatInr(entry.sgst_amount)} · IGST {formatInr(entry.igst_amount)}
                </span>
                {entry.lines.map((line) => (
                  <span key={line.id}>
                    Item #{line.item_id} × {line.quantity} @ {formatInr(line.unit_price)}
                    {" "}(GST {line.gst_rate}%) = {formatInr(line.line_total)}
                  </span>
                ))}
                {entry.notes && <span>{ActionLabels.notes}: {entry.notes}</span>}
                {Number(entry.balance_due) > 0 && (
                  <form className="assistant-row" onSubmit={(e) => {
                    e.preventDefault();
                    if (!payAmount || Number(payAmount) <= 0) { setError(Labels.invalidAmount); return; }
                    void act(() => recordPayment(entry.id, payAmount, payMode));
                  }}>
                    <input style={inputStyle} type="number" min="0.01" step="0.01" required
                      aria-label={ActionLabels.paymentAmount}
                      placeholder={ActionLabels.paymentAmount} value={payAmount}
                      onChange={(e) => setPayAmount(e.target.value)} />
                    <select style={inputStyle} aria-label={AccountLabels.paymentMode}
                      value={payMode} onChange={(e) => setPayMode(e.target.value)}>
                      {PaymentModes.map((value) => (
                        <option key={value} value={value}>{AccountLabels.modeLabels[value]}</option>
                      ))}
                    </select>
                    <button type="submit" style={primaryButtonStyle}>{ActionLabels.recordPayment}</button>
                  </form>
                )}
                {editingId === entry.id ? (
                  <form style={formGridStyle} aria-label={FormLabels.editEntry} onSubmit={async (e) => {
                    e.preventDefault();
                    const ok = await act(() => updateEntry(entry.id, {
                      invoice_number: editInvoice || null, notes: editNotes || null,
                    }));
                    if (ok) setEditingId(null);
                  }}>
                    <label style={labelStyle}>{FormLabels.invoiceNumber}
                      <input style={inputStyle} value={editInvoice}
                        onChange={(e) => setEditInvoice(e.target.value)} /></label>
                    <label style={labelStyle}>{ActionLabels.notes}
                      <input style={inputStyle} value={editNotes}
                        onChange={(e) => setEditNotes(e.target.value)} /></label>
                    <button type="submit" style={primaryButtonStyle}>{ActionLabels.saveChanges}</button>
                    <button type="button" style={secondaryButtonStyle}
                      onClick={() => setEditingId(null)}>{ActionLabels.cancel}</button>
                  </form>
                ) : (
                  <div className="card-actions">
                    <button style={secondaryButtonStyle} onClick={() => {
                      setEditingId(entry.id);
                      setEditInvoice(entry.invoice_number ?? "");
                      setEditNotes(entry.notes ?? "");
                    }}>{ActionLabels.edit}</button>
                    <button style={dangerButtonStyle} onClick={() => {
                      if (window.confirm(ActionLabels.confirmDelete)) void act(() => deleteEntry(entry.id));
                    }}>{ActionLabels.delete}</button>
                  </div>
                )}
              </div>
            )}
          </article>
        ))}
      </div>
      {printEntry && (
        <InvoicePrint
          entry={printEntry}
          partyName={parties[printEntry.party_id] ?? ""}
          onClose={() => setPrintEntry(null)}
        />
      )}
    </section>
  );
}
