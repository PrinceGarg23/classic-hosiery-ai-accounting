/** Business assistant: natural-language questions, English answers. */
import { useState } from "react";
import { askAssistant } from "../api/client";
import { AssistantPlaceholder, Labels } from "../constants";
import { Icon } from "./Icon";

export function AssistantBox() {
  const [question, setQuestion] = useState("");
  const [answer, setAnswer] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);
  async function onAsk() {
    if (!question.trim()) return;
    setLoading(true); setError(null);
    try {
      const result = await askAssistant(question);
      setAnswer(result.answer);
    } catch (err) {
      setError(err instanceof Error ? err.message : Labels.backendOffline);
    } finally { setLoading(false); }
  }
  return (
    <section className="assistant-panel">
      <h2 style={{ display: "flex", gap: ".5rem", alignItems: "center", position: "relative", zIndex: 1 }}>
        <Icon name="spark" size={22} /> {Labels.askAssistant}
      </h2>
      <p className="hint" style={{ position: "relative", zIndex: 1 }}>{Labels.assistantHint}</p>
      <div className="assistant-row" style={{ position: "relative", zIndex: 1 }}>
        <input value={question} onChange={(e) => setQuestion(e.target.value)}
          onKeyDown={(e) => e.key === "Enter" && void onAsk()}
          placeholder={AssistantPlaceholder} aria-label={Labels.askAssistant}
          style={{ flex: 1, padding: "var(--space-md)", borderRadius: "var(--radius-sm)", border: "none", fontSize: "1rem" }} />
        <button onClick={() => void onAsk()} disabled={loading || !question.trim()}
          style={{ background: "var(--gradient-gold)", color: "var(--color-navy-deep)", border: "none",
            borderRadius: "var(--radius-sm)", padding: "0 var(--space-lg)", fontWeight: 700, cursor: "pointer" }}>
          {loading ? Labels.loading : Labels.ask}
        </button>
      </div>
      {answer && <p style={{ marginBottom: 0, position: "relative", zIndex: 1 }} role="status">{answer}</p>}
      {error && <p style={{ marginBottom: 0, color: "var(--color-orange)", position: "relative", zIndex: 1 }} role="alert">{error}</p>}
    </section>
  );
}
