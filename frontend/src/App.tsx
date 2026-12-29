/**
 * App shell: brand header + protected dashboard.
 * Without a valid session the login page is shown instead.
 */
import { AuthProvider, useAuth } from "./auth/AuthContext";
import { APP_NAME, APP_TAGLINE, AuthLabels, Labels } from "./constants";
import { DashboardPage } from "./pages/DashboardPage";
import { LoginPage } from "./pages/LoginPage";

function Shell() {
  const { user, loading, logout } = useAuth();
  if (loading) return <p style={{ padding: "var(--space-xl)" }}>{Labels.loading}</p>;
  if (!user) return <LoginPage />;
  return (
    <div>
      <header
        style={{
          background: "var(--color-navy)",
          color: "var(--color-cream)",
          padding: "var(--space-lg)",
        }}
      >
        <div
          style={{
            maxWidth: "72rem",
            margin: "0 auto",
            display: "flex",
            justifyContent: "space-between",
            alignItems: "center",
          }}
        >
          <span>
            <span style={{ fontSize: "1.25rem", fontWeight: 700 }}>{APP_NAME}</span>{" "}
            <span style={{ color: "var(--color-orange)", fontWeight: 600 }}>
              {APP_TAGLINE}
            </span>
          </span>
          <span>
            {user.full_name} ({user.role}){" "}
            <button
              onClick={logout}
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
              {AuthLabels.logout}
            </button>
          </span>
        </div>
      </header>
      <DashboardPage />
    </div>
  );
}

export default function App() {
  return (
    <AuthProvider>
      <Shell />
    </AuthProvider>
  );
}
