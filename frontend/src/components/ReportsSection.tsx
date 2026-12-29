/** Reports: GST summary, receivables ageing, sales by product. */
import { useEffect, useState } from "react";
import {
  downloadReportCsv,
  fetchGstSummary,
  fetchGstr1,
  fetchGstr3b,
  fetchPartyLedger,
  fetchProfit,
  fetchSalesByItem,
} from "../api/client";
import type {
  GstSummary,
  Gstr1Report,
  Gstr3bReport,
  PartyLedgerReport,
  ProfitReport,
  SalesByItemReport,
} from "../api/types";
import { FormLabels, ReportLabels } from "../constants";
import { formatCount, formatInr } from "../utils/format";
import { SkeletonPanel } from "./Skeleton";
import { secondaryButtonStyle } from "./formStyles";

export function ReportsSection() {
  const [gst, setGst] = useState<GstSummary | null>(null);
  const [ledger, setLedger] = useState<PartyLedgerReport | null>(null);
  const [sales, setSales] = useState<SalesByItemReport | null>(null);
  const [gstr1, setGstr1] = useState<Gstr1Report | null>(null);
  const [gstr3b, setGstr3b] = useState<Gstr3bReport | null>(null);
  const [profit, setProfit] = useState<ProfitReport | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchGstSummary().then(setGst).catch(() => setGst(null));
    fetchPartyLedger().then(setLedger).catch(() => setLedger(null));
    fetchSalesByItem().then(setSales).catch(() => setSales(null))
      .finally(() => setLoading(false));
    fetchGstr1().then(setGstr1).catch(() => setGstr1(null));
    fetchGstr3b().then(setGstr3b).catch(() => setGstr3b(null));
    fetchProfit().then(setProfit).catch(() => setProfit(null));
  }, []);

  return (
    <section className="panel">
      <h2>{FormLabels.reports}</h2><p className="hint">{FormLabels.reportsHint}</p>
      {loading && <SkeletonPanel />}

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
          <h3 style={{ color: "var(--color-navy)" }}>{FormLabels.receivablesAgeing}</h3>
          <p>
            {FormLabels.totalDue}: {formatInr(ledger.total_balance_due)}
          </p>
          {ledger.rows.length === 0 && <div className="empty-state"><span className="empty-icon">✓</span>{FormLabels.noDues}</div>}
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
          {sales.rows.length === 0 && <div className="empty-state"><span className="empty-icon">📊</span>{FormLabels.noSales}</div>}
          <div className="card-list">
          {sales.rows.map((row) => (
            <p key={row.item_id} className="list-card">
              {row.name} ({row.sku}): {formatCount(row.quantity_sold)} units ·{" "}
              {formatInr(row.taxable_revenue)}
            </p>
          ))}
          </div>
        </>
      )}

      {profit && (
        <>
          <h3 style={{ color: "var(--color-navy)" }}>{ReportLabels.profit}</h3>
          <p className="hint">{ReportLabels.profitHint}</p>
          <div className="card-list">
            <p className="list-card">{ReportLabels.sales}: {formatInr(profit.sales_taxable_value)}</p>
            <p className="list-card">{ReportLabels.cogs}: {formatInr(profit.cost_of_goods_sold)}</p>
            <p className="list-card">
              {ReportLabels.grossProfit}: {formatInr(profit.gross_profit)} ({profit.gross_margin_percent}% {ReportLabels.margin})
            </p>
            <p className="list-card">{ReportLabels.expenses}: {formatInr(profit.total_expenses)}</p>
            <p className="list-card">
              <strong>{ReportLabels.netProfit}: {formatInr(profit.net_profit_estimate)}</strong>
              {" "}({profit.net_margin_percent}% {ReportLabels.margin})
            </p>
          </div>
        </>
      )}

      {gstr1 && (
        <>
          <h3 style={{ color: "var(--color-navy)" }}>{ReportLabels.gstr1}</h3>
          <p className="hint">{ReportLabels.gstr1Hint}</p>
          <p>
            {ReportLabels.invoices}: {formatCount(gstr1.invoice_count)} · {ReportLabels.b2b}:{" "}
            {formatInr(gstr1.b2b_taxable_value)} · {ReportLabels.b2c}: {formatInr(gstr1.b2c_taxable_value)}
            {" "}· {ReportLabels.totalTax}: {formatInr(gstr1.total_tax)}
          </p>
          <button type="button" style={secondaryButtonStyle}
            onClick={() => void downloadReportCsv("gstr1")}>
            {ReportLabels.downloadCsv} (GSTR-1)
          </button>
          <div className="card-list" style={{ marginTop: "var(--space-md)" }}>
            {gstr1.rows.map((row) => (
              <p key={row.entry_id} className="list-card">
                {row.invoice_date} · {row.invoice_number ?? row.entry_id} · {row.party_name}
                {" "}<span className="badge">{row.supply_type}</span>
                <br />
                {ReportLabels.taxable}: {formatInr(row.taxable_value)} · {ReportLabels.totalTax}:{" "}
                {formatInr(row.total_tax)} · {formatInr(row.total_amount)}
              </p>
            ))}
            {gstr1.hsn_summary.map((row) => (
              <p key={row.hsn_code} className="list-card">
                HSN {row.hsn_code}: {formatCount(row.quantity)} units ·{" "}
                {formatInr(row.taxable_value)} · {ReportLabels.totalTax}: {formatInr(row.total_tax)}
              </p>
            ))}
          </div>
        </>
      )}

      {gstr3b && (
        <>
          <h3 style={{ color: "var(--color-navy)" }}>{ReportLabels.gstr3b}</h3>
          <p className="hint">{ReportLabels.gstr3bHint}</p>
          <div className="card-list">
            <p className="list-card">
              {ReportLabels.outward}: {formatInr(gstr3b.outward.taxable_value)} ·{" "}
              {ReportLabels.totalTax}: {formatInr(gstr3b.outward.total_tax)}
            </p>
            <p className="list-card">
              {ReportLabels.inputCredit}: {formatInr(gstr3b.input_credit.taxable_value)} ·{" "}
              {ReportLabels.totalTax}: {formatInr(gstr3b.input_credit.total_tax)}
            </p>
            <p className="list-card">
              <strong>{ReportLabels.netPayable}: {formatInr(gstr3b.net_tax_payable)}</strong>
              {" "}(CGST {formatInr(gstr3b.net_cgst_payable)} · SGST {formatInr(gstr3b.net_sgst_payable)}
              {" "}· IGST {formatInr(gstr3b.net_igst_payable)})
            </p>
          </div>
          <button type="button" style={{ ...secondaryButtonStyle, marginTop: "var(--space-md)" }}
            onClick={() => void downloadReportCsv("gstr3b")}>
            {ReportLabels.downloadCsv} (GSTR-3B)
          </button>
        </>
      )}
    </section>
  );
}
