/** Login page — shown whenever there is no valid session. */
import { useState, type FormEvent } from "react";
import { useAuth } from "../auth/AuthContext";
import { APP_NAME, APP_TAGLINE, AuthLabels } from "../constants";

export function LoginPage() {
  const { login } = useAuth();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  async function onSubmit(event: FormEvent) {
    event.preventDefault();
    setBusy(true);
    setError(null);
    try {
      await login(email, password);
    } catch {
      setError(AuthLabels.loginFailed);
    } finally {
      setBusy(false);
    }
  }

  const inputStyle = {
    width: "100%",
    minHeight: "var(--touch-target)",
    fontSize: "1rem",
    padding: "var(--space-sm) var(--space-md)",
    border: "1px solid var(--color-border)",
    borderRadius: "var(--radius-sm)",
    fontFamily: "var(--font-family)",
  } as const;

  return (
    <main className="login-shell">
     <div className="login-wrap">
      <span className="brand-mark" aria-hidden>CH</span>
      <h1>{APP_NAME}</h1>
      <p style={{ color: "var(--color-orange-dark)", fontWeight: 700, margin: ".2rem 0 0" }}>{APP_TAGLINE}</p>
      <h2 style={{ color: "var(--color-navy)", marginBottom: ".25rem" }}>{AuthLabels.loginTitle}</h2>
      <p style={{ color: "var(--color-text-muted)", marginTop: 0 }}>{AuthLabels.loginSubtitle}</p>
      <form onSubmit={onSubmit} style={{ display: "grid", gap: "var(--space-md)" }}>
        <label>
          {AuthLabels.email}
          <input
            type="email"
            required
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            style={inputStyle}
          />
        </label>
        <label>
          {AuthLabels.password}
          <input
            type="password"
            required
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            style={inputStyle}
          />
        </label>
        {error && <p style={{ color: "var(--color-danger)" }}>{error}</p>}
        <button
          type="submit"
          disabled={busy}
          style={{
            background: "var(--gradient-navy)",
            color: "var(--color-cream)",
            border: "none",
            borderRadius: "var(--radius-sm)",
            padding: "var(--space-sm) var(--space-md)",
            minHeight: "var(--touch-target)",
            cursor: "pointer",
            fontWeight: 600,
          }}
        >
          {busy ? AuthLabels.signingIn : AuthLabels.login}
        </button>
      </form>
      <p style={{ color: "var(--color-text-muted)", fontSize: "0.875rem" }}>
        {AuthLabels.demoHint}
      </p>
     </div>
    </main>
  );
}
