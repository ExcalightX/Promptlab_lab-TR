import { Link } from "react-router-dom";
import { useAuth } from "../auth/AuthContext";
import { usePageTitle } from "../hooks/usePageTitle";

export function NotFoundPage() {
  const { status } = useAuth();
  usePageTitle("Sayfa bulunamadı");

  return (
    <>
      <h1 className="text-3xl text-primary-700">Sayfa bulunamadı</h1>
      <p>
        Aradığınız adres taşınmış, silinmiş veya hatalı yazılmış olabilir. Aşağıdaki bağlantılardan
        kaldığınız yere dönebilirsiniz.
      </p>
      <p className="flex flex-wrap gap-4">
        <Link className="text-primary-700 underline" to="/">
          Ana sayfaya dön
        </Link>
        <Link className="text-primary-700 underline" to="/kutuphane">
          Prompt kütüphanesi
        </Link>
        {status === "authenticated" ? (
          <Link className="text-primary-700 underline" to="/moduller">
            Modüllere git
          </Link>
        ) : (
          <Link className="text-primary-700 underline" to="/giris">
            Giriş yap
          </Link>
        )}
      </p>
    </>
  );
}
