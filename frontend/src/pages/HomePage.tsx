import { Link, useLocation } from "react-router-dom";
import { useAuth } from "../auth/AuthContext";
import { usePageTitle } from "../hooks/usePageTitle";

export function HomePage() {
  const { status } = useAuth();
  const { state } = useLocation();
  usePageTitle("promptlab_TR");

  return (
    <>
      <h1>promptlab_TR</h1>
      {typeof state?.accountDeletion === "string" && (
        <p role="status">Hesap silme talebiniz kaydedildi. Planlanan işlem zamanı {state.accountDeletion}.</p>
      )}
      <p className="text-xl font-semibold text-primary-800">Türkçe Yapay Zekâ Okuryazarlığı ve Prompt Eğitim Platformu</p>
      <p className="text-neutral-700">
        Kısa derslerle temel kavramları öğrenin, ilk prompt alıştırmanızı gönderip gerekçeli yapay
        zekâ geri bildirimi alın ve topluluk kütüphanesini keşfedin.
      </p>
      {status === "authenticated" ? (
        <p className="flex flex-wrap gap-3">
          <Link className="eylem eylem-ana" to="/moduller">
            Modüllere git
          </Link>
          <Link className="eylem" to="/panom">
            Panoma git
          </Link>
          <Link className="eylem" to="/me">
            Profilime git
          </Link>
        </p>
      ) : (
        <p className="flex flex-wrap gap-3">
          <Link className="eylem" to="/giris">
            Giriş yap
          </Link>
          <Link className="eylem eylem-ana" to="/kayit">
            Kayıt ol
          </Link>
          <Link className="eylem" to="/kutuphane">
            Prompt kütüphanesini incele
          </Link>
        </p>
      )}
      <section aria-labelledby="ders-onizleme">
        <h2 id="ders-onizleme">Ders önizlemesi</h2>
        <p>Bir prompt yazarken görevi, bağlamı, kısıtları ve istediğiniz çıktı biçimini belirtin.</p>
        <blockquote className="mb-4 rounded-lg bg-neutral-50 p-4 text-lg leading-loose">
          <span className="bg-primary-100 box-decoration-clone rounded-sm px-1 py-0.5">Okul bilim kulübü için su tasarrufu hakkında bir duyuru yaz.</span>{" "}
          <span className="bg-success-100 box-decoration-clone rounded-sm px-1 py-0.5">Ortaokul öğrencilerine seslen,</span>{" "}
          <span className="bg-warning-100 box-decoration-clone rounded-sm px-1 py-0.5">60 kelimeyi geçme</span>{" "}
          <span className="bg-danger-100 box-decoration-clone rounded-sm px-1 py-0.5">ve yanıtı bir başlık ile üç madde olarak ver.</span>{" "}
        </blockquote>
        <ul aria-label="Renk açıklaması" className="flex list-none flex-wrap gap-2 p-0 text-sm">
          <li className="bg-primary-100 rounded-sm px-2 py-1 font-semibold">Görev</li>
          <li className="bg-success-100 rounded-sm px-2 py-1 font-semibold">Bağlam</li>
          <li className="bg-warning-100 rounded-sm px-2 py-1 font-semibold">Kısıt</li>
          <li className="bg-danger-100 rounded-sm px-2 py-1 font-semibold">Biçim</li>
        </ul>
      </section>
    </>
  );
}
