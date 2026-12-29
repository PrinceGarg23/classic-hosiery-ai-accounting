/**
 * Natural-language question box (English/Hinglish) backed by
 * POST /api/v1/assistant/query.
 */
import { useState } from "react";
import { askAssistant } from "../api/client";
import { AssistantPlaceholder, Labels } from "../constants";

export function AssistantBox() {
  const [question, setQuestion] = useState("");
  const [answer, setAnswer] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  async function onAsk() {
    if (!question.trim()) return;
    setLoading(true);
    setError(null);
    try {
      const result = await askAssistant(question);
      setAnswer(result.answer);
    } catch (err) {
      setError(err instanceof Error ? err.message : Labels.backendOffline);
    } finally {
      setLoading(false);
    }
  }

  return (
    <section
      style={{
        background: "var(--color-navy)",
        borderRadius: "var(--radius-lg)",
        padding: "var(--space-lg)",
        color: "var(--color-cream)",
      }}
    >
      <h2 style={{ marginTop: 0 }}>{Labels.askAssistant}</h2>
      <div style={{ display: "flex", gap: "var(--space-sm)" }}>
        <input
          value={question}
          onChange={(event) => setQuestion(event.target.value)}
          onKeyDown={(event) => event.key === "Enter" && void onAsk()}
          placeholder={AssistantPlaceholder}
          style={{
            flex: 1,
            padding: "var(--space-md)",
            borderRadius: "var(--radius-sm)",
            border: "none",
            fontSize: "1rem",
          }}
        />
        <button
          onClick={() => void onAsk()}
          disabled={loading}
          style={{
            background: "var(--color-orange)",
            color: "var(--color-navy)",
            border: "none",
            borderRadius: "var(--radius-sm)",
            padding: "0 var(--space-lg)",
            fontWeight: 700,
            cursor: "pointer",
          }}
        >
          {loading ? Labels.loading : Labels.ask}
        </button>
      </div>
      {answer && <p style={{ marginBottom: 0 }}>{answer}</p>}
      {error && (
        <p style={{ marginBottom: 0, color: "var(--color-orange)" }}>{error}</p>
      )}
    </section>
  );
}
