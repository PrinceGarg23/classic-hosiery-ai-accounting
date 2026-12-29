/**
 * App shell: brand header + dashboard page.
 * (Routing arrives with Phase 2 pages: parties, items, entries.)
 */
import { APP_NAME, APP_TAGLINE } from "./constants";
import { DashboardPage } from "./pages/DashboardPage";

export default function App() {
  return (
    <div>
      <header
        style={{
          background: "var(--color-navy)",
          color: "var(--color-cream)",
          padding: "var(--space-lg)",
        }}
      >
        <div style={{ maxWidth: "72rem", margin: "0 auto" }}>
          <span style={{ fontSize: "1.25rem", fontWeight: 700 }}>
            {APP_NAME}
          </span>{" "}
          <span style={{ color: "var(--color-orange)", fontWeight: 600 }}>
            {APP_TAGLINE}
          </span>
        </div>
      </header>
      <DashboardPage />
    </div>
  );
}
