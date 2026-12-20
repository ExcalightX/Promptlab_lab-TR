import {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useMemo,
  useState,
  type ReactNode,
} from "react";
import { fetchCurrentUser, loginUser, logoutUser, registerUser, restoreSession } from "../api/auth";
import type { LoginPayload, RegisterPayload, UserPublic } from "../api/types";

type AuthStatus = "loading" | "authenticated" | "anonymous";

type AuthContextValue = {
  status: AuthStatus;
  user: UserPublic | null;
  login: (payload: LoginPayload) => Promise<void>;
  register: (payload: RegisterPayload) => Promise<void>;
  logout: () => Promise<void>;
  reloadUser: () => Promise<void>;
};

const AuthContext = createContext<AuthContextValue | null>(null);

export function AuthProvider({ children }: { children: ReactNode }) {
  const [status, setStatus] = useState<AuthStatus>("loading");
  const [user, setUser] = useState<UserPublic | null>(null);

  useEffect(() => {
    let cancelled = false;
    void (async () => {
      const restored = await restoreSession();
      if (cancelled) {
        return;
      }
      if (restored) {
        setUser(restored);
        setStatus("authenticated");
        return;
      }
      setUser(null);
      setStatus("anonymous");
    })();
    return () => {
      cancelled = true;
    };
  }, []);

  const login = useCallback(async (payload: LoginPayload) => {
    await loginUser(payload);
    const current = await fetchCurrentUser();
    setUser(current);
    setStatus("authenticated");
  }, []);

  const register = useCallback(async (payload: RegisterPayload) => {
    await registerUser(payload);
  }, []);

  const logout = useCallback(async () => {
    await logoutUser();
    setUser(null);
    setStatus("anonymous");
  }, []);

  const reloadUser = useCallback(async () => {
    const current = await fetchCurrentUser();
    setUser(current);
    setStatus("authenticated");
  }, []);

  const value = useMemo(
    () => ({ status, user, login, register, logout, reloadUser }),
    [status, user, login, register, logout, reloadUser],
  );

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth(): AuthContextValue {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error("useAuth yalnızca AuthProvider içinde kullanılabilir.");
  }
  return context;
}
