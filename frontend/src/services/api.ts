import axios from "axios";

const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL || "http://localhost:8000/api/v1";

export const api = axios.create({
  baseURL: API_BASE_URL,
  headers: { "Content-Type": "application/json" },
  timeout: 20000,
});

export const TOKEN_STORAGE_KEY = "mindharbor_access_token";

api.interceptors.request.use((config) => {
  const token = localStorage.getItem(TOKEN_STORAGE_KEY);
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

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
  user_id: number;
  email: string;
  full_name: string | null;
}

export interface HealthResponse {
  status: string;
  app: string;
  database: string;
  disclaimer: string;
}

export const authApi = {
  register: (data: { email: string; password: string; full_name?: string }) =>
    api.post<AuthTokenResponse>("/auth/register", data),
  login: (data: { email: string; password: string }) =>
    api.post<AuthTokenResponse>("/auth/login", data),
  me: () => api.get<UserProfile>("/auth/me"),
};

export const healthApi = {
  check: () => api.get<HealthResponse>("/health"),
};
