/** App shell: brand header, nav (bottom on phone), protected views. */
import { useState } from "react";
import { AuthProvider, useAuth } from "./auth/AuthContext";
import { AppNav, type AppView } from "./components/AppNav";
import { EntryForm } from "./components/EntryForm";
import { RecentEntries } from "./components/RecentEntries";
import { ReportsSection } from "./components/ReportsSection";
import { APP_NAME, APP_TAGLINE, AuthLabels, Labels } from "./constants";
import { DashboardPage } from "./pages/DashboardPage";
import { LoginPage } from "./pages/LoginPage";
import { ItemsPage, PartiesPage } from "./pages/MastersPage";

function Shell() {
  const { user, loading, logout } = useAuth();
  const [view, setView] = useState<AppView>("home");
  if (loading) return <p style={{ padding: "var(--space-xl)" }}>{Labels.loading}</p>;
  if (!user) return <LoginPage />;
  return (
    <div>
      <header className="app-header">
        <div className="app-header-inner">
          <span>
            <span style={{ fontSize: "1.25rem", fontWeight: 700 }}>{APP_NAME}</span>{" "}
            <span style={{ color: "var(--color-orange)", fontWeight: 600 }}>{APP_TAGLINE}</span>
          </span>
          <span style={{ display: "flex", alignItems: "center", gap: "var(--space-sm)", flexWrap: "wrap" }}>
            {user.full_name} ({user.role})
            <button onClick={logout} style={{
              background: "var(--color-orange)", color: "var(--color-navy)", border: "none",
              borderRadius: "var(--radius-sm)", padding: "var(--space-sm) var(--space-md)",
              cursor: "pointer", fontWeight: 600,
            }}>{AuthLabels.logout}</button>
          </span>
          <AppNav view={view} onChange={setView} />
        </div>
      </header>
      <main className="app-main">
        {view === "home" && <><DashboardPage /><EntryForm /></>}
        {view === "bills" && <RecentEntries />}
        {view === "parties" && <PartiesPage />}
        {view === "items" && <ItemsPage />}
        {view === "reports" && <ReportsSection />}
      </main>
    </div>
  );
}
export default function App() {
  return <AuthProvider><Shell /></AuthProvider>;
}
