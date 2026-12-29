/** Inventory plus: purchase orders, notes, label sheet, daily closing. */
import { useCallback, useEffect, useState } from "react";
import {
  cancelPurchaseOrder, createNote, createPurchaseOrder, fetchDailyClosing,
  fetchEntries, fetchItems, fetchNotes, fetchParties, fetchProductLabels,
  fetchPurchaseOrders, receiveGoods,
} from "../api/client";
import type {
  CreditDebitNote, DailyClosing, Entry, Item, Party, ProductLabel, PurchaseOrder,
} from "../api/types";
import {
  APP_NAME, FormLabels, InventoryLabels, Labels,
} from "../constants";
import {
  errorStyle, formGridStyle, headingStyle, inputStyle, labelStyle,
  primaryButtonStyle, secondaryButtonStyle, sectionStyle, successStyle,
} from "../components/formStyles";
import { SkeletonList } from "../components/Skeleton";
import { useToast } from "../components/Toast";
import { formatInr } from "../utils/format";

const today = () => new Date().toISOString().slice(0, 10);

/** Deterministic barcode bars derived from the SKU (printable, scannable-style). */
function Barcode({ value }: { value: string }) {
  const bars: { x: number; w: number }[] = [];
  let x = 0;
  for (const char of `*${value}*`) {
    const code = char.charCodeAt(0);
    for (let bit = 0; bit < 5; bit += 1) {
      const w = ((code >> bit) & 1) === 1 ? 3 : 1.4;
      if (bit % 2 === 0) bars.push({ x, w });
      x += w + 1.2;
    }
  }
  return (
    <svg width="130" height="38" viewBox={`0 0 ${x} 38`} role="img" aria-label={value}>
      {bars.map((bar, index) => (
        <rect key={index} x={bar.x} y="0" width={bar.w} height="38" fill="#111" />
      ))}
    </svg>
  );
}

