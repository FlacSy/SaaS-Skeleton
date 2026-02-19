import type {
  AdminStats,
  SubscriptionResponse,
  TenantResponse,
  TokenResponse,
  TrialStatusResponse,
  UserResponse,
} from "./types";

const API_BASE = `${import.meta.env.VITE_API_BASE_URL || ""}/api/v1`;

function getAccessToken(): string | null {
  return localStorage.getItem("access_token");
}

function getRefreshToken(): string | null {
  return localStorage.getItem("refresh_token");
}

function setTokens(access: string, refresh: string): void {
  localStorage.setItem("access_token", access);
  localStorage.setItem("refresh_token", refresh);
}

function clearTokens(): void {
  localStorage.removeItem("access_token");
  localStorage.removeItem("refresh_token");
}

async function fetchWithAuth(
  url: string,
  options: RequestInit = {}
): Promise<Response> {
  const token = getAccessToken();
  const headers: HeadersInit = {
    "Content-Type": "application/json",
    ...options.headers,
  };
  if (token) {
    (headers as Record<string, string>)["Authorization"] = `Bearer ${token}`;
  }

  let res = await fetch(`${API_BASE}${url}`, { ...options, headers });

  if (res.status === 401 && getRefreshToken()) {
    const refreshed = await refreshTokens();
    if (refreshed) {
      const newToken = getAccessToken();
      (headers as Record<string, string>)["Authorization"] = `Bearer ${newToken}`;
      res = await fetch(`${API_BASE}${url}`, { ...options, headers });
    }
  }

  return res;
}

async function refreshTokens(): Promise<boolean> {
  const refresh = getRefreshToken();
  if (!refresh) return false;

  const res = await fetch(`${API_BASE}/auth/refresh`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ refresh_token: refresh }),
  });

  if (!res.ok) {
    clearTokens();
    return false;
  }

  const data: TokenResponse = await res.json();
  setTokens(data.access_token, data.refresh_token);
  return true;
}

// Auth
export async function login(
  email: string,
  password: string
): Promise<TokenResponse> {
  const res = await fetch(`${API_BASE}/auth/login`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ email, password }),
  });

  if (!res.ok) {
    const err = await res.json().catch(() => ({}));
    throw new Error(err.detail || "Ошибка входа");
  }

  return res.json();
}

// User
export async function getMe(): Promise<UserResponse> {
  const res = await fetchWithAuth("/auth/me");
  if (!res.ok) {
    if (res.status === 401) {
      clearTokens();
      throw new Error("Сессия истекла");
    }
    throw new Error("Ошибка загрузки профиля");
  }
  return res.json();
}

// Billing
export async function getSubscription(): Promise<SubscriptionResponse | null> {
  const res = await fetchWithAuth("/billing/subscription");
  if (!res.ok) throw new Error("Ошибка загрузки подписки");
  const data = await res.json();
  return data ?? null;
}

export async function createSubscription(
  plan: string = "pro"
): Promise<SubscriptionResponse> {
  const res = await fetchWithAuth("/billing/subscription", {
    method: "POST",
    body: JSON.stringify({ plan }),
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({}));
    throw new Error(err.detail || "Ошибка создания подписки");
  }
  return res.json();
}

export async function getTrialStatus(): Promise<TrialStatusResponse> {
  const res = await fetchWithAuth("/billing/trial");
  if (!res.ok) throw new Error("Ошибка загрузки trial");
  return res.json();
}

export async function startTrial(): Promise<{ success: boolean; message: string }> {
  const res = await fetchWithAuth("/billing/trial/start", {
    method: "POST",
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({}));
    throw new Error(err.detail || "Ошибка запуска trial");
  }
  return res.json();
}

// Admin
export async function getAdminStats(): Promise<AdminStats> {
  const res = await fetchWithAuth("/admin/stats");
  if (!res.ok) throw new Error("Доступ запрещён");
  return res.json();
}

export async function listTenants(
  skip = 0,
  limit = 100
): Promise<TenantResponse[]> {
  const res = await fetchWithAuth(
    `/admin/tenants?skip=${skip}&limit=${limit}`
  );
  if (!res.ok) throw new Error("Ошибка загрузки tenants");
  return res.json();
}

export async function createTenant(
  name: string,
  slug: string
): Promise<TenantResponse> {
  const res = await fetchWithAuth("/admin/tenants", {
    method: "POST",
    body: JSON.stringify({ name, slug }),
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({}));
    throw new Error(err.detail || "Ошибка создания tenant");
  }
  return res.json();
}

export async function listUsers(
  skip = 0,
  limit = 100,
  tenantId?: number
): Promise<UserResponse[]> {
  let url = `/admin/users?skip=${skip}&limit=${limit}`;
  if (tenantId != null) url += `&tenant_id=${tenantId}`;
  const res = await fetchWithAuth(url);
  if (!res.ok) throw new Error("Ошибка загрузки пользователей");
  return res.json();
}

export async function createUser(
  email: string,
  password: string,
  tenantId: number,
  role: string = "user"
): Promise<UserResponse> {
  const res = await fetchWithAuth("/admin/users", {
    method: "POST",
    body: JSON.stringify({
      email,
      password,
      tenant_id: tenantId,
      role,
    }),
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({}));
    throw new Error(err.detail || "Ошибка создания пользователя");
  }
  return res.json();
}

export { getAccessToken, getRefreshToken, setTokens, clearTokens };
