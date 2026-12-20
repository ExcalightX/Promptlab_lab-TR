import { useState, type FormEvent } from "react";
import { Link, useLocation, useNavigate } from "react-router-dom";
import { ApiError, GENERIC_ERROR, LOGIN_FAILED } from "../api/errors";
import { useAuth } from "../auth/AuthContext";
import { LiveError } from "../components/LiveError";
import { firstError, validateLogin, type FieldErrors } from "../validation/auth";

type LoginState = {
  registered?: boolean;
  from?: string;
};

export function LoginPage() {
  const { login } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();
  const state = (location.state ?? {}) as LoginState;

  const [eposta, setEposta] = useState("");
  const [sifre, setSifre] = useState("");
  const [fieldErrors, setFieldErrors] = useState<FieldErrors>({});
  const [formError, setFormError] = useState<string | null>(null);
  const [submitting, setSubmitting] = useState(false);

  function clearErrors() {
    setFieldErrors({});
    setFormError(null);
  }

  async function onSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const errors = validateLogin({ eposta, sifre });
    setFieldErrors(errors);
    const summary = firstError(errors);
    if (summary) {
      setFormError(summary);
      return;
    }

    setSubmitting(true);
    setFormError(null);
    try {
      await login({ eposta: eposta.trim(), sifre });
      navigate(state.from && state.from !== "/giris" ? state.from : "/me", { replace: true });
    } catch (error) {
      if (error instanceof ApiError && error.status === 401) {
        setFormError(LOGIN_FAILED);
      } else {
        setFormError(error instanceof ApiError ? error.message : GENERIC_ERROR);
      }
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <>
      <h1>Giriş</h1>
      {state.registered ? (
        <p className="success" role="status">
          Kayıt tamamlandı. Şimdi giriş yapabilirsiniz.
        </p>
      ) : null}
      <LiveError id="giris-hata" message={formError} />
      <form className="form" onSubmit={(event) => void onSubmit(event)} noValidate>
        <div className="field">
          <label htmlFor="giris-eposta">E-posta</label>
          <input
            id="giris-eposta"
            name="eposta"
            type="email"
            autoComplete="username"
            value={eposta}
            onChange={(event) => {
              setEposta(event.target.value);
              clearErrors();
            }}
            aria-invalid={Boolean(fieldErrors.eposta)}
            aria-describedby={fieldErrors.eposta ? "giris-eposta-hata" : undefined}
            required
          />
          {fieldErrors.eposta ? (
            <p id="giris-eposta-hata" className="field-error">
              {fieldErrors.eposta}
            </p>
          ) : null}
        </div>
        <div className="field">
          <label htmlFor="giris-sifre">Şifre</label>
          <input
            id="giris-sifre"
            name="sifre"
            type="password"
            autoComplete="current-password"
            value={sifre}
            onChange={(event) => {
              setSifre(event.target.value);
              clearErrors();
            }}
            aria-invalid={Boolean(fieldErrors.sifre)}
            aria-describedby={fieldErrors.sifre ? "giris-sifre-hata" : undefined}
            required
          />
          {fieldErrors.sifre ? (
            <p id="giris-sifre-hata" className="field-error">
              {fieldErrors.sifre}
            </p>
          ) : null}
        </div>
        <button type="submit" className="button" disabled={submitting}>
          {submitting ? "Giriş yapılıyor…" : "Giriş yap"}
        </button>
      </form>
      <p>
        <Link to="/sifre-sifirlama-istek">Şifremi unuttum</Link>
      </p>
      <p>
        Hesabınız yoksa <Link to="/kayit">kayıt olun</Link>.
      </p>
    </>
  );
}
