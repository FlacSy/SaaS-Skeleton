export interface TokenResponse {
  access_token: string;
  refresh_token: string;
  token_type: string;
}

export interface UserResponse {
  id: number;
  email: string;
  tenant_id: number;
  role: string;
}

export interface SubscriptionResponse {
  id: number;
  tenant_id: number;
  plan: string;
  status: string;
  trial_ends_at: string | null;
  current_period_end: string | null;
}

export interface TrialStatusResponse {
  in_trial: boolean;
  trial_ends_at: string | null;
  days_remaining: number | null;
}

export interface TenantResponse {
  id: number;
  name: string;
  slug: string;
}

export interface AdminStats {
  tenants: number;
  users: number;
}
