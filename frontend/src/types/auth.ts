export interface UserProfile {
  id: number;
  email: string;
  full_name: string | null;
  is_active: boolean;
  created_at: string;
}

export interface AuthTokenResponse {
  access_token: string;
  token_type: string;
  expires_in: number;
}

export interface LoginPayload {
  email: string;
  password: string;
}

export interface RegisterPayload {
  email: string;
  password: string;
  full_name?: string;
}

export interface HealthResponse {
  status: string;
  app: string;
  database: string;
  disclaimer: string;
}

export interface ApiErrorResponse {
  detail?: string;
}
