/** App shell: brand header, nav (bottom on phone), protected views. */
import { useCallback, useEffect, useState } from "react";
import { AuthProvider, useAuth } from "./auth/AuthContext";
import { AppNav, type AppView } from "./components/AppNav";
import { EntryForm } from "./components/EntryForm";
import { RecentEntries } from "./components/RecentEntries";
import { DataExchange } from "./components/DataExchange";
import { GlobalSearch } from "./components/GlobalSearch";
import { ReportsSection } from "./components/ReportsSection";
import { SkeletonCards } from "./components/Skeleton";
import { ToastProvider } from "./components/Toast";
import { fetchSettings } from "./api/client";
import {
  A11yLabels, APP_NAME, APP_TAGLINE, AuthLabels, SearchLabels, SettingsLabels,
} from "./constants";
import { AccountsPage } from "./pages/AccountsPage";
import { DashboardPage } from "./pages/DashboardPage";
import { LoginPage } from "./pages/LoginPage";
import { ItemsPage, PartiesPage } from "./pages/MastersPage";
import { SettingsPage } from "./pages/SettingsPage";
import { InventoryPage } from "./pages/InventoryPage";

function Shell() {
  const { user, loading, logout } = useAuth();
  const [view, setView] = useState<AppView>("home");
  const [demoMode, setDemoMode] = useState(false);
  const refreshSettings = useCallback(() => {
    fetchSettings().then((s) => setDemoMode(s.demo_mode)).catch(() => {});
  }, []);
  useEffect(() => { if (user) refreshSettings(); }, [user, refreshSettings]);
  useEffect(() => {
    const views: AppView[] = [
      "home", "bills", "parties", "items", "accounts", "reports", "inventory", "settings",
    ];
    function onKey(event: KeyboardEvent) {
      if (!event.altKey) return;
      const index = Number(event.key) - 1;
      if (index >= 0 && index < views.length) {
        event.preventDefault();
        setView(views[index]);
      }
    }
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, []);
  if (loading) return <main className="app-main"><SkeletonCards count={6} /></main>;
  if (!user) return <LoginPage />;
  return (
    <div>
      <a className="skip-link" href="#main-content">{A11yLabels.skipToContent}</a>
      <header className="app-header">
        <div className="app-header-inner">
          <span className="brand">
            <span className="brand-mark" aria-hidden>CH</span>
            <span>
              <span className="brand-name">{APP_NAME}</span>
              <br /><span className="brand-tag">{APP_TAGLINE}</span>
            </span>
          </span>
          <span className="user-chip">
            {user.full_name} ({user.role})
            <button onClick={logout} style={{
              background: "var(--gradient-gold)", color: "var(--color-navy-deep)", border: "none",
              borderRadius: "var(--radius-sm)", padding: "var(--space-sm) var(--space-md)",
              cursor: "pointer", fontWeight: 600,
            }}>{AuthLabels.logout}</button>
          </span>
          <GlobalSearch onNavigate={setView} />
          <AppNav view={view} onChange={setView} />
        </div>
      </header>
      {demoMode && (
        <div className="demo-banner" role="status">{SettingsLabels.demoBanner}</div>
      )}
      <main className="app-main" id="main-content" tabIndex={-1}>
        {view === "home" && <><DashboardPage /><EntryForm /></>}
        {view === "bills" && <RecentEntries />}
        {view === "parties" && <PartiesPage />}
        {view === "items" && <ItemsPage />}
        {view === "accounts" && <AccountsPage />}
        {view === "reports" && <><ReportsSection /><DataExchange /></>}
        {view === "inventory" && <InventoryPage />}
        {view === "settings" && <SettingsPage onSettingsChange={refreshSettings} />}
        <p className="shortcuts-hint" title={SearchLabels.shortcutsTitle}>
          {SearchLabels.shortcutsHint}
        </p>
      </main>
    </div>
  );
}
export default function App() {
  return (
    <AuthProvider>
      <ToastProvider>
        <Shell />
      </ToastProvider>
    </AuthProvider>
  );
}
