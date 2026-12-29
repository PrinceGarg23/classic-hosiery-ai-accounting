/** Recent bills with GST invoice PDF download per bill. */
import { useEffect, useState } from "react";
import { downloadInvoice, fetchEntries } from "../api/client";
import type { Entry } from "../api/types";
import { AuthLabels } from "../constants";
import { formatInr } from "../utils/format";

export function RecentEntries() {
  const [entries, setEntries] = useState<Entry[]>([]);

  useEffect(() => {
    fetchEntries().then(setEntries).catch(() => setEntries([]));
  }, []);

  return (
    <section
      style={{
        background: "var(--color-surface)",
        borderRadius: "var(--radius-md)",
        padding: "var(--space-lg)",
      }}
    >
      <h2 style={{ marginTop: 0, color: "var(--color-navy)" }}>
        {AuthLabels.recentEntries}
      </h2>
      {entries.length === 0 && <p>{AuthLabels.noEntries}</p>}
      <div style={{ display: "grid", gap: "var(--space-sm)" }}>
        {entries.slice(0, 10).map((entry) => (
          <div
            key={entry.id}
            style={{
              display: "flex",
              justifyContent: "space-between",
              alignItems: "center",
              borderBottom: "1px solid var(--color-border)",
              paddingBottom: "var(--space-sm)",
            }}
          >
            <span>
              {entry.invoice_number ?? `#${entry.id}`} · {entry.entry_date} ·{" "}
              {entry.entry_type} · {formatInr(entry.total_amount)} ({entry.status})
            </span>
            <button
              onClick={() => void downloadInvoice(entry)}
              style={{
                background: "var(--color-orange)",
                color: "var(--color-navy)",
                border: "none",
                borderRadius: "var(--radius-sm)",
                padding: "var(--space-xs) var(--space-md)",
                cursor: "pointer",
                fontWeight: 600,
              }}
            >
              {AuthLabels.downloadInvoice}
            </button>
          </div>
        ))}
      </div>
    </section>
  );
}
