/** Party / item lists with search, edit and delete (mobile cards). */
import { useCallback, useEffect, useState } from "react";
import {
  deleteItem, deleteParty, fetchItems, fetchParties, updateItem, updateParty,
} from "../api/client";
import type { Item, Party } from "../api/types";
import { ActionLabels, FormLabels, NavLabels } from "../constants";
import { formatCount, formatInr } from "../utils/format";
import {
  dangerButtonStyle, errorStyle, headingStyle, inputStyle,
  secondaryButtonStyle, sectionStyle, successStyle,
} from "../components/formStyles";
import { ItemForm, PartyForm } from "../components/MasterForms";

function useMessage() {
  const [message, setMessage] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);
  async function act(action: () => Promise<unknown>, reload: () => void) {
    setMessage(null); setError(null);
    try { await action(); setMessage(FormLabels.saved); reload(); }
    catch (err) { setError(err instanceof Error ? err.message : "Failed"); }
  }
  return { message, error, act };
}

export function PartiesPage() {
  const [rows, setRows] = useState<Party[]>([]);
  const [query, setQuery] = useState("");
  const { message, error, act } = useMessage();
  const load = useCallback(() => { fetchParties().then(setRows).catch(() => setRows([])); }, []);
  useEffect(load, [load]);
  const visible = rows.filter((p) =>
    `${p.name} ${p.city ?? ""} ${p.phone ?? ""}`.toLowerCase().includes(query.toLowerCase()));
  return (
    <>
      <PartyForm />
      <section style={sectionStyle}>
        <h2 style={headingStyle}>{NavLabels.parties}</h2>
        {message && <p style={successStyle}>{message}</p>}
        {error && <p style={errorStyle}>{error}</p>}
        <input style={inputStyle} placeholder={ActionLabels.search} value={query}
          onChange={(e) => setQuery(e.target.value)} />
        {visible.length === 0 && <p>{ActionLabels.noResults}</p>}
        <div className="card-list" style={{ marginTop: "var(--space-md)" }}>
          {visible.map((party) => (
            <article key={party.id} className="list-card">
              <strong>{party.name}</strong>
              <span>{party.party_type}{party.city ? ` · ${party.city}` : ""}{party.phone ? ` · ${party.phone}` : ""}</span>
              <div className="card-actions">
                <button style={secondaryButtonStyle} onClick={() => {
                  const name = window.prompt(FormLabels.name, party.name);
                  if (name) void act(() => updateParty(party.id, { name }), load);
                }}>{ActionLabels.edit}</button>
                <button style={dangerButtonStyle} onClick={() => {
                  if (window.confirm(ActionLabels.confirmDelete)) void act(() => deleteParty(party.id), load);
                }}>{ActionLabels.delete}</button>
              </div>
            </article>
          ))}
        </div>
      </section>
    </>
  );
}

export function ItemsPage() {
  const [rows, setRows] = useState<Item[]>([]);
  const [query, setQuery] = useState("");
  const { message, error, act } = useMessage();
  const load = useCallback(() => { fetchItems().then(setRows).catch(() => setRows([])); }, []);
  useEffect(load, [load]);
  const visible = rows.filter((i) =>
    `${i.name} ${i.sku} ${i.category}`.toLowerCase().includes(query.toLowerCase()));
  return (
    <>
      <ItemForm />
      <section style={sectionStyle}>
        <h2 style={headingStyle}>{NavLabels.items}</h2>
        {message && <p style={successStyle}>{message}</p>}
        {error && <p style={errorStyle}>{error}</p>}
        <input style={inputStyle} placeholder={ActionLabels.search} value={query}
          onChange={(e) => setQuery(e.target.value)} />
        {visible.length === 0 && <p>{ActionLabels.noResults}</p>}
        <div className="card-list" style={{ marginTop: "var(--space-md)" }}>
          {visible.map((item) => (
            <article key={item.id} className="list-card">
              <strong>{item.name} ({item.sku})</strong>
              <span>{item.category} · {ActionLabels.stock}: {formatCount(item.stock_quantity)} {item.unit}</span>
              <span>Sale {formatInr(item.sale_price)} · Purchase {formatInr(item.purchase_price)} · GST {item.gst_rate}%</span>
              <div className="card-actions">
                <button style={secondaryButtonStyle} onClick={() => {
                  const price = window.prompt(FormLabels.salePrice, item.sale_price);
                  if (price) void act(() => updateItem(item.id, { sale_price: price }), load);
                }}>{ActionLabels.edit}</button>
                <button style={dangerButtonStyle} onClick={() => {
                  if (window.confirm(ActionLabels.confirmDelete)) void act(() => deleteItem(item.id), load);
                }}>{ActionLabels.delete}</button>
              </div>
            </article>
          ))}
        </div>
      </section>
    </>
  );
}
