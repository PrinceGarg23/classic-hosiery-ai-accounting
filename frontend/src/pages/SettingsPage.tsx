/** Settings: business profile, team access, audit log, demo controls. */
import { useCallback, useEffect, useState } from "react";
import {
  createUser, fetchAuditLog, fetchSettings, fetchUsers, resetDemoData,
  resetUserPassword, updateSettings, updateUser,
} from "../api/client";
import type { AuditEntry, BusinessSettings, User, UserRole } from "../api/types";
import { useAuth } from "../auth/AuthContext";
import {
  errorStyle, formGridStyle, headingStyle, inputStyle, labelStyle,
  primaryButtonStyle, secondaryButtonStyle, sectionStyle, successStyle,
} from "../components/formStyles";
import { SkeletonList } from "../components/Skeleton";
import { useToast } from "../components/Toast";
import {
  ActionLabels, AuthLabels, FormLabels, Labels, SettingsLabels, UserRoles,
} from "../constants";

const roleLabel = (role: UserRole) =>
  role === "admin" ? SettingsLabels.admin
    : role === "staff" ? SettingsLabels.staff : SettingsLabels.accountant;

export function SettingsPage({ onSettingsChange }: { onSettingsChange?: () => void }) {
  const { user: me } = useAuth();
  const toast = useToast();
  const isAdmin = me?.role === "admin";
  const [settings, setSettings] = useState<BusinessSettings | null>(null);
  const [users, setUsers] = useState<User[]>([]);
  const [audit, setAudit] = useState<AuditEntry[]>([]);
  const [message, setMessage] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [newUser, setNewUser] = useState({ email: "", full_name: "", password: "", role: "staff" });
  const [passwordFor, setPasswordFor] = useState<number | null>(null);
  const [newPassword, setNewPassword] = useState("");

  const load = useCallback(() => {
    fetchSettings().then(setSettings).catch(() => setError(Labels.backendOffline));
    if (isAdmin) {
      fetchUsers().then(setUsers).catch(() => setUsers([]));
      fetchAuditLog().then(setAudit).catch(() => setAudit([]));
    }
  }, [isAdmin]);
  useEffect(load, [load]);

  async function act(action: () => Promise<unknown>): Promise<boolean> {
    setMessage(null); setError(null);
    try {
      await action();
      setMessage(FormLabels.saved);
      toast.success(FormLabels.saved);
      load();
      onSettingsChange?.();
      return true;
    } catch (err) {
      const text = err instanceof Error ? err.message : Labels.saveFailed;
      setError(text);
      toast.error(text);
      return false;
    }
  }

  return (
    <>
      <div className="page-head">
        <div>
          <div className="eyebrow">{SettingsLabels.title}</div>
          <h1 className="page-title">{SettingsLabels.subtitle}</h1>
        </div>
      </div>
      {message && <p style={successStyle} role="status">{message}</p>}
      {error && <p style={errorStyle} role="alert">{error}</p>}
      {!settings && !error && <SkeletonList />}

      {settings && (
        <section style={sectionStyle}>
          <h2 style={headingStyle}>{SettingsLabels.businessProfile}</h2>
          <p className="hint">{SettingsLabels.profileHint}</p>
          <form
            style={formGridStyle}
            onSubmit={(e) => {
              e.preventDefault();
              if (!settings.business_name.trim()) {
                setError(`${SettingsLabels.businessName}: ${Labels.requiredField}`);
                return;
              }
              void act(() => updateSettings({
                business_name: settings.business_name.trim(),
                gstin: settings.gstin || null,
                address: settings.address || null,
                phone: settings.phone || null,
                email: settings.email || null,
                state_code: settings.state_code,
                demo_mode: settings.demo_mode,
              }));
            }}
          >
            <label style={labelStyle}>{SettingsLabels.businessName}
              <input style={inputStyle} required disabled={!isAdmin}
                value={settings.business_name}
                onChange={(e) => setSettings({ ...settings, business_name: e.target.value })} />
            </label>
            <label style={labelStyle}>{FormLabels.gstin}
              <input style={inputStyle} disabled={!isAdmin} value={settings.gstin ?? ""}
                onChange={(e) => setSettings({ ...settings, gstin: e.target.value })} />
            </label>
            <label style={labelStyle}>{SettingsLabels.address}
              <input style={inputStyle} disabled={!isAdmin} value={settings.address ?? ""}
                onChange={(e) => setSettings({ ...settings, address: e.target.value })} />
            </label>
            <label style={labelStyle}>{FormLabels.phone}
              <input style={inputStyle} disabled={!isAdmin} value={settings.phone ?? ""}
                onChange={(e) => setSettings({ ...settings, phone: e.target.value })} />
            </label>
            <label style={labelStyle}>{SettingsLabels.email}
              <input style={inputStyle} type="email" disabled={!isAdmin}
                value={settings.email ?? ""}
                onChange={(e) => setSettings({ ...settings, email: e.target.value })} />
            </label>
            <label style={labelStyle}>{SettingsLabels.stateCode}
              <input style={inputStyle} required maxLength={2} disabled={!isAdmin}
                value={settings.state_code}
                onChange={(e) => setSettings({ ...settings, state_code: e.target.value })} />
            </label>
            <label style={labelStyle}>{SettingsLabels.demoMode}
              <select style={inputStyle} disabled={!isAdmin}
                value={settings.demo_mode ? "on" : "off"}
                onChange={(e) => setSettings({ ...settings, demo_mode: e.target.value === "on" })}>
                <option value="on">{SettingsLabels.active}</option>
                <option value="off">{SettingsLabels.inactive}</option>
              </select>
            </label>
            {isAdmin && (
              <button type="submit" style={primaryButtonStyle}>{SettingsLabels.saveProfile}</button>
            )}
          </form>
          <p className="hint">{SettingsLabels.demoHint}</p>
          {isAdmin && settings.demo_mode && (
            <button
              type="button" style={secondaryButtonStyle}
              onClick={() => {
                if (window.confirm(SettingsLabels.confirmReset)) {
                  void act(async () => {
                    const result = await resetDemoData();
                    toast.success(result.message);
                  });
                }
              }}
            >
              {SettingsLabels.resetDemo}
            </button>
          )}
          {!isAdmin && <p className="hint">{SettingsLabels.adminOnly}</p>}
        </section>
      )}

      {isAdmin && (
        <section style={sectionStyle}>
          <h2 style={headingStyle}>{SettingsLabels.users}</h2>
          <p className="hint">{SettingsLabels.usersHint}</p>
          <form
            style={formGridStyle}
            onSubmit={async (e) => {
              e.preventDefault();
              const ok = await act(() => createUser(newUser));
              if (ok) setNewUser({ email: "", full_name: "", password: "", role: "staff" });
            }}
          >
            <label style={labelStyle}>{SettingsLabels.fullName}
              <input style={inputStyle} required value={newUser.full_name}
                onChange={(e) => setNewUser({ ...newUser, full_name: e.target.value })} />
            </label>
            <label style={labelStyle}>{AuthLabels.email}
              <input style={inputStyle} type="email" required value={newUser.email}
                onChange={(e) => setNewUser({ ...newUser, email: e.target.value })} />
            </label>
            <label style={labelStyle}>{AuthLabels.password}
              <input style={inputStyle} type="password" required minLength={8}
                value={newUser.password}
                onChange={(e) => setNewUser({ ...newUser, password: e.target.value })} />
            </label>
            <label style={labelStyle}>{SettingsLabels.role}
              <select style={inputStyle} value={newUser.role}
                onChange={(e) => setNewUser({ ...newUser, role: e.target.value })}>
                {UserRoles.map((role) => (
                  <option key={role} value={role}>{roleLabel(role)}</option>
                ))}
              </select>
            </label>
            <button type="submit" style={primaryButtonStyle}>{SettingsLabels.addUser}</button>
          </form>
          <div className="card-list" style={{ marginTop: "var(--space-md)" }}>
            {users.map((user) => (
              <article key={user.id} className="list-card">
                <strong>
                  {user.full_name}{" "}
                  <span className="badge">{roleLabel(user.role)}</span>{" "}
                  <span className={`badge ${user.is_active ? "paid" : "unpaid"}`}>
                    {user.is_active ? SettingsLabels.active : SettingsLabels.inactive}
                  </span>
                </strong>
                <span>{user.email}</span>
                <div className="card-actions">
                  <select
                    style={inputStyle} aria-label={SettingsLabels.role} value={user.role}
                    onChange={(e) => void act(() => updateUser(user.id, { role: e.target.value }))}
                  >
                    {UserRoles.map((role) => (
                      <option key={role} value={role}>{roleLabel(role)}</option>
                    ))}
                  </select>
                  <button
                    type="button" style={secondaryButtonStyle}
                    onClick={() => void act(() =>
                      updateUser(user.id, { is_active: !user.is_active }))}
                  >
                    {user.is_active ? SettingsLabels.deactivate : SettingsLabels.reactivate}
                  </button>
                  <button
                    type="button" style={secondaryButtonStyle}
                    onClick={() => { setPasswordFor(passwordFor === user.id ? null : user.id); setNewPassword(""); }}
                  >
                    {SettingsLabels.resetPassword}
                  </button>
                </div>
                {passwordFor === user.id && (
                  <form
                    className="assistant-row"
                    onSubmit={async (e) => {
                      e.preventDefault();
                      const ok = await act(() => resetUserPassword(user.id, newPassword));
                      if (ok) setPasswordFor(null);
                    }}
                  >
                    <input
                      style={inputStyle} type="password" required minLength={8}
                      aria-label={SettingsLabels.newPassword}
                      placeholder={SettingsLabels.newPassword} value={newPassword}
                      onChange={(e) => setNewPassword(e.target.value)}
                    />
                    <button type="submit" style={primaryButtonStyle}>{ActionLabels.saveChanges}</button>
                  </form>
                )}
              </article>
            ))}
          </div>
        </section>
      )}

      {isAdmin && (
        <section style={sectionStyle}>
          <h2 style={headingStyle}>{SettingsLabels.auditLog}</h2>
          <p className="hint">{SettingsLabels.auditHint}</p>
          {audit.length === 0 && (
            <div className="empty-state">{SettingsLabels.noAudit}</div>
          )}
          <div className="card-list">
            {audit.map((row) => (
              <article key={row.id} className="list-card">
                <strong>{row.summary}</strong>
                <span>
                  <span className="badge">{row.action.replace(/_/g, " ")}</span>{" "}
                  {row.entity_type} · {row.user_email} ·{" "}
                  {new Date(row.created_at).toLocaleString("en-IN")}
                </span>
                {row.details && <span>{row.details}</span>}
              </article>
            ))}
          </div>
        </section>
      )}
    </>
  );
}
