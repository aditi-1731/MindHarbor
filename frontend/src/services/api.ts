import axios, { AxiosError, type InternalAxiosRequestConfig } from "axios";
import type {
  AuthTokenResponse,
  HealthResponse,
  LoginPayload,
  RegisterPayload,
  UserProfile,
} from "../types";

const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL || "http://localhost:8000/api/v1";

/** Access token lives strictly in memory (never in localStorage or sessionStorage). */
let accessToken: string | null = null;

/** Single-flight promise so parallel 401s or StrictMode double mounts fire only one refresh. */
let refreshPromise: Promise<string> | null = null;

/** Optional callback registered by AuthContext to clear user state and redirect on failed refresh. */
let authFailureHandler: (() => void) | null = null;

const NO_REFRESH_PATHS = [
  "/auth/login",
  "/auth/register",
  "/auth/refresh",
  "/auth/logout",
];

interface RetriableRequestConfig extends InternalAxiosRequestConfig {
  _retry?: boolean;
}

export function getAccessToken(): string | null {
  return accessToken;
}

export function setAccessToken(token: string | null): void {
  accessToken = token;
}

export function clearAccessToken(): void {
  accessToken = null;
}

export function setAuthFailureHandler(handler: (() => void) | null): void {
  authFailureHandler = handler;
}

function isNoRefreshUrl(url?: string): boolean {
  if (!url) return false;
  return NO_REFRESH_PATHS.some((path) => url.includes(path));
}

export const api = axios.create({
  baseURL: API_BASE_URL,
  headers: { "Content-Type": "application/json" },
  timeout: 20000,
  withCredentials: true,
});

api.interceptors.request.use((config) => {
  if (accessToken) {
    config.headers.Authorization = `Bearer ${accessToken}`;
  }
  return config;
});

/**
 * Exchange the HttpOnly refresh cookie for a fresh in-memory access token.
 * Concurrent callers share the same in-flight promise (single-flight).
 */
export function refreshAccessToken(): Promise<string> {
  if (!refreshPromise) {
    refreshPromise = api
      .post<AuthTokenResponse>("/auth/refresh")
      .then((res) => {
        setAccessToken(res.data.access_token);
        return res.data.access_token;
      })
      .catch((err) => {
        clearAccessToken();
        throw err;
      })
      .finally(() => {
        refreshPromise = null;
      });
  }
  return refreshPromise;
}

api.interceptors.response.use(
  (response) => response,
  async (error: AxiosError) => {
    const status = error.response?.status;
    const originalRequest = error.config as RetriableRequestConfig | undefined;

    if (
      status !== 401 ||
      !originalRequest ||
      originalRequest._retry ||
      isNoRefreshUrl(originalRequest.url)
    ) {
      return Promise.reject(error);
    }

    originalRequest._retry = true;

    try {
      const newToken = await refreshAccessToken();
      originalRequest.headers.Authorization = `Bearer ${newToken}`;
      return api(originalRequest);
    } catch (refreshError) {
      clearAccessToken();
      authFailureHandler?.();
      return Promise.reject(refreshError);
    }
  }
);

export const authApi = {
  register: (data: RegisterPayload) =>
    api.post<AuthTokenResponse>("/auth/register", data),
  login: (data: LoginPayload) =>
    api.post<AuthTokenResponse>("/auth/login", data),
  refresh: refreshAccessToken,
  logout: () => api.post<void>("/auth/logout"),
  me: () => api.get<UserProfile>("/users/me"),
};

export const healthApi = {
  check: () => api.get<HealthResponse>("/health"),
};
