import { createContext, useContext, useState, useCallback } from "react";
import { api, getToken, setToken, clearToken } from "../api/client";

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(() => {
    const email = localStorage.getItem("job_tracker_email");
    return getToken() && email ? { email } : null;
  });

  const login = useCallback(async (email, password) => {
    const data = await api.login(email, password);
    setToken(data.access_token);
    localStorage.setItem("job_tracker_email", data.email);
    setUser({ email: data.email });
  }, []);

  const register = useCallback(async (email, password) => {
    const data = await api.register(email, password);
    setToken(data.access_token);
    localStorage.setItem("job_tracker_email", data.email);
    setUser({ email: data.email });
  }, []);

  const logout = useCallback(() => {
    clearToken();
    localStorage.removeItem("job_tracker_email");
    setUser(null);
  }, []);

  return (
    <AuthContext.Provider value={{ user, login, register, logout }}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error("useAuth must be used within AuthProvider");
  return ctx;
}
