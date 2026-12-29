/** Create-party and create-product forms with inline validation. */
import { useState } from "react";
import { createItem, createParty } from "../api/client";
import {
  DefaultGstRate, Labels,
  DefaultStateCode,
  DefaultUnit,
  FormLabels,
  PartyTypes,
} from "../constants";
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
import { useToast } from "./Toast";

function useFormMessage(onSaved?: () => void) {
  const toast = useToast();
  const [message, setMessage] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);
  async function run(action: () => Promise<unknown>) {
    setMessage(null);
    setError(null);
    try {
      await action();
      setMessage(FormLabels.saved);
      toast.success(FormLabels.saved);
      onSaved?.();
    } catch (err) {
      const text = err instanceof Error ? err.message : Labels.saveFailed;
      setError(text);
      toast.error(text);
    }
  }
  return { message, error, run };
}

export function PartyForm({ onSaved }: { onSaved?: () => void }) {
  const [name, setName] = useState("");
  const [partyType, setPartyType] = useState<string>(PartyTypes[0]);
  const [gstin, setGstin] = useState("");
  const [city, setCity] = useState("");
  const [stateCode, setStateCode] = useState(DefaultStateCode);
  const [phone, setPhone] = useState("");
  const { message, error, run } = useFormMessage(onSaved);

  return (
    <section style={sectionStyle}>
      <h2 style={headingStyle}>{FormLabels.newParty}</h2>
      <form
        style={formGridStyle}
        onSubmit={(event) => {
          event.preventDefault();
          void run(() =>
            createParty({
              name,
              party_type: partyType,
              gstin: gstin || null,
              city: city || null,
              state_code: stateCode,
              phone: phone || null,
            }),
          );
        }}
      >
        <label style={labelStyle}>
          {FormLabels.name}
          <input style={inputStyle} required value={name} onChange={(e) => setName(e.target.value)} />
        </label>
        <label style={labelStyle}>
          {FormLabels.partyType}
          <select style={inputStyle} value={partyType} onChange={(e) => setPartyType(e.target.value)}>
            <option value="customer">{FormLabels.customer}</option>
            <option value="supplier">{FormLabels.supplier}</option>
            <option value="both">{FormLabels.both}</option>
          </select>
        </label>
        <label style={labelStyle}>
          {FormLabels.gstin}
          <input style={inputStyle} value={gstin} onChange={(e) => setGstin(e.target.value)} />
        </label>
        <label style={labelStyle}>
          {FormLabels.city}
          <input style={inputStyle} value={city} onChange={(e) => setCity(e.target.value)} />
        </label>
        <label style={labelStyle}>
          {FormLabels.stateCode}
          <input style={inputStyle} required maxLength={2} value={stateCode} onChange={(e) => setStateCode(e.target.value)} />
        </label>
        <label style={labelStyle}>
          {FormLabels.phone}
          <input style={inputStyle} value={phone} onChange={(e) => setPhone(e.target.value)} />
        </label>
        <button type="submit" style={primaryButtonStyle}>{FormLabels.save}</button>
      </form>
      {message && <p style={successStyle}>{message}</p>}
      {error && <p style={errorStyle}>{error}</p>}
    </section>
  );
}

export function ItemForm({ onSaved }: { onSaved?: () => void }) {
  const [sku, setSku] = useState("");
  const [name, setName] = useState("");
  const [category, setCategory] = useState("");
  const [hsn, setHsn] = useState("");
  const [gstRate, setGstRate] = useState(DefaultGstRate);
  const [unit, setUnit] = useState(DefaultUnit);
  const [purchasePrice, setPurchasePrice] = useState("");
  const [salePrice, setSalePrice] = useState("");
  const [stock, setStock] = useState("0");
  const { message, error, run } = useFormMessage(onSaved);

  return (
    <section style={sectionStyle}>
      <h2 style={headingStyle}>{FormLabels.newItem}</h2>
      <form
        style={formGridStyle}
        onSubmit={(event) => {
          event.preventDefault();
          void run(() =>
            createItem({
              sku,
              name,
              category,
              hsn_code: hsn,
              gst_rate: gstRate,
              unit,
              purchase_price: purchasePrice || "0",
              sale_price: salePrice || "0",
              stock_quantity: Number(stock || 0),
            }),
          );
        }}
      >
        <label style={labelStyle}>
          {FormLabels.sku}
          <input style={inputStyle} required value={sku} onChange={(e) => setSku(e.target.value)} />
        </label>
        <label style={labelStyle}>
          {FormLabels.name}
          <input style={inputStyle} required value={name} onChange={(e) => setName(e.target.value)} />
        </label>
        <label style={labelStyle}>
          {FormLabels.category}
          <input style={inputStyle} required value={category} onChange={(e) => setCategory(e.target.value)} />
        </label>
        <label style={labelStyle}>
          {FormLabels.hsn}
          <input style={inputStyle} required value={hsn} onChange={(e) => setHsn(e.target.value)} />
        </label>
        <label style={labelStyle}>
          {FormLabels.gstRate}
          <input style={inputStyle} type="number" min="0" max="28" step="0.01" value={gstRate} onChange={(e) => setGstRate(e.target.value)} />
        </label>
        <label style={labelStyle}>
          {FormLabels.unit}
          <input style={inputStyle} value={unit} onChange={(e) => setUnit(e.target.value)} />
        </label>
        <label style={labelStyle}>
          {FormLabels.purchasePrice}
          <input style={inputStyle} type="number" min="0" step="0.01" value={purchasePrice} onChange={(e) => setPurchasePrice(e.target.value)} />
        </label>
        <label style={labelStyle}>
          {FormLabels.salePrice}
          <input style={inputStyle} type="number" min="0" step="0.01" value={salePrice} onChange={(e) => setSalePrice(e.target.value)} />
        </label>
        <label style={labelStyle}>
          {FormLabels.openingStock}
          <input style={inputStyle} type="number" min="0" value={stock} onChange={(e) => setStock(e.target.value)} />
        </label>
        <button type="submit" style={primaryButtonStyle}>{FormLabels.save}</button>
      </form>
      {message && <p style={successStyle}>{message}</p>}
      {error && <p style={errorStyle}>{error}</p>}
    </section>
  );
}
