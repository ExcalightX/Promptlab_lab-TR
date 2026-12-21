import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { userFacingMessage } from "../api/errors";
import { useAuth } from "../auth/AuthContext";
import { LiveError } from "../components/LiveError";
import { Alert } from "../components/ui/Alert";
import { usePageTitle } from "../hooks/usePageTitle";

export function ProfilePage() {
  const { user, reloadUser } = useAuth();
  const [error, setError] = useState<string | null>(null);
  usePageTitle("Profilim");

  useEffect(() => {
    let cancelled = false;
    void (async () => {
      try {
        await reloadUser();
        if (!cancelled) {
          setError(null);
        }
      } catch (caught) {
        if (!cancelled) {
          setError(userFacingMessage(caught));
        }
      }
    })();
    return () => {
      cancelled = true;
    };
  }, [reloadUser]);

  return (
    <>
      <h1 className="text-3xl text-primary-700">Profilim</h1>
      <Link className="text-primary-700 underline" to="/me/veriler">Verilerim ve hesabım</Link>
      <LiveError id="profil-hata" message={error} />
      {user ? (
        <dl className="grid gap-3">
          <div className="grid gap-0.5">
            <dt className="font-bold">Ad soyad</dt>
            <dd className="m-0">{user.ad_soyad}</dd>
          </div>
          <div className="grid gap-0.5">
            <dt className="font-bold">E-posta</dt>
            <dd className="m-0">{user.eposta}</dd>
          </div>
          <div className="grid gap-0.5">
            <dt className="font-bold">Doğum yılı</dt>
            <dd className="m-0">{user.dogum_yili ?? "Belirtilmedi"}</dd>
          </div>
          <div className="grid gap-0.5">
            <dt className="font-bold">Rol</dt>
            <dd className="m-0">{user.rol}</dd>
          </div>
        </dl>
      ) : (
        <Alert tone="info">Profil bilgileri yükleniyor…</Alert>
      )}
    </>
  );
}
