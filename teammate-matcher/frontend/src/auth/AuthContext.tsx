import { createContext, useCallback, useContext, useEffect, useMemo, useState, type ReactNode } from "react";
import { useQueryClient } from "@tanstack/react-query";
import { api } from "../api/endpoints";
import { clearToken, getToken, setToken } from "../api/client";
import type { LoginInput, SignupInput, User } from "../types";

type AuthContextValue = {
  user: User | null;
  loading: boolean;
  login: (data: LoginInput) => Promise<void>;
  signup: (data: SignupInput) => Promise<void>;
  guest: () => Promise<void>;
  logout: () => void;
  refreshUser: () => Promise<void>;
};

const AuthContext = createContext<AuthContextValue | null>(null);

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<User | null>(null);
  const [loading, setLoading] = useState(true);
  const queryClient = useQueryClient();

  useEffect(() => {
    const handleUnauthorized = () => {
      setUser(null);
      queryClient.clear();
    };
    window.addEventListener("tm:unauthorized", handleUnauthorized);
    return () => window.removeEventListener("tm:unauthorized", handleUnauthorized);
  }, [queryClient]);

  useEffect(() => {
    let cancelled = false;
    if (!getToken()) {
      setLoading(false);
      return;
    }

    api
      .me()
      .then((currentUser) => {
        if (!cancelled) {
          setUser(currentUser);
        }
      })
      .catch(() => {
        clearToken();
        if (!cancelled) {
          setUser(null);
        }
      })
      .finally(() => {
        if (!cancelled) {
          setLoading(false);
        }
      });

    return () => {
      cancelled = true;
    };
  }, []);

  const login = useCallback(async (data: LoginInput) => {
    const response = await api.login(data);
    setToken(response.access_token);
    setUser(response.user);
  }, []);

  const signup = useCallback(async (data: SignupInput) => {
    const response = await api.signup(data);
    setToken(response.access_token);
    setUser(response.user);
  }, []);

  const guest = useCallback(async () => {
    const response = await api.guest();
    setToken(response.access_token);
    setUser(response.user);
  }, []);

  const logout = useCallback(() => {
    clearToken();
    setUser(null);
    queryClient.clear();
  }, [queryClient]);

  const refreshUser = useCallback(async () => {
    const currentUser = await api.me();
    setUser(currentUser);
  }, []);

  const value = useMemo(
    () => ({ user, loading, login, signup, guest, logout, refreshUser }),
    [user, loading, login, signup, guest, logout, refreshUser],
  );

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth(): AuthContextValue {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error("useAuth must be used inside AuthProvider");
  }
  return context;
}
