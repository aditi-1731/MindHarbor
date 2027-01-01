import { useCallback, useEffect, useState, type ReactNode } from "react";
import {
  authApi,
  clearAccessToken,
  refreshAccessToken,
  setAccessToken,
  setAuthFailureHandler,
} from "../services/api";
import type { UserProfile } from "../types";
import { AuthContext } from "./contexts";

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<UserProfile | null>(null);
  const [isLoading, setIsLoading] = useState<boolean>(true);

  const refreshUser = useCallback(async () => {
    try {
      const res = await authApi.me();
      setUser(res.data);
    } catch {
      clearAccessToken();
      setUser(null);
    }
  }, []);

  useEffect(() => {
    setAuthFailureHandler(() => {
      clearAccessToken();
      setUser(null);
      if (window.location.pathname !== "/login") {
        window.location.replace("/login");
      }
    });
    return () => {
      setAuthFailureHandler(null);
    };
  }, []);

  useEffect(() => {
    let active = true;

    async function restoreSession() {
      try {
        await refreshAccessToken();
        const res = await authApi.me();
        if (active) setUser(res.data);
      } catch {
        clearAccessToken();
        if (active) setUser(null);
      } finally {
        if (active) setIsLoading(false);
      }
    }

    restoreSession();
    return () => {
      active = false;
    };
  }, []);

  const login = useCallback(async (email: string, password: string) => {
    const res = await authApi.login({ email, password });
    setAccessToken(res.data.access_token);
    const meRes = await authApi.me();
    setUser(meRes.data);
  }, []);

  const register = useCallback(
    async (email: string, password: string, fullName?: string) => {
      const res = await authApi.register({
        email,
        password,
        full_name: fullName || undefined,
      });
      setAccessToken(res.data.access_token);
      const meRes = await authApi.me();
      setUser(meRes.data);
    },
    []
  );

  const logout = useCallback(async () => {
    try {
      await authApi.logout();
    } catch {
      // Clear local auth state even if the network logout call fails.
    } finally {
      clearAccessToken();
      setUser(null);
    }
  }, []);

  return (
    <AuthContext.Provider
      value={{
        user,
        isLoading,
        isAuthenticated: Boolean(user),
        login,
        register,
        logout,
        refreshUser,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
}
