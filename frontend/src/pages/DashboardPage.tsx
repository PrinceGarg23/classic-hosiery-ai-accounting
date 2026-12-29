/** Dashboard: headline metrics, date-range filters, charts, assistant. */
import { useCallback, useEffect, useState } from "react";
import {
  fetchDashboardSummary,
  fetchEntries,
  fetchPartyLedger,
  fetchSalesByItem,
} from "../api/client";
import type { DashboardSummary } from "../api/types";
import { AssistantBox } from "../components/AssistantBox";
import { BarList, SalesTrendChart, type BarRow, type TrendPoint } from "../components/Charts";
import { SkeletonCards } from "../components/Skeleton";
import { StatCard } from "../components/StatCard";
import { inputStyle, labelStyle, secondaryButtonStyle } from "../components/formStyles";
import { AccountLabels, FilterLabels, Labels, StockLabels } from "../constants";
import { formatCount, formatInr } from "../utils/format";

type Preset = "today" | "last7" | "month" | "custom";

const iso = (date: Date) => date.toISOString().slice(0, 10);

function presetRange(preset: Preset): { dateFrom: string; dateTo: string } {
  const today = new Date();
  if (preset === "today") return { dateFrom: iso(today), dateTo: iso(today) };
  if (preset === "last7") {
    const start = new Date(today);
    start.setDate(start.getDate() - 6);
    return { dateFrom: iso(start), dateTo: iso(today) };
  }
  const start = new Date(today.getFullYear(), today.getMonth(), 1);
  return { dateFrom: iso(start), dateTo: iso(today) };
}

export function DashboardPage() {
  const [summary, setSummary] = useState<DashboardSummary | null>(null);
  const [trend, setTrend] = useState<TrendPoint[]>([]);
  const [receivables, setReceivables] = useState<BarRow[]>([]);
  const [topProducts, setTopProducts] = useState<BarRow[]>([]);
  const [error, setError] = useState<string | null>(null);
  const [preset, setPreset] = useState<Preset>("month");
  const [range, setRange] = useState(() => presetRange("month"));
  const [customFrom, setCustomFrom] = useState(range.dateFrom);
  const [customTo, setCustomTo] = useState(range.dateTo);

  const loadSummary = useCallback((nextRange: { dateFrom: string; dateTo: string }) => {
    fetchDashboardSummary(nextRange)
      .then(setSummary)
      .catch(() => setError(Labels.backendOffline));
    fetchEntries({ entryType: "sale", dateFrom: nextRange.dateFrom, dateTo: nextRange.dateTo })
      .then((entries) => {
        const byDay = new Map<string, number>();
        for (const entry of entries) {
          byDay.set(
            entry.entry_date,
            (byDay.get(entry.entry_date) ?? 0) + Number(entry.total_amount),
          );
        }
        setTrend(
          [...byDay.entries()].sort().map(([date, value]) => ({
            label: new Date(`${date}T00:00:00`).toLocaleDateString("en-IN", {
              day: "numeric",
              month: "short",
            }),
            value,
          })),
        );
      })
      .catch(() => setTrend([]));
  }, []);

  useEffect(() => {
    loadSummary(range);
    fetchPartyLedger()
      .then((report) =>
        setReceivables(
          report.rows.map((row) => ({ label: row.party_name, value: Number(row.balance_due) })),
        ),
      )
      .catch(() => {});
    fetchSalesByItem()
      .then((report) =>
        setTopProducts(
          report.rows.map((row) => ({ label: row.name, value: Number(row.taxable_revenue) })),
        ),
      )
      .catch(() => {});
    // Initial load only; range changes reload via applyPreset/applyCustom.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  function applyPreset(next: Preset) {
    setPreset(next);
    if (next === "custom") return;
    const nextRange = presetRange(next);
    setRange(nextRange);
    setCustomFrom(nextRange.dateFrom);
    setCustomTo(nextRange.dateTo);
    loadSummary(nextRange);
  }

  function applyCustom() {
    if (!customFrom || !customTo || customTo < customFrom) return;
    const nextRange = { dateFrom: customFrom, dateTo: customTo };
    setRange(nextRange);
    loadSummary(nextRange);
  }

  const presets: { value: Preset; label: string }[] = [
    { value: "today", label: FilterLabels.today },
    { value: "last7", label: FilterLabels.last7Days },
    { value: "month", label: FilterLabels.thisMonth },
    { value: "custom", label: FilterLabels.custom },
  ];

  return (
    <>
      <div className="page-head">
        <div>
          <div className="eyebrow">{Labels.dashboard}</div>
          <h1 className="page-title">{Labels.dashboardSubtitle}</h1>
        </div>
      </div>

      <div className="filter-bar" role="group" aria-label={FilterLabels.dateRange}>
        <div className="preset-row">
          {presets.map(({ value, label }) => (
            <button
              key={value}
              type="button"
              className={`preset-chip${preset === value ? " active" : ""}`}
              aria-pressed={preset === value}
              onClick={() => applyPreset(value)}
            >
              {label}
            </button>
          ))}
        </div>
        {preset === "custom" && (
          <div className="custom-range">
            <label style={labelStyle}>
              {FilterLabels.from}
              <input
                style={inputStyle}
                type="date"
                value={customFrom}
                onChange={(e) => setCustomFrom(e.target.value)}
              />
            </label>
            <label style={labelStyle}>
              {FilterLabels.to}
              <input
                style={inputStyle}
                type="date"
                value={customTo}
                onChange={(e) => setCustomTo(e.target.value)}
              />
            </label>
            <button type="button" style={secondaryButtonStyle} onClick={applyCustom}>
              {FilterLabels.apply}
            </button>
          </div>
        )}
      </div>

      {error && (
        <p role="alert" style={{ color: "var(--color-danger)" }}>
          {error}
        </p>
      )}
      {!summary && !error && <SkeletonCards count={6} />}
      {summary && (
        <div className="stat-grid">
          <StatCard label={Labels.salesToday} value={formatInr(summary.sales_today)} accent icon="trend" />
          <StatCard label={FilterLabels.salesInRange} value={formatInr(summary.sales_in_range)} icon="chart" />
          <StatCard label={FilterLabels.purchasesInRange} value={formatInr(summary.purchases_in_range)} icon="invoice" />
          <StatCard label={Labels.receivables} value={formatInr(summary.receivables)} accent icon="wallet" />
          <StatCard label={Labels.payables} value={formatInr(summary.payables)} icon="invoice" />
          <StatCard label={Labels.stockValue} value={formatInr(summary.stock_value)} icon="box" />
          <StatCard label={Labels.lowStock} value={formatCount(summary.low_stock_count)} icon="alert" />
          <StatCard label={AccountLabels.monthlyTotal} value={formatInr(summary.expenses_this_month)} icon="accounts" />
        </div>
      )}
      {summary && summary.low_stock_items.length > 0 && (
        <section className="panel" aria-label={StockLabels.lowStockAlerts}>
          <h2>{StockLabels.lowStockAlerts}</h2>
          <p className="hint">{StockLabels.lowStockHint}</p>
          <div className="card-list">
            {summary.low_stock_items.map((item) => (
              <article key={item.item_id} className="list-card">
                <strong>{item.name} <span className="badge unpaid">{item.sku}</span></strong>
                <span>
                  {formatCount(item.stock_quantity)} {item.unit} {StockLabels.remaining}
                  {" · "}{StockLabels.reorderLevel}: {formatCount(item.reorder_level)}
                </span>
              </article>
            ))}
          </div>
        </section>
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
