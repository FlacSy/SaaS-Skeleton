import { useCallback, useEffect, useState } from "react";
import { useAuth } from "../context/AuthContext";
import * as api from "../api";
import type {
  SubscriptionResponse,
  TrialStatusResponse,
} from "../types";
import "./DashboardPage.css";

export function DashboardPage() {
  const { user } = useAuth();
  const [subscription, setSubscription] = useState<SubscriptionResponse | null | undefined>(undefined);
  const [trial, setTrial] = useState<TrialStatusResponse | null>(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const load = useCallback(async () => {
    try {
      const [sub, tr] = await Promise.all([
        api.getSubscription(),
        api.getTrialStatus(),
      ]);
      setSubscription(sub ?? null);
      setTrial(tr);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Ошибка загрузки");
      setSubscription(null);
      setTrial(null);
    }
  }, []);

  useEffect(() => {
    load();
  }, [load]);

  async function handleStartTrial() {
    setError("");
    setLoading(true);
    try {
      await api.startTrial();
      await load();
    } catch (e) {
      setError(e instanceof Error ? e.message : "Ошибка");
    } finally {
      setLoading(false);
    }
  }

  async function handleCreateSubscription() {
    setError("");
    setLoading(true);
    try {
      await api.createSubscription("pro");
      await load();
    } catch (e) {
      setError(e instanceof Error ? e.message : "Ошибка");
    } finally {
      setLoading(false);
    }
  }

  if (!user) return null;

  return (
    <div className="dashboard">
      <section className="section about-section">
        <h2>О проекте</h2>
        <div className="about-card">
          <p className="about-lead">
            <strong>SaaS Skeleton</strong> — готовый production-ready бэкенд для мультитенантного SaaS-продукта на FastAPI.
          </p>
          <ul className="about-features">
            <li>🔐 <strong>Auth:</strong> JWT (access + refresh), bcrypt для паролей</li>
            <li>🏢 <strong>Multi-tenant:</strong> изоляция данных по tenant_id</li>
            <li>👑 <strong>Admin:</strong> CRUD tenants/users (только admin)</li>
            <li>💳 <strong>Billing:</strong> подписки, trial, Stripe/Mock</li>
            <li>📊 <strong>Monitoring:</strong> health, readiness, Prometheus metrics</li>
          </ul>
          <div className="about-links">
            <a href="/api/docs" target="_blank" rel="noopener noreferrer">Swagger UI</a>
            <span> • </span>
            <a href="/api/redoc" target="_blank" rel="noopener noreferrer">ReDoc</a>
          </div>
        </div>
      </section>

      <section className="section profile-section">
        <h2>Профиль</h2>
        <div className="profile-card">
          <div className="row">
            <span className="label">Email</span>
            <span>{user.email}</span>
          </div>
          <div className="row">
            <span className="label">Tenant ID</span>
            <span>{user.tenant_id}</span>
          </div>
          <div className="row">
            <span className="label">Роль</span>
            <span className="role-badge">{user.role}</span>
          </div>
        </div>
      </section>

      <section className="section">
        <h2>Биллинг</h2>
        {error && <p className="error">{error}</p>}
        <div className="billing-grid">
          <div className="card">
            <h3>Подписка</h3>
            {subscription === undefined ? (
              <p className="muted">Загрузка...</p>
            ) : subscription ? (
              <div className="sub-info">
                <p><strong>План:</strong> {subscription.plan}</p>
                <p><strong>Статус:</strong> {subscription.status}</p>
                {subscription.trial_ends_at && (
                  <p><strong>Trial до:</strong> {new Date(subscription.trial_ends_at).toLocaleDateString()}</p>
                )}
                {subscription.current_period_end && (
                  <p><strong>Период до:</strong> {new Date(subscription.current_period_end).toLocaleDateString()}</p>
                )}
              </div>
            ) : (
              <>
                <p className="muted">Подписка не оформлена</p>
                <button
                  onClick={handleCreateSubscription}
                  disabled={loading}
                  className="btn-primary"
                >
                  {loading ? "Оформление..." : "Оформить Pro"}
                </button>
              </>
            )}
          </div>
          <div className="card">
            <h3>Trial</h3>
            {trial ? (
              <div className="trial-info">
                <p><strong>В trial:</strong> {trial.in_trial ? "Да" : "Нет"}</p>
                {trial.trial_ends_at && (
                  <p><strong>До:</strong> {new Date(trial.trial_ends_at).toLocaleDateString()}</p>
                )}
                {trial.days_remaining != null && (
                  <p><strong>Осталось дней:</strong> {trial.days_remaining}</p>
                )}
                {!trial.in_trial && !subscription && (
                  <button
                    onClick={handleStartTrial}
                    disabled={loading}
                    className="btn-secondary"
                  >
                    {loading ? "..." : "Начать Trial (14 дней)"}
                  </button>
                )}
              </div>
            ) : (
              <p className="muted">Загрузка...</p>
            )}
          </div>
        </div>
      </section>
    </div>
  );
}
