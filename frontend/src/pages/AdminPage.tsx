import { useCallback, useEffect, useState } from "react";
import * as api from "../api";
import type { AdminStats, TenantResponse, UserResponse } from "../types";
import "./AdminPage.css";

export function AdminPage() {
  const [stats, setStats] = useState<AdminStats | null>(null);
  const [tenants, setTenants] = useState<TenantResponse[]>([]);
  const [users, setUsers] = useState<UserResponse[]>([]);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);
  const [tab, setTab] = useState<"stats" | "tenants" | "users">("stats");

  const [newTenantName, setNewTenantName] = useState("");
  const [newTenantSlug, setNewTenantSlug] = useState("");
  const [newUserEmail, setNewUserEmail] = useState("");
  const [newUserPassword, setNewUserPassword] = useState("");
  const [newUserTenantId, setNewUserTenantId] = useState("");
  const [newUserRole, setNewUserRole] = useState<"user" | "admin">("user");

  const load = useCallback(async () => {
    setError("");
    try {
      const [s, t, u] = await Promise.all([
        api.getAdminStats(),
        api.listTenants(),
        api.listUsers(),
      ]);
      setStats(s);
      setTenants(t);
      setUsers(u);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Ошибка загрузки");
    }
  }, []);

  useEffect(() => {
    load();
  }, [load]);

  async function handleCreateTenant(e: React.FormEvent) {
    e.preventDefault();
    if (!newTenantName.trim() || !newTenantSlug.trim()) return;
    setLoading(true);
    setError("");
    try {
      await api.createTenant(newTenantName.trim(), newTenantSlug.trim());
      setNewTenantName("");
      setNewTenantSlug("");
      await load();
    } catch (e) {
      setError(e instanceof Error ? e.message : "Ошибка");
    } finally {
      setLoading(false);
    }
  }

  async function handleCreateUser(e: React.FormEvent) {
    e.preventDefault();
    const tid = parseInt(newUserTenantId, 10);
    if (!newUserEmail.trim() || !newUserPassword || isNaN(tid)) return;
    setLoading(true);
    setError("");
    try {
      await api.createUser(
        newUserEmail.trim(),
        newUserPassword,
        tid,
        newUserRole
      );
      setNewUserEmail("");
      setNewUserPassword("");
      setNewUserTenantId("");
      await load();
    } catch (e) {
      setError(e instanceof Error ? e.message : "Ошибка");
    } finally {
      setLoading(false);
    }
  }

  if (!stats && !error) {
    return (
      <div className="admin-page">
        <p className="loading">Загрузка...</p>
      </div>
    );
  }

  return (
    <div className="admin-page">
      <div className="admin-tabs">
        <button
          className={tab === "stats" ? "active" : ""}
          onClick={() => setTab("stats")}
        >
          Статистика
        </button>
        <button
          className={tab === "tenants" ? "active" : ""}
          onClick={() => setTab("tenants")}
        >
          Tenants
        </button>
        <button
          className={tab === "users" ? "active" : ""}
          onClick={() => setTab("users")}
        >
          Пользователи
        </button>
      </div>

      {error && <p className="error">{error}</p>}

      {tab === "stats" && stats && (
        <div className="stats-grid">
          <div className="stat-card">
            <span className="stat-value">{stats.tenants}</span>
            <span className="stat-label">Tenants</span>
          </div>
          <div className="stat-card">
            <span className="stat-value">{stats.users}</span>
            <span className="stat-label">Пользователей</span>
          </div>
        </div>
      )}

      {tab === "tenants" && (
        <div className="admin-section">
          <h3>Создать tenant</h3>
          <form onSubmit={handleCreateTenant} className="form-inline">
            <input
              placeholder="Название"
              value={newTenantName}
              onChange={(e) => setNewTenantName(e.target.value)}
              required
            />
            <input
              placeholder="Slug"
              value={newTenantSlug}
              onChange={(e) => setNewTenantSlug(e.target.value)}
              required
            />
            <button type="submit" disabled={loading}>
              Создать
            </button>
          </form>
          <h3>Список tenants</h3>
          <div className="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>ID</th>
                  <th>Название</th>
                  <th>Slug</th>
                </tr>
              </thead>
              <tbody>
                {tenants.map((t) => (
                  <tr key={t.id}>
                    <td>{t.id}</td>
                    <td>{t.name}</td>
                    <td>{t.slug}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {tab === "users" && (
        <div className="admin-section">
          <h3>Создать пользователя</h3>
          <form onSubmit={handleCreateUser} className="form-inline form-stack">
            <input
              type="email"
              placeholder="Email"
              value={newUserEmail}
              onChange={(e) => setNewUserEmail(e.target.value)}
              required
            />
            <input
              type="password"
              placeholder="Пароль"
              value={newUserPassword}
              onChange={(e) => setNewUserPassword(e.target.value)}
              required
            />
            <input
              type="number"
              placeholder="Tenant ID"
              value={newUserTenantId}
              onChange={(e) => setNewUserTenantId(e.target.value)}
              required
            />
            <select
              value={newUserRole}
              onChange={(e) => setNewUserRole(e.target.value as "user" | "admin")}
            >
              <option value="user">user</option>
              <option value="admin">admin</option>
            </select>
            <button type="submit" disabled={loading}>
              Создать
            </button>
          </form>
          <h3>Список пользователей</h3>
          <div className="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>ID</th>
                  <th>Email</th>
                  <th>Tenant ID</th>
                  <th>Роль</th>
                </tr>
              </thead>
              <tbody>
                {users.map((u) => (
                  <tr key={u.id}>
                    <td>{u.id}</td>
                    <td>{u.email}</td>
                    <td>{u.tenant_id}</td>
                    <td>{u.role}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </div>
  );
}
