import { useEffect, useState } from "react";
import { ApiError, GENERIC_ERROR } from "../api/errors";
import { useAuth } from "../auth/AuthContext";
import { LiveError } from "../components/LiveError";

export function ProfilePage() {
  const { user, reloadUser } = useAuth();
  const [error, setError] = useState<string | null>(null);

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
          setError(caught instanceof ApiError ? caught.message : GENERIC_ERROR);
        }
      }
    })();
    return () => {
      cancelled = true;
    };
  }, [reloadUser]);

  return (
    <>
      <h1>Profilim</h1>
      <LiveError id="profil-hata" message={error} />
      {user ? (
        <dl className="profile-list">
          <div>
            <dt>Ad soyad</dt>
            <dd>{user.ad_soyad}</dd>
          </div>
          <div>
            <dt>E-posta</dt>
            <dd>{user.eposta}</dd>
          </div>
          <div>
            <dt>Doğum yılı</dt>
            <dd>{user.dogum_yili ?? "Belirtilmedi"}</dd>
          </div>
          <div>
            <dt>Rol</dt>
            <dd>{user.rol}</dd>
          </div>
        </dl>
      ) : (
        <p className="status-text" role="status">
          Profil bilgileri yükleniyor…
        </p>
      )}
    </>
  );
}
