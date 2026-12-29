/** Bills as mobile cards: detail, payment recording, edit, delete, invoice. */
import { useCallback, useEffect, useState } from "react";
import {
  deleteEntry, downloadInvoice, fetchEntries, fetchParties,
  recordPayment, updateEntry,
} from "../api/client";
import type { Entry, Party } from "../api/types";
import { ActionLabels, AuthLabels, FormLabels } from "../constants";
import { formatInr } from "../utils/format";
import {
  dangerButtonStyle, errorStyle, headingStyle, inputStyle,
  primaryButtonStyle, secondaryButtonStyle, sectionStyle, successStyle,
} from "./formStyles";

export function RecentEntries() {
  const [entries, setEntries] = useState<Entry[]>([]);
  const [parties, setParties] = useState<Record<number, string>>({});
  const [openId, setOpenId] = useState<number | null>(null);
  const [payAmount, setPayAmount] = useState("");
  const [message, setMessage] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  const load = useCallback(() => {
    fetchEntries().then(setEntries).catch(() => setEntries([]));
    fetchParties().then((ps: Party[]) =>
      setParties(Object.fromEntries(ps.map((p) => [p.id, p.name])))).catch(() => {});
  }, []);
  useEffect(load, [load]);

  async function act(action: () => Promise<unknown>) {
    setMessage(null); setError(null);
    try { await action(); setMessage(FormLabels.saved); load(); }
    catch (err) { setError(err instanceof Error ? err.message : "Failed"); }
  }

  return (
    <section style={sectionStyle}>
      <h2 style={headingStyle}>{AuthLabels.recentEntries}</h2>
      {message && <p style={successStyle}>{message}</p>}
      {error && <p style={errorStyle}>{error}</p>}
      {entries.length === 0 && <p>{AuthLabels.noEntries}</p>}
      <div className="card-list">
        {entries.map((entry) => (
          <article key={entry.id} className="list-card">
            <strong>{entry.invoice_number ?? `#${entry.id}`} · {parties[entry.party_id] ?? ""}</strong>
            <span>{entry.entry_date} · {entry.entry_type} · {entry.status}</span>
            <span>{ActionLabels.total}: {formatInr(entry.total_amount)} · {ActionLabels.paid}: {formatInr(entry.amount_paid)} · <strong>{ActionLabels.balanceDue}: {formatInr(entry.balance_due)}</strong></span>
            <div className="card-actions">
              <button style={secondaryButtonStyle} onClick={() => setOpenId(openId === entry.id ? null : entry.id)}>{ActionLabels.details}</button>
              <button style={primaryButtonStyle} onClick={() => void downloadInvoice(entry)}>{AuthLabels.downloadInvoice}</button>
            </div>
            {openId === entry.id && (
              <div style={{ display: "grid", gap: "var(--space-sm)" }}>
                <span>Subtotal {formatInr(entry.subtotal)} · CGST {formatInr(entry.cgst_amount)} · SGST {formatInr(entry.sgst_amount)} · IGST {formatInr(entry.igst_amount)}</span>
                {entry.lines.map((line) => (
                  <span key={line.id}>Item #{line.item_id} × {line.quantity} @ {formatInr(line.unit_price)} (GST {line.gst_rate}%) = {formatInr(line.line_total)}</span>
                ))}
                {Number(entry.balance_due) > 0 && (
                  <form className="assistant-row" onSubmit={(e) => { e.preventDefault(); void act(() => recordPayment(entry.id, payAmount)); }}>
                    <input style={inputStyle} type="number" min="0.01" step="0.01" required
                      placeholder={ActionLabels.paymentAmount} value={payAmount}
                      onChange={(e) => setPayAmount(e.target.value)} />
                    <button type="submit" style={primaryButtonStyle}>{ActionLabels.recordPayment}</button>
                  </form>
                )}
                <div className="card-actions">
                  <button style={secondaryButtonStyle} onClick={() => {
                    const notes = window.prompt(ActionLabels.notes, entry.notes ?? "");
                    if (notes !== null) void act(() => updateEntry(entry.id, { notes }));
                  }}>{ActionLabels.edit}</button>
                  <button style={dangerButtonStyle} onClick={() => {
                    if (window.confirm(ActionLabels.confirmDelete)) void act(() => deleteEntry(entry.id));
                  }}>{ActionLabels.delete}</button>
                </div>
              </div>
            )}
          </article>
        ))}
      </div>
    </section>
  );
}
