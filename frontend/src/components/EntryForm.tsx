/** New sale / purchase entry form with multiple invoice lines. */
import { useEffect, useMemo, useState } from "react";
import { createEntry, fetchItems, fetchParties } from "../api/client";
import type { Item, Party } from "../api/types";
import { EntryTypes, FormLabels, Labels, LineLabels } from "../constants";
import { formatInr } from "../utils/format";
import {
  errorStyle,
  formGridStyle,
  headingStyle,
  inputStyle,
  labelStyle,
  primaryButtonStyle,
  secondaryButtonStyle,
  sectionStyle,
} from "./formStyles";
import { useToast } from "./Toast";

interface LineDraft {
  key: number;
  itemId: string;
  quantity: string;
  unitPrice: string;
}

const emptyLine = (key: number): LineDraft => ({
  key,
  itemId: "",
  quantity: "",
  unitPrice: "",
});

export function EntryForm({ onSaved }: { onSaved?: () => void }) {
  const toast = useToast();
  const [parties, setParties] = useState<Party[]>([]);
  const [items, setItems] = useState<Item[]>([]);
  const [entryType, setEntryType] = useState<string>(EntryTypes.purchase);
  const [partyId, setPartyId] = useState("");
  const [entryDate, setEntryDate] = useState(() => new Date().toISOString().slice(0, 10));
  const [invoiceNumber, setInvoiceNumber] = useState("");
  const [amountPaid, setAmountPaid] = useState("0");
  const [notes, setNotes] = useState("");
  const [lines, setLines] = useState<LineDraft[]>([emptyLine(1)]);
  const [nextKey, setNextKey] = useState(2);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    fetchParties().then(setParties).catch(() => setParties([]));
    fetchItems().then(setItems).catch(() => setItems([]));
  }, []);

  const subtotal = useMemo(
    () =>
      lines.reduce(
        (sum, line) => sum + (Number(line.quantity) || 0) * (Number(line.unitPrice) || 0),
        0,
      ),
    [lines],
  );

  function updateLine(key: number, patch: Partial<LineDraft>) {
    setLines((current) =>
      current.map((line) => {
        if (line.key !== key) return line;
        const next = { ...line, ...patch };
        if (patch.itemId) {
          const item = items.find((candidate) => candidate.id === Number(patch.itemId));
          if (item && !next.unitPrice) {
            next.unitPrice =
              entryType === EntryTypes.sale ? item.sale_price : item.purchase_price;
          }
        }
        return next;
      }),
    );
  }

  function addLine() {
    setLines((current) => [...current, emptyLine(nextKey)]);
    setNextKey((value) => value + 1);
  }

  function removeLine(key: number) {
    setLines((current) => (current.length > 1 ? current.filter((l) => l.key !== key) : current));
  }

  async function submit(event: React.FormEvent) {
    event.preventDefault();
    setError(null);
    if (!partyId) {
      setError(`${FormLabels.party}: ${Labels.requiredField}`);
      return;
    }
    for (const [index, line] of lines.entries()) {
      if (!line.itemId) {
        setError(`${LineLabels.lines} ${index + 1}: ${FormLabels.selectItem}`);
        return;
      }
      if (!line.quantity || Number(line.quantity) < 1) {
        setError(`${FormLabels.quantity}: ${Labels.invalidAmount}`);
        return;
      }
      if (line.unitPrice === "" || Number(line.unitPrice) < 0) {
        setError(`${FormLabels.unitPrice}: ${Labels.invalidAmount}`);
        return;
      }
    }
    setSaving(true);
    try {
      await createEntry({
        entry_type: entryType,
        party_id: Number(partyId),
        entry_date: entryDate,
        invoice_number: invoiceNumber || null,
        amount_paid: amountPaid || "0",
        notes: notes || null,
        lines: lines.map((line) => ({
          item_id: Number(line.itemId),
          quantity: Number(line.quantity),
          unit_price: line.unitPrice,
        })),
      });
      toast.success(FormLabels.saved);
      setLines([emptyLine(nextKey)]);
      setNextKey((value) => value + 1);
      setInvoiceNumber("");
      setNotes("");
      setAmountPaid("0");
      onSaved?.();
    } catch (err) {
      const message = err instanceof Error ? err.message : Labels.saveFailed;
      setError(message);
      toast.error(message);
    } finally {
      setSaving(false);
    }
  }

  return (
    <section style={sectionStyle} aria-labelledby="new-entry-heading">
      <h2 id="new-entry-heading" style={headingStyle}>
        {FormLabels.newEntry}
      </h2>
      <p className="hint">{FormLabels.newEntryHint}</p>
      <form onSubmit={submit}>
        <div style={formGridStyle}>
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
            {LineLabels.entryDate}
            <input
              style={inputStyle}
              type="date"
              required
              value={entryDate}
              onChange={(e) => setEntryDate(e.target.value)}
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
        </div>

        <fieldset className="line-fieldset">
          <legend>{LineLabels.lines}</legend>
          {lines.map((line, index) => (
            <div key={line.key} className="line-row">
              <label style={labelStyle}>
                {FormLabels.item}
                <select
                  style={inputStyle}
                  required
                  aria-label={`${FormLabels.item} ${index + 1}`}
                  value={line.itemId}
                  onChange={(e) => updateLine(line.key, { itemId: e.target.value })}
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
                  inputMode="numeric"
                  value={line.quantity}
                  onChange={(e) => updateLine(line.key, { quantity: e.target.value })}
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
                  inputMode="decimal"
                  value={line.unitPrice}
                  onChange={(e) => updateLine(line.key, { unitPrice: e.target.value })}
                />
              </label>
              <div className="line-total" aria-label={LineLabels.lineTotal}>
                <span>{LineLabels.lineTotal}</span>
                <strong>
                  {formatInr((Number(line.quantity) || 0) * (Number(line.unitPrice) || 0))}
                </strong>
              </div>
              <button
                type="button"
                style={secondaryButtonStyle}
                disabled={lines.length === 1}
                aria-label={`${LineLabels.removeLine} ${index + 1}`}
                onClick={() => removeLine(line.key)}
              >
                ×
              </button>
            </div>
          ))}
          <button type="button" style={secondaryButtonStyle} onClick={addLine}>
            + {LineLabels.addLine}
          </button>
          <p className="line-subtotal" aria-live="polite">
            {LineLabels.estimatedSubtotal}: <strong>{formatInr(subtotal)}</strong>
          </p>
        </fieldset>

        <div style={formGridStyle}>
          <label style={labelStyle}>
            {FormLabels.amountPaid}
            <input
              style={inputStyle}
              type="number"
              min="0"
              step="0.01"
              inputMode="decimal"
              value={amountPaid}
              onChange={(e) => setAmountPaid(e.target.value)}
            />
          </label>
          <label style={labelStyle}>
            {LineLabels.notes}
            <input
              style={inputStyle}
              value={notes}
              onChange={(e) => setNotes(e.target.value)}
            />
          </label>
          <button type="submit" style={primaryButtonStyle} disabled={saving}>
            {saving ? Labels.loading : FormLabels.save}
          </button>
        </div>
      </form>
      {error && (
        <p style={errorStyle} role="alert">
          {error}
        </p>
      )}
    </section>
  );
}
