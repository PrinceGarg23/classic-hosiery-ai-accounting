/** Dashboard: headline metrics, sales trend, receivables, assistant. */
import { useEffect, useState } from "react";
import { fetchDashboardSummary, fetchEntries, fetchPartyLedger, fetchSalesByItem } from "../api/client";
import type { DashboardSummary } from "../api/types";
import { AssistantBox } from "../components/AssistantBox";
import { BarList, SalesTrendChart, type BarRow, type TrendPoint } from "../components/Charts";
import { StatCard } from "../components/StatCard";
import { Labels } from "../constants";
import { formatCount, formatInr } from "../utils/format";

export function DashboardPage() {
  const [summary, setSummary] = useState<DashboardSummary | null>(null);
  const [trend, setTrend] = useState<TrendPoint[]>([]);
  const [receivables, setReceivables] = useState<BarRow[]>([]);
  const [topProducts, setTopProducts] = useState<BarRow[]>([]);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    fetchDashboardSummary().then(setSummary).catch(() => setError(Labels.backendOffline));
    fetchEntries().then((entries) => {
      const byDay = new Map<string, number>();
      for (const e of entries.filter((x) => x.entry_type === "sale")) {
        byDay.set(e.entry_date, (byDay.get(e.entry_date) ?? 0) + Number(e.total_amount));
      }
      setTrend([...byDay.entries()].sort().slice(-7).map(([date, value]) => ({
        label: new Date(`${date}T00:00:00`).toLocaleDateString("en-IN", { day: "numeric", month: "short" }),
        value,
      })));
    }).catch(() => setTrend([]));
    fetchPartyLedger().then((r) => setReceivables(
      r.rows.map((row) => ({ label: row.party_name, value: Number(row.balance_due) })))).catch(() => {});
    fetchSalesByItem().then((r) => setTopProducts(
      r.rows.map((row) => ({ label: row.name, value: Number(row.taxable_revenue) })))).catch(() => {});
  }, []);

  return (
    <>
      <div className="page-head">
        <div>
          <div className="eyebrow">{Labels.dashboard}</div>
          <h1 className="page-title">{Labels.dashboardSubtitle}</h1>
        </div>
      </div>
      {error && <p role="alert" style={{ color: "var(--color-danger)" }}>{error}</p>}
      {!summary && !error && (
        <div className="stat-grid" aria-label={Labels.loading}>
          {[0,1,2,3].map((i) => <div key={i} className="skeleton" />)}
        </div>
      )}
      {summary && (
        <div className="stat-grid">
          <StatCard label={Labels.salesToday} value={formatInr(summary.sales_today)} accent icon="trend" />
          <StatCard label={Labels.salesThisMonth} value={formatInr(summary.sales_this_month)} icon="chart" />
          <StatCard label={Labels.receivables} value={formatInr(summary.receivables)} accent icon="wallet" />
          <StatCard label={Labels.payables} value={formatInr(summary.payables)} icon="invoice" />
          <StatCard label={Labels.stockValue} value={formatInr(summary.stock_value)} icon="box" />
          <StatCard label={Labels.lowStock} value={formatCount(summary.low_stock_count)} icon="alert" />
        </div>
      )}
      <div className="dashboard-charts">
        <SalesTrendChart points={trend} />
        <BarList title={Labels.receivablesByParty} rows={receivables} />
      </div>
      <BarList title={Labels.topProducts} rows={topProducts} />
      <AssistantBox />
    </>
  );
}
