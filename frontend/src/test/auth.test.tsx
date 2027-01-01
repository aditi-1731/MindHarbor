import { AxiosError, AxiosHeaders, type AxiosAdapter, type InternalAxiosRequestConfig } from "axios";
import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MemoryRouter, Route, Routes, useLocation } from "react-router-dom";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import {
  api,
  clearAccessToken,
  getAccessToken,
  setAccessToken,
  setAuthFailureHandler,
} from "../services/api";
import { AuthProvider } from "../context/AuthContext";
import { AuthContext, type AuthContextValue } from "../context/contexts";
import { ToastProvider } from "../context/ToastContext";
import { GuestOnlyRoute, ProtectedRoute } from "../components/ProtectedRoute";
import LoginPage from "../pages/LoginPage";

function makeResponse(config: InternalAxiosRequestConfig, status: number, data: unknown) {
  return {
    data,
    status,
    statusText: String(status),
    headers: {},
    config,
  };
}

function makeHttpError(config: InternalAxiosRequestConfig, status: number, data: unknown) {
  return new AxiosError(
    `Request failed with status code ${status}`,
    "ERR_BAD_REQUEST",
    config,
    undefined,
    makeResponse(config, status, data)
  );
}

describe("api client single-flight refresh & failure handling", () => {
  const originalAdapter = api.defaults.adapter;

  beforeEach(() => {
    clearAccessToken();
    setAuthFailureHandler(null);
    localStorage.clear();
    sessionStorage.clear();
  });

  afterEach(() => {
    api.defaults.adapter = originalAdapter;
    clearAccessToken();
    setAuthFailureHandler(null);
  });

  it("fires exactly one POST /auth/refresh when two parallel requests get 401", async () => {
    let refreshCalls = 0;
    const retriedAuthHeaders: string[] = [];

    const mockAdapter: AxiosAdapter = async (config) => {
      const url = config.url ?? "";

      if (url.includes("/auth/refresh")) {
        refreshCalls += 1;
        await new Promise((resolve) => setTimeout(resolve, 25));
        return makeResponse(config, 200, {
          access_token: "fresh-access-token",
          token_type: "bearer",
          expires_in: 900,
        });
      }

      if (url.includes("/users/me") || url.includes("/chat/sessions")) {
        const auth = config.headers?.Authorization as string | undefined;
        if (auth === "Bearer fresh-access-token") {
          retriedAuthHeaders.push(auth);
          return makeResponse(config, 200, { ok: true, url });
        }
        throw makeHttpError(config, 401, { detail: "Token expired" });
      }

      return makeResponse(config, 404, { detail: "Not found" });
    };

    api.defaults.adapter = mockAdapter;
    setAccessToken("expired-token");

    const [res1, res2] = await Promise.all([
      api.get("/users/me"),
      api.get("/chat/sessions"),
    ]);

    expect(res1.status).toBe(200);
    expect(res2.status).toBe(200);
    expect(refreshCalls).toBe(1);
    expect(retriedAuthHeaders).toEqual([
      "Bearer fresh-access-token",
      "Bearer fresh-access-token",
    ]);
    expect(getAccessToken()).toBe("fresh-access-token");
    expect(localStorage.length).toBe(0);
    expect(sessionStorage.length).toBe(0);
  });

  it("does not trigger refresh for /auth/login, /auth/register, or /auth/refresh 401s", async () => {
    let refreshCalls = 0;

    api.defaults.adapter = async (config) => {
      if ((config.url ?? "").includes("/auth/refresh")) {
        refreshCalls += 1;
      }
      throw makeHttpError(config, 401, { detail: "Incorrect email or password." });
    };

    await expect(api.post("/auth/login", { email: "a@b.com", password: "wrong" })).rejects.toThrow();
    await expect(api.post("/auth/register", { email: "a@b.com", password: "Password123!" })).rejects.toThrow();
    expect(refreshCalls).toBe(0);
  });

  it("clears in-memory token and invokes authFailureHandler when refresh fails", async () => {
    const onAuthFailure = vi.fn();
    setAuthFailureHandler(onAuthFailure);
    setAccessToken("stale-token");

    api.defaults.adapter = async (config) => {
      throw makeHttpError(config, 401, { detail: "Unauthorized" });
    };

    await expect(api.get("/users/me")).rejects.toThrow();
    expect(getAccessToken()).toBeNull();
    expect(onAuthFailure).toHaveBeenCalledTimes(1);
  });
});

