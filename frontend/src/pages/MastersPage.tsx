/** Parties and products: search, create, full inline edit forms, delete. */
import { useCallback, useEffect, useState } from "react";
import {
  adjustStock, deleteItem, deleteParty, fetchItems, fetchParties, updateItem, updateParty,
} from "../api/client";
import type { Item, Party } from "../api/types";
import {
  ActionLabels, AdjustmentReasons, FormLabels, Labels, NavLabels, PartyTypes,
  ReportLabels, StockLabels,
} from "../constants";
import { formatCount, formatInr } from "../utils/format";
import {
  dangerButtonStyle, errorStyle, formGridStyle, headingStyle, inputStyle, labelStyle,
  primaryButtonStyle, secondaryButtonStyle, sectionStyle, successStyle,
} from "../components/formStyles";
import { ItemForm, PartyForm } from "../components/MasterForms";
import { PartyStatement } from "../components/PartyStatement";
import { SkeletonList } from "../components/Skeleton";
import { useToast } from "../components/Toast";

function useMessage() {
  const toast = useToast();
  const [message, setMessage] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);
  async function act(action: () => Promise<unknown>, reload: () => void): Promise<boolean> {
    setMessage(null); setError(null);
    try {
      await action();
      setMessage(FormLabels.saved);
      toast.success(FormLabels.saved);
      reload();
      return true;
    } catch (err) {
      const text = err instanceof Error ? err.message : Labels.saveFailed;
      setError(text);
      toast.error(text);
      return false;
    }
  }
  return { message, error, act, setError };
}

const reasonLabel = (r: string) =>
  r === "damage" ? StockLabels.damage
    : r === "opening_stock" ? StockLabels.openingStock
    : r === "sample" ? StockLabels.sample
    : r === "other" ? StockLabels.other : StockLabels.countCorrection;

const partyTypeLabel = (t: Party["party_type"]) =>
  t === "customer" ? FormLabels.customer : t === "supplier" ? FormLabels.supplier : FormLabels.both;

export function PartiesPage() {
  const [rows, setRows] = useState<Party[]>([]);
  const [query, setQuery] = useState("");
  const [editing, setEditing] = useState<Party | null>(null);
  const [statementParty, setStatementParty] = useState<Party | null>(null);
  const { message, error, act, setError } = useMessage();
  const [loading, setLoading] = useState(true);
  const load = useCallback(() => {
    fetchParties().then(setRows).catch(() => setRows([])).finally(() => setLoading(false));
  }, []);
  useEffect(load, [load]);
  const visible = rows.filter((p) =>
    `${p.name} ${p.city ?? ""} ${p.phone ?? ""}`.toLowerCase().includes(query.toLowerCase()));

  async function saveEdit(event: React.FormEvent) {
    event.preventDefault();
    if (!editing) return;
    if (!editing.name.trim()) { setError(`${FormLabels.name}: ${Labels.requiredField}`); return; }
    const ok = await act(() => updateParty(editing.id, {
      name: editing.name.trim(), party_type: editing.party_type,
      gstin: editing.gstin || null, city: editing.city || null,
      state_code: editing.state_code, phone: editing.phone || null,
    }), load);
    if (ok) setEditing(null);
  }

  return (
    <>
      <PartyForm onSaved={load} />
      <section style={sectionStyle}>
        <h2 style={headingStyle}>{NavLabels.parties}</h2>
        {message && <p style={successStyle} role="status">{message}</p>}
        {error && <p style={errorStyle} role="alert">{error}</p>}
        <input style={inputStyle} placeholder={ActionLabels.search} value={query}
          aria-label={ActionLabels.search} onChange={(e) => setQuery(e.target.value)} />
        {loading && <SkeletonList />}
        {!loading && visible.length === 0 && (
          <div className="empty-state" style={{ marginTop: "var(--space-md)" }}>
            <span className="empty-icon">👥</span>{ActionLabels.noResults}
          </div>
        )}
        <div className="card-list" style={{ marginTop: "var(--space-md)" }}>
          {visible.map((party) => (
            <article key={party.id} className="list-card">
              <strong>{party.name}</strong>
              <span>
                <span className="badge">{partyTypeLabel(party.party_type)}</span>
                {party.city ? ` ${party.city}` : ""}{party.phone ? ` · ${party.phone}` : ""}
                {party.gstin ? ` · GSTIN ${party.gstin}` : ""}
              </span>
              {editing?.id === party.id ? (
                <form style={formGridStyle} onSubmit={saveEdit} aria-label={FormLabels.editParty}>
                  <label style={labelStyle}>{FormLabels.name}
                    <input style={inputStyle} required value={editing.name}
                      onChange={(e) => setEditing({ ...editing, name: e.target.value })} /></label>
                  <label style={labelStyle}>{FormLabels.partyType}
                    <select style={inputStyle} value={editing.party_type}
                      onChange={(e) => setEditing({ ...editing, party_type: e.target.value as Party["party_type"] })}>
                      <option value={PartyTypes[0]}>{FormLabels.customer}</option>
                      <option value={PartyTypes[1]}>{FormLabels.supplier}</option>
                      <option value={PartyTypes[2]}>{FormLabels.both}</option>
                    </select></label>
                  <label style={labelStyle}>{FormLabels.gstin}
                    <input style={inputStyle} value={editing.gstin ?? ""}
                      onChange={(e) => setEditing({ ...editing, gstin: e.target.value })} /></label>
                  <label style={labelStyle}>{FormLabels.city}
                    <input style={inputStyle} value={editing.city ?? ""}
                      onChange={(e) => setEditing({ ...editing, city: e.target.value })} /></label>
                  <label style={labelStyle}>{FormLabels.stateCode}
                    <input style={inputStyle} required maxLength={2} value={editing.state_code}
                      onChange={(e) => setEditing({ ...editing, state_code: e.target.value })} /></label>
                  <label style={labelStyle}>{FormLabels.phone}
                    <input style={inputStyle} value={editing.phone ?? ""}
                      onChange={(e) => setEditing({ ...editing, phone: e.target.value })} /></label>
                  <button type="submit" style={primaryButtonStyle}>{ActionLabels.saveChanges}</button>
                  <button type="button" style={secondaryButtonStyle} onClick={() => setEditing(null)}>
                    {ActionLabels.cancel}</button>
                </form>
              ) : (
                <div className="card-actions">
                  <button style={secondaryButtonStyle} onClick={() => setStatementParty(party)}>
                    {ReportLabels.statement}</button>
                  <button style={secondaryButtonStyle} onClick={() => setEditing({ ...party })}>
                    {ActionLabels.edit}</button>
                  <button style={dangerButtonStyle} onClick={() => {
                    if (window.confirm(ActionLabels.confirmDelete)) void act(() => deleteParty(party.id), load);
                  }}>{ActionLabels.delete}</button>
                </div>
              )}
            </article>
          ))}
        </div>
      </section>
      {statementParty && (
        <PartyStatement party={statementParty} onClose={() => setStatementParty(null)} />
      )}
    </>
  );
}

