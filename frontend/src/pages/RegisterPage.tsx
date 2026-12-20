import { useMemo, useState, type FormEvent } from "react";
import { Link, useNavigate } from "react-router-dom";
import { userFacingMessage } from "../api/errors";
import { useAuth } from "../auth/AuthContext";
import { KvkkNotice } from "../components/KvkkNotice";
import { LiveError } from "../components/LiveError";
import { Button } from "../components/ui/Button";
import { Checkbox } from "../components/ui/Checkbox";
import { Input } from "../components/ui/Input";
import { usePageTitle } from "../hooks/usePageTitle";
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
  usePageTitle("Kayıt");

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
      setFormError(userFacingMessage(error));
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <>
      <h1 className="text-3xl text-primary-700">Kayıt</h1>
      <KvkkNotice showGuardian={showGuardian} />
      <LiveError id="kayit-hata" message={formError} />
      <form className="grid gap-4" onSubmit={(event) => void onSubmit(event)} noValidate>
        <Input
          id="ad-soyad"
          label="Ad soyad"
          name="ad_soyad"
          type="text"
          autoComplete="name"
          value={adSoyad}
          onChange={(event) => {
            setAdSoyad(event.target.value);
            clearErrors();
          }}
          error={fieldErrors.adSoyad}
          required
        />
        <Input
          id="eposta"
          label="E-posta"
          name="eposta"
          type="email"
          autoComplete="email"
          value={eposta}
          onChange={(event) => {
            setEposta(event.target.value);
            clearErrors();
          }}
          error={fieldErrors.eposta}
          required
        />
        <Input
          id="sifre"
          label="Şifre"
          name="sifre"
          type="password"
          autoComplete="new-password"
          value={sifre}
          onChange={(event) => {
            setSifre(event.target.value);
            clearErrors();
          }}
          hint="En az 10 karakter kullanın."
          error={fieldErrors.sifre}
          required
          minLength={10}
        />
        <Input
          id="dogum-yili"
          label="Doğum yılı"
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
          error={fieldErrors.dogumYili}
          required
        />
        {showGuardian ? (
          <Checkbox
            id="veli-onayi"
            name="veli_onayi_beyani"
            label="Veli veya vasimin onayını aldığımı beyan ederim."
            checked={veliOnayi}
            onChange={(event) => {
              setVeliOnayi(event.target.checked);
              clearErrors();
            }}
            error={fieldErrors.veliOnayi}
            required
          />
        ) : null}
        <Checkbox
          id="kvkk-onayi"
          name="kvkk_onayi"
          label="Yukarıdaki açık rıza metnini okudum ve kabul ediyorum."
          checked={kvkkOnayi}
          onChange={(event) => {
            setKvkkOnayi(event.target.checked);
            clearErrors();
          }}
          error={fieldErrors.kvkkOnayi}
          required
        />
        <Button type="submit" loading={submitting} disabled={submitting}>
          {submitting ? "Kaydediliyor…" : "Kayıt ol"}
        </Button>
      </form>
      <p>
        Hesabınız varsa{" "}
        <Link className="text-primary-700 underline" to="/giris">
          giriş yapın
        </Link>
        .
      </p>
    </>
  );
}
