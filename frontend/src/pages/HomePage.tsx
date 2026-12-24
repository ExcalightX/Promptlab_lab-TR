import { Link, useLocation } from "react-router-dom";
import { useAuth } from "../auth/AuthContext";
import { usePageTitle } from "../hooks/usePageTitle";

export function HomePage() {
  const { status } = useAuth();
  const { state } = useLocation();
  usePageTitle("promptlab_TR");

  return (
    <>
      <h1 className="text-3xl text-primary-700">promptlab_TR</h1>
      {typeof state?.accountDeletion === "string" && (
        <p role="status">Hesap silme talebiniz kaydedildi. Planlanan işlem zamanı {state.accountDeletion}.</p>
      )}
      <p>Türkçe Yapay Zekâ Okuryazarlığı ve Prompt Eğitim Platformu</p>
      <p className="text-neutral-700">
        Kısa derslerle temel kavramları öğrenin, ilk prompt alıştırmanızı gönderip gerekçeli yapay
        zekâ geri bildirimi alın ve topluluk kütüphanesini keşfedin.
      </p>
      {status === "authenticated" ? (
        <p className="flex flex-wrap gap-4">
          <Link className="text-primary-700 underline" to="/moduller">
            Modüllere git
          </Link>
          <Link className="text-primary-700 underline" to="/panom">
            Panoma git
          </Link>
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
          <Link className="text-primary-700 underline" to="/kutuphane">
            Prompt kütüphanesini incele
          </Link>
        </p>
      )}
      <section aria-labelledby="ders-onizleme">
        <h2 id="ders-onizleme">Ders önizlemesi</h2>
        <p>Bir prompt yazarken görevi, bağlamı, kısıtları ve istediğiniz çıktı biçimini belirtin.</p>
        <blockquote className="border-l-4 border-primary-600 pl-4">
          Okul bilim kulübü için su tasarrufu hakkında bir duyuru yaz. Ortaokul öğrencilerine
          seslen, 60 kelimeyi geçme ve yanıtı bir başlık ile üç madde olarak ver.
        </blockquote>
      </section>
    </>
  );
}
