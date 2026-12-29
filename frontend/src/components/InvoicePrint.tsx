/** Print-friendly tax invoice view (browser print / save-as-PDF). */
import { useEffect, useState } from "react";
import { fetchItems, fetchSettings } from "../api/client";
import type { BusinessSettings, Entry, Item } from "../api/types";
import { ActionLabels, FormLabels, ShareLabels } from "../constants";
import { formatInr } from "../utils/format";
import { primaryButtonStyle, secondaryButtonStyle } from "./formStyles";

export function InvoicePrint({
  entry, partyName, onClose,
}: {
  entry: Entry;
  partyName: string;
  onClose: () => void;
}) {
  const [settings, setSettings] = useState<BusinessSettings | null>(null);
  const [items, setItems] = useState<Record<number, Item>>({});
  useEffect(() => {
    fetchSettings().then(setSettings).catch(() => {});
    fetchItems()
      .then((rows) => setItems(Object.fromEntries(rows.map((i) => [i.id, i]))))
      .catch(() => {});
  }, []);

  return (
    <div className="print-overlay" role="dialog" aria-label={ShareLabels.printInvoice}>
      <div className="print-actions">
        <button type="button" style={primaryButtonStyle} onClick={() => window.print()}>
          {ShareLabels.print}
        </button>
        <button type="button" style={secondaryButtonStyle} onClick={onClose}>
          {ShareLabels.close}
        </button>
      </div>
      <article className="print-invoice">
        <header className="print-head">
          <div>
            <div className="print-business">{settings?.business_name ?? ""}</div>
            {settings?.address && <div>{settings.address}</div>}
            {settings?.gstin && <div>GSTIN: {settings.gstin}</div>}
            {settings?.phone && <div>{settings.phone}</div>}
          </div>
          <div className="print-title">{ShareLabels.taxInvoice}</div>
        </header>
        <div className="print-meta">
          <span>{FormLabels.invoiceNumber}: <strong>{entry.invoice_number ?? entry.id}</strong></span>
          <span>{entry.entry_date}</span>
          <span className="badge">{entry.entry_type}</span>
        </div>
        <p>{ShareLabels.billedTo}: <strong>{partyName}</strong></p>
        <table className="print-table">
          <thead>
            <tr>
              <th>{ShareLabels.item}</th><th>HSN</th><th>{ShareLabels.qty}</th>
              <th>{ShareLabels.rate}</th><th>{ShareLabels.gst}</th><th>{ShareLabels.amount}</th>
            </tr>
          </thead>
          <tbody>
            {entry.lines.map((line) => (
              <tr key={line.id}>
                <td>{items[line.item_id]?.name ?? `#${line.item_id}`}</td>
                <td>{items[line.item_id]?.hsn_code ?? ""}</td>
                <td>{line.quantity} {items[line.item_id]?.unit ?? ""}</td>
                <td>{formatInr(line.unit_price)}</td>
                <td>{line.gst_rate}%</td>
                <td>{formatInr(line.line_total)}</td>
              </tr>
            ))}
          </tbody>
        </table>
        <div className="print-totals">
          <span>{ActionLabels.subtotal}: {formatInr(entry.subtotal)}</span>
          {Number(entry.cgst_amount) > 0 && <span>CGST: {formatInr(entry.cgst_amount)}</span>}
          {Number(entry.sgst_amount) > 0 && <span>SGST: {formatInr(entry.sgst_amount)}</span>}
          {Number(entry.igst_amount) > 0 && <span>IGST: {formatInr(entry.igst_amount)}</span>}
          <strong>{ShareLabels.grandTotal}: {formatInr(entry.total_amount)}</strong>
          <span>{ActionLabels.paid}: {formatInr(entry.amount_paid)}</span>
          <strong>{ShareLabels.balanceDue}: {formatInr(entry.balance_due)}</strong>
        </div>
        <p className="print-foot">{ShareLabels.computerGenerated}</p>
      </article>
    </div>
  );
}
