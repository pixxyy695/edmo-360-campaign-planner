import { createContext, useContext, useEffect, useMemo, useState } from "react";
import { Navigate, Outlet, useLocation } from "react-router-dom";
import api from "./api";

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const token = localStorage.getItem("edmo_token");
    if (!token) {
      setLoading(false);
      return;
    }
    api
      .get("/api/auth/me")
      .then((response) => setUser(response.data))
      .catch(() => {
        localStorage.removeItem("edmo_token");
        setUser(null);
      })
      .finally(() => setLoading(false));
  }, []);

  const value = useMemo(
    () => ({
      user,
      loading,
      async login(email, password) {
        const response = await api.post("/api/auth/login", { email, password });
        localStorage.setItem("edmo_token", response.data.access_token);
        setUser(response.data.user);
        return response.data.user;
      },
      logout() {
        localStorage.removeItem("edmo_token");
        setUser(null);
      },
    }),
    [user, loading]
  );

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth() {
  return useContext(AuthContext);
}

export function RequireAuth() {
  const { user, loading } = useAuth();
  const location = useLocation();
  if (loading) {
    return <FullScreenNote>Checking your session…</FullScreenNote>;
  }
  if (!user) {
    return <Navigate to="/login" replace state={{ from: location.pathname }} />;
  }
  return <Outlet />;
}

export function RequireMarketing() {
  const { user } = useAuth();
  if (user?.role !== "marketing") {
    return <Navigate to="/unavailable" replace />;
  }
  return <Outlet />;
}

function FullScreenNote({ children }) {
  return (
    <div className="grid min-h-screen place-items-center text-sm text-slate-500">{children}</div>
  );
}
