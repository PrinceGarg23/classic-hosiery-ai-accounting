/** Reports section: GST summary, udhaar ageing, item-wise sales. */
import { useEffect, useState } from "react";
import {
  fetchGstSummary,
  fetchPartyLedger,
  fetchSalesByItem,
} from "../api/client";
import type {
  GstSummary,
  PartyLedgerReport,
  SalesByItemReport,
} from "../api/types";
import { FormLabels } from "../constants";
import { formatCount, formatInr } from "../utils/format";
import { headingStyle, sectionStyle } from "./formStyles";

export function ReportsSection() {
  const [gst, setGst] = useState<GstSummary | null>(null);
  const [ledger, setLedger] = useState<PartyLedgerReport | null>(null);
  const [sales, setSales] = useState<SalesByItemReport | null>(null);

  useEffect(() => {
    fetchGstSummary().then(setGst).catch(() => setGst(null));
    fetchPartyLedger().then(setLedger).catch(() => setLedger(null));
    fetchSalesByItem().then(setSales).catch(() => setSales(null));
  }, []);

  return (
    <section style={sectionStyle}>
      <h2 style={headingStyle}>{FormLabels.reports}</h2>

      {gst && (
        <>
          <h3 style={{ color: "var(--color-navy)" }}>{FormLabels.gstSummary}</h3>
          <p>
            {FormLabels.outputTax}: {formatInr(gst.sales.total_tax)} ·{" "}
            {FormLabels.inputTax}: {formatInr(gst.purchases.total_tax)} ·{" "}
            <strong>
              {FormLabels.netPayable}: {formatInr(gst.net_tax_payable)}
            </strong>
          </p>
        </>
      )}

      {ledger && (
        <>
          <h3 style={{ color: "var(--color-navy)" }}>{FormLabels.udhaarAgeing}</h3>
          <p>
            {FormLabels.totalDue}: {formatInr(ledger.total_balance_due)}
          </p>
          {ledger.rows.length === 0 && <p>{FormLabels.noDues}</p>}
          <div className="card-list">
          {ledger.rows.map((row) => (
            <p key={row.party_id} className="list-card">
              {row.party_name}: {formatInr(row.balance_due)} (
              {row.buckets
                .filter((bucket) => Number(bucket.amount) > 0)
                .map((bucket) => `${bucket.label}: ${formatInr(bucket.amount)}`)
                .join(" · ")}
              )
            </p>
          ))}
          </div>
        </>
      )}

      {sales && (
        <>
          <h3 style={{ color: "var(--color-navy)" }}>{FormLabels.salesByItem}</h3>
          <div className="card-list">
          {sales.rows.map((row) => (
            <p key={row.item_id} className="list-card">
              {row.name} ({row.sku}): {formatCount(row.quantity_sold)} pcs ·{" "}
              {formatInr(row.taxable_revenue)}
            </p>
          ))}
          </div>
        </>
      )}
    </section>
  );
}
