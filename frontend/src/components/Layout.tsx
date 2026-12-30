import { useEffect, useId, useState } from "react";
import { NavLink, Outlet } from "react-router-dom";
import { useAuth } from "../auth/AuthContext";
import { RouteAnnouncer } from "./RouteAnnouncer";

const NAV_LINK_CLASS =
  "rounded-md px-3 py-2 text-primary-100 hover:bg-primary-800 hover:text-white aria-[current=page]:bg-white aria-[current=page]:font-semibold aria-[current=page]:text-primary-900";

export function Layout() {
  const { status, logout } = useAuth();
  const [menuOpen, setMenuOpen] = useState(false);
  const menuId = useId();

  useEffect(() => {
    function onKeyDown(event: KeyboardEvent) {
      if (event.key === "Escape") {
        setMenuOpen(false);
      }
    }
    document.addEventListener("keydown", onKeyDown);
    return () => document.removeEventListener("keydown", onKeyDown);
  }, []);

  function closeMenu() {
    setMenuOpen(false);
  }

  return (
    <div className="flex min-h-screen flex-col text-neutral-900">
      <a
        className="absolute left-3 top-[-3.5rem] z-50 rounded-md bg-primary-600 px-3 py-2 text-white focus:top-3 focus-visible:top-3"
        href="#icerik"
      >
        İçeriğe geç
      </a>
      <RouteAnnouncer />
      <header className="ust-bar bg-primary-950">
        <div className="mx-auto flex w-full max-w-5xl flex-wrap items-center justify-between gap-3 px-4 py-3">
          <p className="m-0 text-lg font-bold text-white">promptlab_TR</p>
          <button
            type="button"
            className="inline-flex min-h-11 items-center rounded-md border border-primary-200 px-3 py-2 text-white md:hidden"
            aria-expanded={menuOpen}
            aria-controls={menuId}
            onClick={() => setMenuOpen((open) => !open)}
          >
            {menuOpen ? "Menüyü kapat" : "Menüyü aç"}
          </button>
          <nav
            id={menuId}
            aria-label="Ana menü"
            className={`${menuOpen ? "flex" : "hidden"} w-full flex-col gap-2 md:flex md:w-auto md:flex-row md:items-center`}
          >
            <NavLink to="/" className={NAV_LINK_CLASS} onClick={closeMenu}>
              Ana sayfa
            </NavLink>
            <NavLink to="/kutuphane" className={NAV_LINK_CLASS} onClick={closeMenu}>
              Kütüphane
            </NavLink>
            {status === "authenticated" ? (
              <>
                <NavLink to="/moduller" className={NAV_LINK_CLASS} onClick={closeMenu}>
                  Modüller
                </NavLink>
                <NavLink to="/panom" className={NAV_LINK_CLASS} onClick={closeMenu}>
                  Panom
                </NavLink>
                <NavLink to="/me" className={NAV_LINK_CLASS} onClick={closeMenu}>
                  Profilim
                </NavLink>
                <button
                  type="button"
                  className="rounded-md px-3 py-2 text-left text-primary-100 underline hover:bg-primary-800"
                  onClick={() => {
                    closeMenu();
                    void logout();
                  }}
                >
                  Çıkış
                </button>
              </>
            ) : (
              <>
                <NavLink to="/giris" className={NAV_LINK_CLASS} onClick={closeMenu}>
                  Giriş
                </NavLink>
                <NavLink to="/kayit" className={NAV_LINK_CLASS} onClick={closeMenu}>
                  Kayıt
                </NavLink>
              </>
            )}
          </nav>
        </div>
      </header>
      <main id="icerik" className="mx-auto w-full max-w-3xl flex-1 px-4 py-8">
        <Outlet />
      </main>
      <footer className="border-t border-primary-200 bg-white">
        <div className="mx-auto w-full max-w-5xl px-4 py-4 text-sm text-neutral-700">
          <p className="m-0">
            promptlab_TR · Türkçe yapay zekâ okuryazarlığı eğitim platformu. Kişisel veriler KVKK
            kapsamında işlenir.
          </p>
        </div>
      </footer>
    </div>
  );
}
