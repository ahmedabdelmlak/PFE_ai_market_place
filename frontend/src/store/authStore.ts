import { create } from "zustand";
import { User } from "@/types";
import api from "@/lib/api";

interface AuthState {
  user: User | null;
  token: string | null;
  refreshToken: string | null;
  isLoading: boolean;
  error: string | null;
  login: (email: string, password: string) => Promise<void>;
  register: (email: string, password: string, full_name?: string, role?: string) => Promise<void>;
  logout: () => void;
  loadFromStorage: () => void;
  setUser: (user: User) => void;
  setTokens: (access: string, refresh: string) => void;
}

export const useAuthStore = create<AuthState>((set) => ({
  user: null,
  token: null,
  refreshToken: null,
  isLoading: false,
  error: null,

  loadFromStorage: () => {
    if (typeof window === "undefined") return;
    const token = localStorage.getItem("access_token");
    const refresh = localStorage.getItem("refresh_token");
    const user = localStorage.getItem("user");
    if (token && user) {
      try {
        set({ token, refreshToken: refresh, user: JSON.parse(user) });
      } catch {
        /* ignore */
      }
    }
  },

  login: async (email, password) => {
    set({ isLoading: true, error: null });
    try {
      const { data } = await api.post("/auth/login", { email, password });
      localStorage.setItem("access_token", data.access_token);
      localStorage.setItem("refresh_token", data.refresh_token);
      localStorage.setItem("user", JSON.stringify(data.user));
      set({
        user: data.user,
        token: data.access_token,
        refreshToken: data.refresh_token,
        isLoading: false,
      });
    } catch (err: any) {
      const msg = err.response?.data?.detail || "Login failed";
      set({ error: msg, isLoading: false });
      throw new Error(msg);
    }
  },

  register: async (email, password, full_name, role) => {
    set({ isLoading: true, error: null });
    try {
      await api.post("/auth/register", { email, password, full_name, role: role || "user" });
      set({ isLoading: false });
    } catch (err: any) {
      const msg = err.response?.data?.detail || "Registration failed";
      set({ error: msg, isLoading: false });
      throw new Error(msg);
    }
  },

  logout: () => {
    localStorage.removeItem("access_token");
    localStorage.removeItem("refresh_token");
    localStorage.removeItem("user");
    set({ user: null, token: null, refreshToken: null });
  },

  setUser: (user: User) => {
    localStorage.setItem("user", JSON.stringify(user));
    set({ user });
  },

  setTokens: (access: string, refresh: string) => {
    localStorage.setItem("access_token", access);
    localStorage.setItem("refresh_token", refresh);
    set({ token: access, refreshToken: refresh });
  },
}));
