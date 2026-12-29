/** CSV backup export + import (parties, products, invoices). */
import { useRef, useState } from "react";
import { downloadCsv, importCsv } from "../api/client";
import type { DataKind } from "../api/types";
import { useAuth } from "../auth/AuthContext";
import { DataLabels, Labels } from "../constants";
import { errorStyle, headingStyle, secondaryButtonStyle, sectionStyle } from "./formStyles";
import { useToast } from "./Toast";

const EXPORTS: { kind: DataKind; label: string }[] = [
  { kind: "parties", label: DataLabels.exportParties },
  { kind: "items", label: DataLabels.exportItems },
  { kind: "entries", label: DataLabels.exportEntries },
];
const IMPORTS: { kind: DataKind; label: string }[] = [
  { kind: "parties", label: DataLabels.importParties },
  { kind: "items", label: DataLabels.importItems },
  { kind: "entries", label: DataLabels.importEntries },
];

export function DataExchange() {
  const { user } = useAuth();
  const toast = useToast();
  const [busy, setBusy] = useState<string | null>(null);
  const [errors, setErrors] = useState<string[]>([]);
  const fileInputs = useRef<Record<string, HTMLInputElement | null>>({});
  const isAdmin = user?.role === "admin";

  async function onExport(kind: DataKind) {
    setBusy(`export-${kind}`);
    try {
      await downloadCsv(kind);
      toast.success(DataLabels.backupNote);
    } catch (err) {
      toast.error(err instanceof Error ? err.message : Labels.saveFailed);
    } finally {
      setBusy(null);
    }
  }

  async function onImport(kind: DataKind, file: File | undefined) {
    if (!file) return;
    setBusy(`import-${kind}`);
    setErrors([]);
    try {
      const result = await importCsv(kind, await file.text());
      toast.success(
        `${DataLabels.imported}: ${result.created} ${DataLabels.created}, ` +
          `${result.skipped} ${DataLabels.skipped}.`,
      );
      setErrors(result.errors);
    } catch (err) {
      toast.error(err instanceof Error ? err.message : Labels.saveFailed);
    } finally {
      setBusy(null);
    }
  }

  return (
    <section style={sectionStyle} aria-labelledby="data-exchange-heading">
      <h2 id="data-exchange-heading" style={headingStyle}>
        {DataLabels.title}
      </h2>
      <p className="hint">{DataLabels.hint}</p>
      <div className="card-actions" role="group" aria-label={DataLabels.title}>
        {EXPORTS.map(({ kind, label }) => (
          <button
            key={kind}
            type="button"
            style={secondaryButtonStyle}
            disabled={busy !== null}
            onClick={() => void onExport(kind)}
          >
            {busy === `export-${kind}` ? Labels.loading : label}
          </button>
        ))}
      </div>
      {isAdmin ? (
        <div className="card-actions" style={{ marginTop: "var(--space-md)" }}>
          {IMPORTS.map(({ kind, label }) => (
            <span key={kind}>
              <input
                ref={(element) => {
                  fileInputs.current[kind] = element;
                }}
                type="file"
                accept=".csv,text/csv"
                className="sr-only"
                aria-label={label}
                onChange={(event) => {
                  void onImport(kind, event.target.files?.[0]);
                  event.target.value = "";
                }}
              />
              <button
                type="button"
                style={secondaryButtonStyle}
                disabled={busy !== null}
                onClick={() => fileInputs.current[kind]?.click()}
              >
                {busy === `import-${kind}` ? Labels.loading : label}
              </button>
            </span>
          ))}
        </div>
      ) : (
        <p className="hint">{DataLabels.adminOnly}</p>
      )}
      {errors.length > 0 && (
        <div style={errorStyle} role="alert">
          {errors.slice(0, 5).map((error) => (
            <div key={error}>{error}</div>
          ))}
        </div>
      )}
    </section>
  );
}
