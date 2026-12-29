/** Dashboard: headline stat cards (2-col on phone) + assistant box. */
import { useEffect, useState } from "react";
import { fetchDashboardSummary } from "../api/client";
import type { DashboardSummary } from "../api/types";
import { AssistantBox } from "../components/AssistantBox";
import { StatCard } from "../components/StatCard";
import { Labels } from "../constants";
import { formatCount, formatInr } from "../utils/format";

export function DashboardPage() {
  const [summary, setSummary] = useState<DashboardSummary | null>(null);
  const [error, setError] = useState<string | null>(null);
  useEffect(() => {
    fetchDashboardSummary().then(setSummary).catch(() => setError(Labels.backendOffline));
  }, []);
  return (
    <>
      {error && <p style={{ color: "var(--color-danger)" }}>{error}</p>}
      {!summary && !error && <p>{Labels.loading}</p>}
      {summary && (
        <div className="stat-grid">
          <StatCard label={Labels.salesToday} value={formatInr(summary.sales_today)} accent />
          <StatCard label={Labels.salesThisMonth} value={formatInr(summary.sales_this_month)} />
          <StatCard label={Labels.receivables} value={formatInr(summary.receivables)} accent />
          <StatCard label={Labels.payables} value={formatInr(summary.payables)} />
          <StatCard label={Labels.stockValue} value={formatInr(summary.stock_value)} />
          <StatCard label={Labels.lowStock} value={formatCount(summary.low_stock_count)} />
        </div>
      )}
      <AssistantBox />
    </>
  );
}
