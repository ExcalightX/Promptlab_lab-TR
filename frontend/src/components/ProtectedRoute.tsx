import type { ReactNode } from "react";
import { Navigate, useLocation } from "react-router-dom";
import { useAuth } from "../auth/AuthContext";

export function ProtectedRoute({ children }: { children: ReactNode }) {
  const { status } = useAuth();
  const location = useLocation();

  if (status === "loading") {
    return (
      <p className="status-text" role="status">
        Oturum kontrol ediliyor…
      </p>
    );
  }

  if (status !== "authenticated") {
    return <Navigate to="/giris" replace state={{ from: location.pathname }} />;
  }

  return children;
}