function LocationDisplay() {
  const location = useLocation();
  const from = (location.state as { from?: { pathname: string } } | null)?.from?.pathname;
  return (
    <div>
      <span>Login Screen</span>
      {from && <span>From: {from}</span>}
    </div>
  );
}

function renderWithAuthContext(initialEntries: string[], authValue: AuthContextValue) {
  return render(
    <AuthContext.Provider value={authValue}>
      <MemoryRouter initialEntries={initialEntries}>
        <Routes>
          <Route element={<GuestOnlyRoute />}>
            <Route path="/login" element={<LocationDisplay />} />
          </Route>
          <Route element={<ProtectedRoute />}>
            <Route path="/app" element={<div>Dashboard Home</div>} />
            <Route path="/app/chat" element={<div>Chat Page</div>} />
          </Route>
        </Routes>
      </MemoryRouter>
    </AuthContext.Provider>
  );
}

describe("ProtectedRoute and GuestOnlyRoute", () => {
  const baseAuth: AuthContextValue = {
    user: null,
    isLoading: false,
    isAuthenticated: false,
    login: vi.fn(),
    register: vi.fn(),
    logout: vi.fn(),
    refreshUser: vi.fn(),
  };

  it("redirects unauthenticated users to /login and preserves requested path", () => {
    renderWithAuthContext(["/app/chat"], { ...baseAuth, isAuthenticated: false, isLoading: false });
    expect(screen.getByText("Login Screen")).toBeInTheDocument();
    expect(screen.getByText("From: /app/chat")).toBeInTheDocument();
  });

  it("shows loading indicator while auth state is resolving", () => {
    renderWithAuthContext(["/app"], { ...baseAuth, isLoading: true });
    expect(screen.getByRole("status", { name: /checking session/i })).toBeInTheDocument();
    expect(screen.queryByText("Login Screen")).not.toBeInTheDocument();
  });

  it("redirects authenticated users visiting /login to the dashboard", () => {
    renderWithAuthContext(["/login"], {
      ...baseAuth,
      isAuthenticated: true,
      user: {
        id: 1,
        email: "alice@example.com",
        full_name: "Alice",
        is_active: true,
        created_at: new Date().toISOString(),
      },
    });
    expect(screen.getByText("Dashboard Home")).toBeInTheDocument();
  });
});

describe("LoginPage token storage", () => {
  const originalAdapter = api.defaults.adapter;

  beforeEach(() => {
    clearAccessToken();
    localStorage.clear();
    sessionStorage.clear();
  });

  afterEach(() => {
    api.defaults.adapter = originalAdapter;
    clearAccessToken();
  });

  it("keeps the access token in memory only and writes nothing to localStorage or sessionStorage", async () => {
    const user = userEvent.setup();

    api.defaults.adapter = async (config) => {
      const url = config.url ?? "";
      if (url.includes("/auth/refresh")) {
        throw makeHttpError(config, 401, { detail: "Refresh token missing." });
      }
      if (url.includes("/auth/login")) {
        return makeResponse(config, 200, {
          access_token: "memory-only-token",
          token_type: "bearer",
          expires_in: 900,
        });
      }
      if (url.includes("/users/me")) {
        const headers = AxiosHeaders.from(config.headers);
        expect(headers.get("Authorization")).toBe("Bearer memory-only-token");
        return makeResponse(config, 200, {
          id: 42,
          email: "alice@example.com",
          full_name: "Alice",
          is_active: true,
          created_at: "2027-01-01T00:00:00Z",
        });
      }
      return makeResponse(config, 404, { detail: "Not found" });
    };

    render(
      <ToastProvider>
        <AuthProvider>
          <MemoryRouter initialEntries={["/login"]}>
            <Routes>
              <Route element={<GuestOnlyRoute />}>
                <Route path="/login" element={<LoginPage />} />
              </Route>
              <Route element={<ProtectedRoute />}>
                <Route path="/app" element={<div>Authenticated Dashboard</div>} />
              </Route>
            </Routes>
          </MemoryRouter>
        </AuthProvider>
      </ToastProvider>
    );

    const emailInput = await screen.findByLabelText(/email address/i);
    const passwordInput = screen.getByLabelText(/^password$/i);
    const submitBtn = screen.getByRole("button", { name: /sign in/i });

    await user.type(emailInput, "alice@example.com");
    await user.type(passwordInput, "StrongPassword123!");
    await user.click(submitBtn);

    await waitFor(() => {
      expect(screen.getByText("Authenticated Dashboard")).toBeInTheDocument();
    });

    expect(getAccessToken()).toBe("memory-only-token");
    expect(localStorage.length).toBe(0);
    expect(sessionStorage.length).toBe(0);
  });
});
