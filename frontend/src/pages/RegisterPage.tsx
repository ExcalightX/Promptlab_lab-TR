import { useMemo, useState, type FormEvent } from "react";
import { Link, useNavigate } from "react-router-dom";
import { ApiError, GENERIC_ERROR } from "../api/errors";
import { useAuth } from "../auth/AuthContext";
import { KvkkNotice } from "../components/KvkkNotice";
import { LiveError } from "../components/LiveError";
import {
  currentYear,
  firstError,
  isUnder18,
  validateRegister,
  type FieldErrors,
} from "../validation/auth";

export function RegisterPage() {
  const { register } = useAuth();
  const navigate = useNavigate();
  const year = currentYear();

  const [adSoyad, setAdSoyad] = useState("");
  const [eposta, setEposta] = useState("");
  const [sifre, setSifre] = useState("");
  const [dogumYili, setDogumYili] = useState("");
  const [kvkkOnayi, setKvkkOnayi] = useState(false);
  const [veliOnayi, setVeliOnayi] = useState(false);
  const [fieldErrors, setFieldErrors] = useState<FieldErrors>({});
  const [formError, setFormError] = useState<string | null>(null);
  const [submitting, setSubmitting] = useState(false);

  const showGuardian = useMemo(() => {
    const parsed = Number(dogumYili);
    return Number.isInteger(parsed) && isUnder18(parsed, year);
  }, [dogumYili, year]);

  function clearErrors() {
    setFieldErrors({});
    setFormError(null);
  }

  async function onSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const errors = validateRegister({
      adSoyad,
      eposta,
      sifre,
      dogumYili,
      kvkkOnayi,
      veliOnayi: showGuardian ? veliOnayi : false,
      year,
    });
    setFieldErrors(errors);
    const summary = firstError(errors);
    if (summary) {
      setFormError(summary);
      return;
    }

    setSubmitting(true);
    setFormError(null);
    try {
      await register({
        ad_soyad: adSoyad.trim(),
        eposta: eposta.trim(),
        sifre,
        dogum_yili: Number(dogumYili),
        kvkk_onayi: true,
        veli_onayi_beyani: showGuardian ? veliOnayi : false,
      });
      navigate("/giris", { replace: true, state: { registered: true } });
    } catch (error) {
      setFormError(error instanceof ApiError ? error.message : GENERIC_ERROR);
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <>
      <h1>Kayıt</h1>
      <KvkkNotice showGuardian={showGuardian} />
      <LiveError id="kayit-hata" message={formError} />
      <form className="form" onSubmit={(event) => void onSubmit(event)} noValidate>
        <div className="field">
          <label htmlFor="ad-soyad">Ad soyad</label>
          <input
            id="ad-soyad"
            name="ad_soyad"
            type="text"
            autoComplete="name"
            value={adSoyad}
            onChange={(event) => {
              setAdSoyad(event.target.value);
              clearErrors();
            }}
            aria-invalid={Boolean(fieldErrors.adSoyad)}
            aria-describedby={fieldErrors.adSoyad ? "ad-soyad-hata" : undefined}
            required
          />
          {fieldErrors.adSoyad ? (
            <p id="ad-soyad-hata" className="field-error">
              {fieldErrors.adSoyad}
            </p>
          ) : null}
        </div>
        <div className="field">
          <label htmlFor="eposta">E-posta</label>
          <input
            id="eposta"
            name="eposta"
            type="email"
            autoComplete="email"
            value={eposta}
            onChange={(event) => {
              setEposta(event.target.value);
              clearErrors();
            }}
            aria-invalid={Boolean(fieldErrors.eposta)}
            aria-describedby={fieldErrors.eposta ? "eposta-hata" : undefined}
            required
          />
          {fieldErrors.eposta ? (
            <p id="eposta-hata" className="field-error">
              {fieldErrors.eposta}
            </p>
          ) : null}
        </div>
        <div className="field">
          <label htmlFor="sifre">Şifre</label>
          <input
            id="sifre"
            name="sifre"
            type="password"
            autoComplete="new-password"
            value={sifre}
            onChange={(event) => {
              setSifre(event.target.value);
              clearErrors();
            }}
            aria-invalid={Boolean(fieldErrors.sifre)}
            aria-describedby={fieldErrors.sifre ? "sifre-hata sifre-yardim" : "sifre-yardim"}
            required
            minLength={10}
          />
          <p id="sifre-yardim" className="hint">
            En az 10 karakter kullanın.
          </p>
          {fieldErrors.sifre ? (
            <p id="sifre-hata" className="field-error">
              {fieldErrors.sifre}
            </p>
          ) : null}
        </div>
        <div className="field">
          <label htmlFor="dogum-yili">Doğum yılı</label>
          <input
            id="dogum-yili"
            name="dogum_yili"
            type="number"
            inputMode="numeric"
            min={1900}
            max={year}
            value={dogumYili}
            onChange={(event) => {
              setDogumYili(event.target.value);
              setVeliOnayi(false);
              clearErrors();
            }}
            aria-invalid={Boolean(fieldErrors.dogumYili)}
            aria-describedby={fieldErrors.dogumYili ? "dogum-yili-hata" : undefined}
            required
          />
          {fieldErrors.dogumYili ? (
            <p id="dogum-yili-hata" className="field-error">
              {fieldErrors.dogumYili}
            </p>
          ) : null}
        </div>
        {showGuardian ? (
          <div className="field field-check">
            <input
              id="veli-onayi"
              name="veli_onayi_beyani"
              type="checkbox"
              checked={veliOnayi}
              onChange={(event) => {
                setVeliOnayi(event.target.checked);
                clearErrors();
              }}
              aria-invalid={Boolean(fieldErrors.veliOnayi)}
              aria-describedby={fieldErrors.veliOnayi ? "veli-onayi-hata" : undefined}
              required
            />
            <label htmlFor="veli-onayi">Veli veya vasimin onayını aldığımı beyan ederim.</label>
            {fieldErrors.veliOnayi ? (
              <p id="veli-onayi-hata" className="field-error">
                {fieldErrors.veliOnayi}
              </p>
            ) : null}
          </div>
        ) : null}
        <div className="field field-check">
          <input
            id="kvkk-onayi"
            name="kvkk_onayi"
            type="checkbox"
            checked={kvkkOnayi}
            onChange={(event) => {
              setKvkkOnayi(event.target.checked);
              clearErrors();
            }}
            aria-invalid={Boolean(fieldErrors.kvkkOnayi)}
            aria-describedby={fieldErrors.kvkkOnayi ? "kvkk-onayi-hata" : undefined}
            required
          />
          <label htmlFor="kvkk-onayi">
            Yukarıdaki açık rıza metnini okudum ve kabul ediyorum.
          </label>
          {fieldErrors.kvkkOnayi ? (
            <p id="kvkk-onayi-hata" className="field-error">
              {fieldErrors.kvkkOnayi}
            </p>
          ) : null}
        </div>
        <button type="submit" className="button" disabled={submitting}>
          {submitting ? "Kaydediliyor…" : "Kayıt ol"}
        </button>
      </form>
      <p>
        Hesabınız varsa <Link to="/giris">giriş yapın</Link>.
      </p>
    </>
  );
}