export function ItemsPage() {
  const [rows, setRows] = useState<Item[]>([]);
  const [query, setQuery] = useState("");
  const [editing, setEditing] = useState<Item | null>(null);
  const [adjusting, setAdjusting] = useState<Item | null>(null);
  const [delta, setDelta] = useState("");
  const [reason, setReason] = useState<string>(AdjustmentReasons[1]);
  const [adjustNotes, setAdjustNotes] = useState("");
  const { message, error, act, setError } = useMessage();
  const [loading, setLoading] = useState(true);
  const load = useCallback(() => {
    fetchItems().then(setRows).catch(() => setRows([])).finally(() => setLoading(false));
  }, []);
  useEffect(load, [load]);
  const visible = rows.filter((i) =>
    `${i.name} ${i.sku} ${i.category}`.toLowerCase().includes(query.toLowerCase()));

  async function saveEdit(event: React.FormEvent) {
    event.preventDefault();
    if (!editing) return;
    if (!editing.name.trim() || !editing.sku.trim()) {
      setError(`${FormLabels.name} / ${FormLabels.sku}: ${Labels.requiredField}`); return;
    }
    if (Number(editing.sale_price) < 0 || Number(editing.purchase_price) < 0) {
      setError(Labels.invalidAmount); return;
    }
    const ok = await act(() => updateItem(editing.id, {
      sku: editing.sku.trim(), name: editing.name.trim(), category: editing.category,
      hsn_code: editing.hsn_code, gst_rate: editing.gst_rate, unit: editing.unit,
      purchase_price: editing.purchase_price, sale_price: editing.sale_price,
      reorder_level: editing.reorder_level,
    }), load);
    if (ok) setEditing(null);
  }

  return (
    <>
      <ItemForm onSaved={load} />
      <section style={sectionStyle}>
        <h2 style={headingStyle}>{NavLabels.items}</h2>
        {message && <p style={successStyle} role="status">{message}</p>}
        {error && <p style={errorStyle} role="alert">{error}</p>}
        <input style={inputStyle} placeholder={ActionLabels.search} value={query}
          aria-label={ActionLabels.search} onChange={(e) => setQuery(e.target.value)} />
        {loading && <SkeletonList />}
        {!loading && visible.length === 0 && (
          <div className="empty-state" style={{ marginTop: "var(--space-md)" }}>
            <span className="empty-icon">🧦</span>{ActionLabels.noResults}
          </div>
        )}
        <div className="card-list" style={{ marginTop: "var(--space-md)" }}>
          {visible.map((item) => (
            <article key={item.id} className="list-card">
              <strong>{item.name} <span className="badge">{item.sku}</span></strong>
              <span>{item.category} · {ActionLabels.stock}: {formatCount(item.stock_quantity)} {item.unit}</span>
              <span>{FormLabels.salePrice}: {formatInr(item.sale_price)} · {FormLabels.purchasePrice}: {formatInr(item.purchase_price)} · GST {item.gst_rate}%</span>
              {editing?.id === item.id ? (
                <form style={formGridStyle} onSubmit={saveEdit} aria-label={FormLabels.editItem}>
                  <label style={labelStyle}>{FormLabels.name}
                    <input style={inputStyle} required value={editing.name}
                      onChange={(e) => setEditing({ ...editing, name: e.target.value })} /></label>
                  <label style={labelStyle}>{FormLabels.sku}
                    <input style={inputStyle} required value={editing.sku}
                      onChange={(e) => setEditing({ ...editing, sku: e.target.value })} /></label>
                  <label style={labelStyle}>{FormLabels.category}
                    <input style={inputStyle} required value={editing.category}
                      onChange={(e) => setEditing({ ...editing, category: e.target.value })} /></label>
                  <label style={labelStyle}>{FormLabels.hsn}
                    <input style={inputStyle} required value={editing.hsn_code}
                      onChange={(e) => setEditing({ ...editing, hsn_code: e.target.value })} /></label>
                  <label style={labelStyle}>{FormLabels.gstRate}
                    <input style={inputStyle} type="number" min="0" max="28" step="0.01" value={editing.gst_rate}
                      onChange={(e) => setEditing({ ...editing, gst_rate: e.target.value })} /></label>
                  <label style={labelStyle}>{FormLabels.unit}
                    <input style={inputStyle} value={editing.unit}
                      onChange={(e) => setEditing({ ...editing, unit: e.target.value })} /></label>
                  <label style={labelStyle}>{FormLabels.purchasePrice}
                    <input style={inputStyle} type="number" min="0" step="0.01" value={editing.purchase_price}
                      onChange={(e) => setEditing({ ...editing, purchase_price: e.target.value })} /></label>
                  <label style={labelStyle}>{FormLabels.salePrice}
                    <input style={inputStyle} type="number" min="0" step="0.01" value={editing.sale_price}
                      onChange={(e) => setEditing({ ...editing, sale_price: e.target.value })} /></label>
                  <label style={labelStyle}>{StockLabels.reorderLevel}
                    <input style={inputStyle} type="number" min="0" step="1" value={editing.reorder_level}
                      onChange={(e) => setEditing({ ...editing, reorder_level: Number(e.target.value) })} /></label>
                  <button type="submit" style={primaryButtonStyle}>{ActionLabels.saveChanges}</button>
                  <button type="button" style={secondaryButtonStyle} onClick={() => setEditing(null)}>
                    {ActionLabels.cancel}</button>
                </form>
              ) : (
                <div className="card-actions">
                  <button style={secondaryButtonStyle} onClick={() => setEditing({ ...item })}>
                    {ActionLabels.edit}</button>
                  <button style={secondaryButtonStyle} onClick={() => {
                    setAdjusting(adjusting?.id === item.id ? null : item);
                    setDelta(""); setAdjustNotes("");
                  }}>{StockLabels.adjust}</button>
                  <button style={dangerButtonStyle} onClick={() => {
                    if (window.confirm(ActionLabels.confirmDelete)) void act(() => deleteItem(item.id), load);
                  }}>{ActionLabels.delete}</button>
                </div>
              )}
              {adjusting?.id === item.id && (
                <form style={formGridStyle} aria-label={StockLabels.adjust} onSubmit={async (e) => {
                  e.preventDefault();
                  if (!delta || Number(delta) === 0) { setError(Labels.invalidAmount); return; }
                  const ok = await act(() => adjustStock(item.id, {
                    quantity_delta: Number(delta), reason, notes: adjustNotes || null,
                  }), load);
                  if (ok) setAdjusting(null);
                }}>
                  <label style={labelStyle}>{StockLabels.adjustmentDelta}
                    <input style={inputStyle} type="number" step="1" required value={delta}
                      onChange={(e) => setDelta(e.target.value)} /></label>
                  <label style={labelStyle}>{StockLabels.reason}
                    <select style={inputStyle} value={reason}
                      onChange={(e) => setReason(e.target.value)}>
                      {AdjustmentReasons.map((r) => (
                        <option key={r} value={r}>{reasonLabel(r)}</option>
                      ))}
                    </select></label>
                  <label style={labelStyle}>{ActionLabels.notes}
                    <input style={inputStyle} value={adjustNotes}
                      onChange={(e) => setAdjustNotes(e.target.value)} /></label>
                  <button type="submit" style={primaryButtonStyle}>
                    {StockLabels.applyAdjustment}</button>
                  <button type="button" style={secondaryButtonStyle}
                    onClick={() => setAdjusting(null)}>{ActionLabels.cancel}</button>
                </form>
              )}
            </article>
          ))}
        </div>
      </section>
    </>
  );
}
