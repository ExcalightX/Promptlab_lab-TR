import type { ReactNode } from "react";
import { Navigate, useLocation } from "react-router-dom";
import { useAuth } from "../auth/AuthContext";
import { Alert } from "./ui/Alert";

export function ProtectedRoute({ children }: { children: ReactNode }) {
  const { status } = useAuth();
  const location = useLocation();

  if (status === "loading") {
    return <Alert tone="info">Oturum kontrol ediliyor…</Alert>;
  }

  if (status !== "authenticated") {
    return <Navigate to="/giris" replace state={{ from: location.pathname }} />;
  }

  return children;
}
