import { Link } from "react-router-dom";
import { useAuth } from "../auth/AuthContext";
import { usePageTitle } from "../hooks/usePageTitle";

export function HomePage() {
  const { status } = useAuth();
  usePageTitle("promptlab_TR");

  return (
    <>
      <h1 className="text-3xl text-primary-700">promptlab_TR</h1>
      <p>Türkçe Yapay Zekâ Okuryazarlığı ve Prompt Eğitim Platformu</p>
      <p className="text-neutral-700">Proje geliştirme aşamasındadır.</p>
      {status === "authenticated" ? (
        <p>
          <Link className="text-primary-700 underline" to="/me">
            Profilime git
          </Link>
        </p>
      ) : (
        <p className="flex flex-wrap gap-4">
          <Link className="text-primary-700 underline" to="/giris">
            Giriş yap
          </Link>
          <Link className="text-primary-700 underline" to="/kayit">
            Kayıt ol
          </Link>
        </p>
      )}
    </>
  );
}
