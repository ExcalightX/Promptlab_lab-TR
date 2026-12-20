import { NavLink, Outlet } from "react-router-dom";
import { useAuth } from "../auth/AuthContext";

export function Layout() {
  const { status, logout } = useAuth();

  return (
    <div className="app-shell">
      <a className="skip-link" href="#icerik">
        İçeriğe geç
      </a>
      <header className="site-header">
        <p className="brand">promptlab_TR</p>
        <nav className="site-nav" aria-label="Ana menü">
          <NavLink to="/">Ana sayfa</NavLink>
          {status === "authenticated" ? (
            <>
              <NavLink to="/me">Profilim</NavLink>
              <button type="button" className="link-button" onClick={() => void logout()}>
                Çıkış
              </button>
            </>
          ) : (
            <>
              <NavLink to="/giris">Giriş</NavLink>
              <NavLink to="/kayit">Kayıt</NavLink>
            </>
          )}
        </nav>
      </header>
      <main id="icerik" className="page">
        <Outlet />
      </main>
    </div>
  );
}
