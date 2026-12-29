/** New sale / purchase-import entry form (single line; multi-line via API). */
import { useEffect, useState } from "react";
import { createEntry, fetchItems, fetchParties } from "../api/client";
import type { Item, Party } from "../api/types";
import { EntryTypes, FormLabels, Labels } from "../constants";
import {
  errorStyle,
  formGridStyle,
  headingStyle,
  inputStyle,
  labelStyle,
  primaryButtonStyle,
  sectionStyle,
  successStyle,
} from "./formStyles";

export function EntryForm({ onSaved }: { onSaved?: () => void }) {
  const [parties, setParties] = useState<Party[]>([]);
  const [items, setItems] = useState<Item[]>([]);
  const [entryType, setEntryType] = useState<string>(EntryTypes.purchase);
  const [partyId, setPartyId] = useState("");
  const [itemId, setItemId] = useState("");
  const [quantity, setQuantity] = useState("");
  const [unitPrice, setUnitPrice] = useState("");
  const [invoiceNumber, setInvoiceNumber] = useState("");
  const [amountPaid, setAmountPaid] = useState("0");
  const [message, setMessage] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    fetchParties().then(setParties).catch(() => setParties([]));
    fetchItems().then(setItems).catch(() => setItems([]));
  }, []);

  async function submit(event: React.FormEvent) {
    event.preventDefault();
    setMessage(null);
    setError(null);
    if (!partyId || !itemId) { setError(Labels.requiredField); return; }
    if (!quantity || Number(quantity) < 1) { setError(`${FormLabels.quantity}: ${Labels.invalidAmount}`); return; }
    if (unitPrice === "" || Number(unitPrice) < 0) { setError(`${FormLabels.unitPrice}: ${Labels.invalidAmount}`); return; }
    try {
      await createEntry({
        entry_type: entryType,
        party_id: Number(partyId),
        entry_date: new Date().toISOString().slice(0, 10),
        invoice_number: invoiceNumber || null,
        amount_paid: amountPaid || "0",
        lines: [
          {
            item_id: Number(itemId),
            quantity: Number(quantity),
            unit_price: unitPrice,
          },
        ],
      });
      setMessage(FormLabels.saved);
      onSaved?.();
    } catch (err) {
      setError(err instanceof Error ? err.message : Labels.saveFailed);
    }
  }

  return (
    <section style={sectionStyle}>
      <h2 style={headingStyle}>{FormLabels.newEntry}</h2>
      <p className="hint">{FormLabels.newEntryHint}</p>
      <form onSubmit={submit} style={formGridStyle}>
        <label style={labelStyle}>
          {FormLabels.entryType}
          <select
            style={inputStyle}
            value={entryType}
            onChange={(e) => setEntryType(e.target.value)}
          >
            <option value={EntryTypes.purchase}>{FormLabels.purchase}</option>
            <option value={EntryTypes.sale}>{FormLabels.sale}</option>
          </select>
        </label>
        <label style={labelStyle}>
          {FormLabels.party}
          <select
            style={inputStyle}
            required
            value={partyId}
            onChange={(e) => setPartyId(e.target.value)}
          >
            <option value="">{FormLabels.selectParty}</option>
            {parties.map((party) => (
              <option key={party.id} value={party.id}>
                {party.name}
              </option>
            ))}
          </select>
        </label>
        <label style={labelStyle}>
          {FormLabels.item}
          <select
            style={inputStyle}
            required
            value={itemId}
            onChange={(e) => setItemId(e.target.value)}
          >
            <option value="">{FormLabels.selectItem}</option>
            {items.map((item) => (
              <option key={item.id} value={item.id}>
                {item.name} ({item.sku})
              </option>
            ))}
          </select>
        </label>
        <label style={labelStyle}>
          {FormLabels.quantity}
          <input
            style={inputStyle}
            required
            type="number"
            min="1"
            value={quantity}
            onChange={(e) => setQuantity(e.target.value)}
          />
        </label>
        <label style={labelStyle}>
          {FormLabels.unitPrice}
          <input
            style={inputStyle}
            required
            type="number"
            min="0"
            step="0.01"
            value={unitPrice}
            onChange={(e) => setUnitPrice(e.target.value)}
          />
        </label>
        <label style={labelStyle}>
          {FormLabels.invoiceNumber}
          <input
            style={inputStyle}
            value={invoiceNumber}
            onChange={(e) => setInvoiceNumber(e.target.value)}
          />
        </label>
        <label style={labelStyle}>
          {FormLabels.amountPaid}
          <input
            style={inputStyle}
            type="number"
            min="0"
            step="0.01"
            value={amountPaid}
            onChange={(e) => setAmountPaid(e.target.value)}
          />
        </label>
        <button type="submit" style={primaryButtonStyle}>
          {FormLabels.save}
        </button>
      </form>
      {message && <p style={successStyle} role="status">{message}</p>}
      {error && <p style={errorStyle} role="alert">{error}</p>}
    </section>
  );
}