export function InventoryPage() {
  const toast = useToast();
  const [parties, setParties] = useState<Party[]>([]);
  const [items, setItems] = useState<Item[]>([]);
  const [entries, setEntries] = useState<Entry[]>([]);
  const [orders, setOrders] = useState<PurchaseOrder[]>([]);
  const [notes, setNotes] = useState<CreditDebitNote[]>([]);
  const [labels, setLabels] = useState<ProductLabel[]>([]);
  const [closing, setClosing] = useState<DailyClosing | null>(null);
  const [loading, setLoading] = useState(true);
  const [message, setMessage] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  const [supplierId, setSupplierId] = useState("");
  const [orderItemId, setOrderItemId] = useState("");
  const [orderQty, setOrderQty] = useState("100");
  const [orderPrice, setOrderPrice] = useState("");
  const [reference, setReference] = useState("");
  const [receiving, setReceiving] = useState<PurchaseOrder | null>(null);
  const [receiptQty, setReceiptQty] = useState<Record<number, string>>({});
  const [receiptInvoice, setReceiptInvoice] = useState("");

  const [noteType, setNoteType] = useState<"credit" | "debit">("credit");
  const [noteEntryId, setNoteEntryId] = useState("");
  const [noteItemId, setNoteItemId] = useState("");
  const [noteQty, setNoteQty] = useState("1");
  const [reason, setReason] = useState("");

  const [copies, setCopies] = useState<Record<number, string>>({});
  const [closingDate, setClosingDate] = useState(today());

  const load = useCallback(() => {
    Promise.all([
      fetchParties(), fetchItems(), fetchEntries(), fetchPurchaseOrders(),
      fetchNotes(), fetchProductLabels(), fetchDailyClosing(closingDate),
    ]).then(([p, i, e, o, n, l, c]) => {
      setParties(p); setItems(i); setEntries(e); setOrders(o);
      setNotes(n); setLabels(l); setClosing(c);
    }).catch(() => setError(Labels.backendOffline))
      .finally(() => setLoading(false));
  }, [closingDate]);
  useEffect(load, [load]);

  async function act(action: () => Promise<unknown>) {
    setMessage(null); setError(null);
    try {
      await action();
      setMessage(FormLabels.saved);
      toast.success(FormLabels.saved);
      load();
      return true;
    } catch (err) {
      const text = err instanceof Error ? err.message : Labels.saveFailed;
      setError(text); toast.error(text);
      return false;
    }
  }

  const suppliers = parties.filter((p) => p.party_type !== "customer");
  const partyName = (id: number) => parties.find((p) => p.id === id)?.name ?? `#${id}`;
  const itemName = (id: number) => items.find((i) => i.id === id)?.name ?? `#${id}`;
  const noteBills = entries.filter(
    (e) => e.entry_type === (noteType === "credit" ? "sale" : "purchase"),
  );
  const selectedBill = entries.find((e) => e.id === Number(noteEntryId));
  const billItems = selectedBill
    ? items.filter((i) => selectedBill.lines.some((l) => l.item_id === i.id))
    : [];

  async function submitOrder(event: React.FormEvent) {
    event.preventDefault();
    await act(() => createPurchaseOrder({
      party_id: Number(supplierId), order_date: today(),
      reference: reference || null,
      lines: [{
        item_id: Number(orderItemId), quantity: Number(orderQty),
        unit_price: orderPrice || "0",
      }],
    }));
  }

  async function submitReceipt(event: React.FormEvent) {
    event.preventDefault();
    if (!receiving) return;
    const lines = receiving.lines
      .map((line) => ({ line_id: line.id, quantity: Number(receiptQty[line.id] ?? 0) }))
      .filter((line) => line.quantity > 0);
    const ok = await act(() => receiveGoods(receiving.id, {
      receipt_date: today(), invoice_number: receiptInvoice || null, lines,
    }));
    if (ok) setReceiving(null);
  }

  async function submitNote(event: React.FormEvent) {
    event.preventDefault();
    await act(() => createNote({
      note_type: noteType, entry_id: Number(noteEntryId), note_date: today(),
      reason: reason || null,
      lines: [{ item_id: Number(noteItemId), quantity: Number(noteQty) }],
    }));
  }

  if (loading) return <SkeletonList />;
  return (
    <>
      <section style={sectionStyle}>
        <h1 style={headingStyle}>{InventoryLabels.title}</h1>
        <p>{InventoryLabels.subtitle}</p>
        {message && <p style={successStyle} role="status">{message}</p>}
        {error && <p style={errorStyle} role="alert">{error}</p>}
      </section>

      <section style={sectionStyle} aria-label={InventoryLabels.dailyClosing}>
        <h2 style={headingStyle}>{InventoryLabels.dailyClosing}</h2>
        <p>{InventoryLabels.dailyClosingHint}</p>
        <label style={labelStyle}>{InventoryLabels.closingDate}
          <input style={inputStyle} type="date" value={closingDate}
            onChange={(e) => setClosingDate(e.target.value)} />
        </label>
        {closing && (
          <>
            <div className="closing-grid">
              {[
                [InventoryLabels.sales, closing.sales_total],
                [InventoryLabels.purchases, closing.purchases_total],
                [InventoryLabels.receipts, closing.receipts_total],
                [InventoryLabels.payments, closing.payments_total],
                [InventoryLabels.expenses, closing.expenses_total],
                [InventoryLabels.cashIn, closing.cash_in],
                [InventoryLabels.cashOut, closing.cash_out],
                [InventoryLabels.netCash, closing.net_cash],
              ].map(([label, value]) => (
                <div className="closing-card" key={label}>
                  <span>{label}</span><strong>{formatInr(value)}</strong>
                </div>
              ))}
            </div>
            {closing.by_mode.length > 0 && (
              <div className="table-scroll">
                <table className="print-table">
                  <thead><tr>
                    <th>{InventoryLabels.mode}</th><th>{InventoryLabels.moneyIn}</th>
                    <th>{InventoryLabels.moneyOut}</th><th>{InventoryLabels.net}</th>
                  </tr></thead>
                  <tbody>
                    {closing.by_mode.map((row) => (
                      <tr key={row.mode}>
                        <td>{row.mode}</td><td>{formatInr(row.money_in)}</td>
                        <td>{formatInr(row.money_out)}</td><td>{formatInr(row.net)}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </>
        )}
      </section>

      <section style={sectionStyle} aria-label={InventoryLabels.purchaseOrders}>
        <h2 style={headingStyle}>{InventoryLabels.purchaseOrders}</h2>
        <p>{InventoryLabels.purchaseOrdersHint}</p>
        <form onSubmit={submitOrder} style={formGridStyle}>
          <label style={labelStyle}>{InventoryLabels.supplier}
            <select style={inputStyle} required value={supplierId}
              onChange={(e) => setSupplierId(e.target.value)}>
              <option value="">{InventoryLabels.selectSupplier}</option>
              {suppliers.map((p) => <option key={p.id} value={p.id}>{p.name}</option>)}
            </select>
          </label>
          <label style={labelStyle}>{FormLabels.item}
            <select style={inputStyle} required value={orderItemId}
              onChange={(e) => {
                setOrderItemId(e.target.value);
                const item = items.find((i) => i.id === Number(e.target.value));
                if (item) setOrderPrice(item.purchase_price);
              }}>
              <option value="">{FormLabels.selectItem}</option>
              {items.map((i) => <option key={i.id} value={i.id}>{i.name} ({i.sku})</option>)}
            </select>
          </label>
          <label style={labelStyle}>{FormLabels.quantity}
            <input style={inputStyle} type="number" min="1" required value={orderQty}
              onChange={(e) => setOrderQty(e.target.value)} />
          </label>
          <label style={labelStyle}>{FormLabels.unitPrice}
            <input style={inputStyle} type="number" min="0" step="0.01" required
              value={orderPrice} onChange={(e) => setOrderPrice(e.target.value)} />
          </label>
          <label style={labelStyle}>{InventoryLabels.reference}
            <input style={inputStyle} value={reference}
              onChange={(e) => setReference(e.target.value)} />
          </label>
          <button style={primaryButtonStyle} type="submit">{InventoryLabels.createOrder}</button>
        </form>

        {orders.length === 0 && <p>{InventoryLabels.noOrders}</p>}
        {orders.map((order) => (
          <article key={order.id} className="closing-card" style={{ marginTop: "var(--space-sm)" }}>
            <strong>#{order.id} · {partyName(order.party_id)}</strong>
            <span>{order.order_date} · {InventoryLabels.statusLabels[order.status] ?? order.status}
              {" · "}{formatInr(order.total_amount)}</span>
            {order.lines.map((line) => (
              <p key={line.id}>{itemName(line.item_id)} — {line.quantity_received}/
                {line.quantity_ordered} {InventoryLabels.received},
                {" "}{line.quantity_pending} {InventoryLabels.pending}</p>
            ))}
            {order.status !== "received" && order.status !== "cancelled" && (
              <div style={{ display: "flex", gap: "var(--space-sm)", flexWrap: "wrap" }}>
                <button style={primaryButtonStyle} type="button"
                  onClick={() => {
                    setReceiving(order);
                    setReceiptQty(Object.fromEntries(
                      order.lines.map((l) => [l.id, String(l.quantity_pending)]),
                    ));
                  }}>{InventoryLabels.receive}</button>
                {order.lines.every((l) => l.quantity_received === 0) && (
                  <button style={secondaryButtonStyle} type="button"
                    onClick={() => act(() => cancelPurchaseOrder(order.id))}>
                    {InventoryLabels.cancelOrder}</button>
                )}
              </div>
            )}
          </article>
        ))}

        {receiving && (
          <form onSubmit={submitReceipt} style={formGridStyle}>
            <h3>{InventoryLabels.receive} — #{receiving.id}</h3>
            <p>{InventoryLabels.receiveHint}</p>
            {receiving.lines.map((line) => (
              <label key={line.id} style={labelStyle}>
                {itemName(line.item_id)} ({line.quantity_pending} {InventoryLabels.pending})
                <input style={inputStyle} type="number" min="0" max={line.quantity_pending}
                  value={receiptQty[line.id] ?? ""}
                  onChange={(e) => setReceiptQty({ ...receiptQty, [line.id]: e.target.value })} />
              </label>
            ))}
            <label style={labelStyle}>{InventoryLabels.receiptInvoice}
              <input style={inputStyle} value={receiptInvoice}
                onChange={(e) => setReceiptInvoice(e.target.value)} />
            </label>
            <button style={primaryButtonStyle} type="submit">
              {InventoryLabels.confirmReceipt}</button>
          </form>
        )}
      </section>

      <section style={sectionStyle} aria-label={InventoryLabels.notes}>
        <h2 style={headingStyle}>{InventoryLabels.notes}</h2>
        <p>{InventoryLabels.notesHint}</p>
        <form onSubmit={submitNote} style={formGridStyle}>
          <label style={labelStyle}>{InventoryLabels.noteType}
            <select style={inputStyle} value={noteType}
              onChange={(e) => { setNoteType(e.target.value as "credit" | "debit"); setNoteEntryId(""); }}>
              <option value="credit">{InventoryLabels.creditNote}</option>
              <option value="debit">{InventoryLabels.debitNote}</option>
            </select>
          </label>
          <label style={labelStyle}>{InventoryLabels.bill}
            <select style={inputStyle} required value={noteEntryId}
              onChange={(e) => setNoteEntryId(e.target.value)}>
              <option value="">{InventoryLabels.selectBill}</option>
              {noteBills.map((e) => (
                <option key={e.id} value={e.id}>
                  {e.invoice_number ?? `#${e.id}`} · {partyName(e.party_id)} · {formatInr(e.total_amount)}
                </option>
              ))}
            </select>
          </label>
          <label style={labelStyle}>{FormLabels.item}
            <select style={inputStyle} required value={noteItemId}
              onChange={(e) => setNoteItemId(e.target.value)}>
              <option value="">{FormLabels.selectItem}</option>
              {billItems.map((i) => <option key={i.id} value={i.id}>{i.name} ({i.sku})</option>)}
            </select>
          </label>
          <label style={labelStyle}>{InventoryLabels.returnQuantity}
            <input style={inputStyle} type="number" min="1" required value={noteQty}
              onChange={(e) => setNoteQty(e.target.value)} />
          </label>
          <label style={labelStyle}>{InventoryLabels.reason}
            <input style={inputStyle} value={reason} onChange={(e) => setReason(e.target.value)} />
          </label>
          <button style={primaryButtonStyle} type="submit">{InventoryLabels.createNote}</button>
        </form>
        {notes.length === 0 && <p>{InventoryLabels.noNotes}</p>}
        {notes.map((note) => (
          <article key={note.id} className="closing-card" style={{ marginTop: "var(--space-sm)" }}>
            <strong>{note.note_type === "credit" ? InventoryLabels.creditNote : InventoryLabels.debitNote}
              {" "}{note.note_number ?? `#${note.id}`}</strong>
            <span>{note.note_date} · {partyName(note.party_id)} · {formatInr(note.total_amount)}</span>
          </article>
        ))}
      </section>

      <section style={sectionStyle} aria-label={InventoryLabels.labels}>
        <h2 style={headingStyle}>{InventoryLabels.labels}</h2>
        <p>{InventoryLabels.labelsHint}</p>
        <div style={formGridStyle}>
          {labels.map((label) => (
            <label key={label.item_id} style={labelStyle}>
              {label.name} ({label.sku}) — {InventoryLabels.copies}
              <input style={inputStyle} type="number" min="0" max="100"
                value={copies[label.item_id] ?? "1"}
                onChange={(e) => setCopies({ ...copies, [label.item_id]: e.target.value })} />
            </label>
          ))}
        </div>
        <button style={primaryButtonStyle} type="button" onClick={() => window.print()}>
          {InventoryLabels.printLabels}</button>
        <div className="label-sheet" style={{ marginTop: "var(--space-md)" }}>
          {labels.flatMap((label) =>
            Array.from({ length: Math.max(0, Number(copies[label.item_id] ?? 1) || 0) },
              (_, index) => (
                <div className="product-label" key={`${label.item_id}-${index}`}>
                  <span className="label-brand">{APP_NAME}</span>
                  <span className="label-name">{label.name}</span>
                  <Barcode value={label.barcode_value} />
                  <span className="label-sku">{label.sku}</span>
                  <span className="label-price">{formatInr(label.sale_price)} / {label.unit}</span>
                </div>
              )),
          )}
        </div>
      </section>
    </>
  );
}
