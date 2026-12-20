import { Link } from "react-router-dom";
import { useAuth } from "../auth/AuthContext";

export function HomePage() {
  const { status } = useAuth();

  return (
    <>
      <h1>promptlab_TR</h1>
      <p>Türkçe Yapay Zekâ Okuryazarlığı ve Prompt Eğitim Platformu</p>
      <p className="note">Proje geliştirme aşamasındadır.</p>
      {status === "authenticated" ? (
        <p>
          <Link to="/me">Profilime git</Link>
        </p>
      ) : (
        <p className="action-row">
          <Link to="/giris">Giriş yap</Link>
          <Link to="/kayit">Kayıt ol</Link>
        </p>
      )}
    </>
  );
}
