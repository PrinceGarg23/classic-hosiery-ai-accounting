/** Party statement overlay: running balance, print, PDF, WhatsApp reminder. */
import { useEffect, useState } from "react";
import {
  downloadPartyStatement,
  fetchPartyReminder,
  fetchPartyStatement,
} from "../api/client";
import type { Party, PartyStatement as Statement } from "../api/types";
import { APP_NAME, Labels, ReportLabels, ShareLabels } from "../constants";
import { formatInr } from "../utils/format";
import { secondaryButtonStyle } from "./formStyles";
import { useToast } from "./Toast";

export function PartyStatement({
  party,
  onClose,
}: {
  party: Party;
  onClose: () => void;
}) {
  const toast = useToast();
  const [statement, setStatement] = useState<Statement | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    fetchPartyStatement(party.id)
      .then(setStatement)
      .catch(() => setError(Labels.backendOffline));
  }, [party.id]);

  async function sendReminder() {
    try {
      const reminder = await fetchPartyReminder(party.id);
      window.open(reminder.whatsapp_url, "_blank", "noopener");
      toast.success(reminder.note);
    } catch {
      toast.error(Labels.saveFailed);
    }
  }

  return (
    <div className="print-overlay" role="dialog" aria-label={ReportLabels.statement}>
      <div className="print-actions">
        <button
          type="button"
          style={secondaryButtonStyle}
          onClick={() => void downloadPartyStatement(party.id, party.name)}
        >
          {ReportLabels.downloadStatement}
        </button>
        <button type="button" style={secondaryButtonStyle} onClick={() => void sendReminder()}>
          {ReportLabels.sendReminder}
        </button>
        <button type="button" style={secondaryButtonStyle} onClick={() => window.print()}>
          {ReportLabels.printStatement}
        </button>
        <button type="button" style={secondaryButtonStyle} onClick={onClose}>
          {ShareLabels.close}
        </button>
      </div>
      <div className="print-invoice">
        <div className="print-head">
          <span className="print-business">{APP_NAME}</span>
          <span className="print-title">{ReportLabels.statement.toUpperCase()}</span>
        </div>
        <div className="print-meta">
          <span>
            <strong>{party.name}</strong>
            {party.gstin ? ` · GSTIN ${party.gstin}` : ""}
            {party.phone ? ` · ${party.phone}` : ""}
          </span>
        </div>
        {error && <p role="alert">{error}</p>}
        {!statement && !error && <p>{Labels.loading}</p>}
        {statement && (
          <>
            <p>
              {ReportLabels.openingBalance}: {formatInr(statement.opening_balance)} ·{" "}
              {ReportLabels.totalBilled}: {formatInr(statement.total_billed)} ·{" "}
              {ReportLabels.totalPaid}: {formatInr(statement.total_paid)}
            </p>
            {statement.rows.length === 0 ? (
              <p>{ReportLabels.noStatementRows}</p>
            ) : (
              <div className="table-scroll">
                <table className="print-table">
                  <thead>
                    <tr>
                      <th>{ReportLabels.date}</th>
                      <th>{ReportLabels.description}</th>
                      <th>{ReportLabels.debit}</th>
                      <th>{ReportLabels.credit}</th>
                      <th>{ReportLabels.balance}</th>
                    </tr>
                  </thead>
                  <tbody>
                    {statement.rows.map((row, index) => (
                      <tr key={`${row.row_date}-${index}`}>
                        <td>{row.row_date}</td>
                        <td>{row.description}</td>
                        <td>{Number(row.debit) ? formatInr(row.debit) : "-"}</td>
                        <td>{Number(row.credit) ? formatInr(row.credit) : "-"}</td>
                        <td>{formatInr(row.balance)}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
            <div className="print-totals">
              <strong>
                {ReportLabels.closingBalance}: {formatInr(statement.closing_balance)}
              </strong>
            </div>
            <p className="print-foot">{ShareLabels.computerGenerated}</p>
          </>
        )}
      </div>
    </div>
  );
}
