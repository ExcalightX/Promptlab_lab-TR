import { type FormEvent, startTransition, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { dashboardApi, formatUtcDate } from "../api/dashboard";
import { ApiError, userFacingMessage } from "../api/errors";
import { useAuth } from "../auth/AuthContext";
import { LiveError } from "../components/LiveError";
import { Button } from "../components/ui/Button";
import { usePageTitle } from "../hooks/usePageTitle";

const fieldClass = "rounded-md border border-neutral-600 px-3 py-2";
const maxYear = new Date().getUTCFullYear();

export function AccountRightsPage() {
  const { user, reloadUser, endSession } = useAuth();
  const navigate = useNavigate();
  const [notice, setNotice] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  usePageTitle("Verilerim ve hesabım");

  async function download() {
    setBusy(true);
    setError(null);
    setNotice("");
    try {
      const data = await dashboardApi.export();
      const url = URL.createObjectURL(new Blob([JSON.stringify(data, null, 2)], { type: "application/json" }));
      const link = document.createElement("a");
      link.href = url;
      link.download = "promptlab-verilerim.json";
      document.body.append(link);
      link.click();
      link.remove();
      setTimeout(() => URL.revokeObjectURL(url), 1000);
      setNotice("Veri indirme başlatıldı.");
    } catch (caught) {
      setError(userFacingMessage(caught));
    } finally {
      setBusy(false);
    }
  }

  async function correct(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const form = event.currentTarget;
    const values = new FormData(form);
    const year = String(values.get("dogum_yili") ?? "");
    setError(null);
    setNotice("");
    setBusy(true);
    try {
      await dashboardApi.updateAccount({
        ad_soyad: String(values.get("ad_soyad") ?? ""),
        eposta: String(values.get("eposta") ?? ""),
        dogum_yili: year ? Number(year) : null,
        mevcut_sifre: String(values.get("sifre") ?? ""),
        veli_onayi_beyani: values.has("veli_onayi"),
      });
      const password = form.elements.namedItem("sifre");
      if (password instanceof HTMLInputElement) password.value = "";
      await reloadUser();
      setNotice("Hesap bilgileriniz güncellendi.");
    } catch (caught) {
      setError(caught instanceof ApiError && caught.status === 403
        ? "Mevcut şifrenizi kontrol edin."
        : caught instanceof ApiError && caught.status === 409
          ? "Bu e-posta adresiyle hesap güncellenemedi."
          : userFacingMessage(caught));
    } finally {
      setBusy(false);
    }
  }

  async function remove(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const values = new FormData(event.currentTarget);
    if (!values.has("onay")) return;
    setError(null);
    setNotice("");
    setBusy(true);
    try {
      const result = await dashboardApi.deleteAccount(String(values.get("sifre") ?? ""));
      startTransition(() => {
        navigate("/", { replace: true, state: { accountDeletion: formatUtcDate(result.silme_zamani) } });
        endSession();
      });
    } catch (caught) {
      setError(caught instanceof ApiError && caught.status === 403
        ? "Mevcut şifrenizi kontrol edin." : userFacingMessage(caught));
    } finally {
      setBusy(false);
    }
  }

  return (
    <>
      <Link className="text-primary-700 underline" to="/me">Profilime dön</Link>
      <h1 className="text-3xl text-primary-700">Verilerim ve hesabım</h1>
      <LiveError message={error} />
      <p role="status">{notice}</p>
      <section className="my-6" aria-labelledby="veri-indir">
        <h2 id="veri-indir">Verilerimi indir</h2>
        <Button disabled={busy} onClick={() => void download()}>JSON dosyasını indir</Button>
      </section>
      {user && (
        <form className="my-6 grid gap-3" onSubmit={(event) => void correct(event)}>
          <h2>Hesap bilgilerini düzelt</h2>
          <label htmlFor="duzelt-ad">Ad soyad</label>
          <input id="duzelt-ad" name="ad_soyad" defaultValue={user.ad_soyad} className={fieldClass} required maxLength={100} />
          <label htmlFor="duzelt-eposta">E-posta</label>
          <input id="duzelt-eposta" name="eposta" type="email" defaultValue={user.eposta} className={fieldClass} required maxLength={150} />
          <label htmlFor="duzelt-yil">Doğum yılı</label>
          <input id="duzelt-yil" name="dogum_yili" type="number" min={1900} max={maxYear} defaultValue={user.dogum_yili ?? ""} className={fieldClass} />
          <label><input type="checkbox" name="veli_onayi" /> 18 yaşından küçüksem veli veya vasimin onayını aldım.</label>
          <label htmlFor="duzelt-sifre">Mevcut şifre</label>
          <input id="duzelt-sifre" name="sifre" type="password" autoComplete="current-password" className={fieldClass} required maxLength={128} />
          <Button type="submit" disabled={busy}>Bilgileri kaydet</Button>
        </form>
      )}
      <form className="my-6 grid gap-3 border-t border-neutral-600 pt-4" onSubmit={(event) => void remove(event)}>
        <h2>Hesabımı sil</h2>
        <p>Talep kaydedilince oturumunuz kapanır. Silme ve anonimleştirme 30 gün içinde işlenir.</p>
        <label htmlFor="sil-sifre">Silme işlemi için mevcut şifre</label>
        <input id="sil-sifre" name="sifre" type="password" autoComplete="current-password" className={fieldClass} required maxLength={128} />
        <label><input name="onay" type="checkbox" required /> Hesabımın ve verilerimin silinmesini istiyorum.</label>
        <Button type="submit" variant="danger" disabled={busy}>Silme talebi gönder</Button>
      </form>
    </>
  );
}
