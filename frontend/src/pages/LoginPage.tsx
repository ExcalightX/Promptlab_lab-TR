import { useState, type FormEvent } from "react";
import { Link, useLocation, useNavigate } from "react-router-dom";
import { ApiError, LOGIN_FAILED, userFacingMessage } from "../api/errors";
import { useAuth } from "../auth/AuthContext";
import { LiveError } from "../components/LiveError";
import { Alert } from "../components/ui/Alert";
import { Button } from "../components/ui/Button";
import { Input } from "../components/ui/Input";
import { usePageTitle } from "../hooks/usePageTitle";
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
  usePageTitle("Giriş");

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
        setFormError(userFacingMessage(error));
      }
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <>
      <h1 className="text-3xl text-primary-700">Giriş</h1>
      {state.registered ? (
        <Alert tone="success">Kayıt tamamlandı. Şimdi giriş yapabilirsiniz.</Alert>
      ) : null}
      <LiveError id="giris-hata" message={formError} />
      <form className="grid gap-4" onSubmit={(event) => void onSubmit(event)} noValidate>
        <Input
          id="giris-eposta"
          label="E-posta"
          name="eposta"
          type="email"
          autoComplete="username"
          value={eposta}
          onChange={(event) => {
            setEposta(event.target.value);
            clearErrors();
          }}
          error={fieldErrors.eposta}
          required
        />
        <Input
          id="giris-sifre"
          label="Şifre"
          name="sifre"
          type="password"
          autoComplete="current-password"
          value={sifre}
          onChange={(event) => {
            setSifre(event.target.value);
            clearErrors();
          }}
          error={fieldErrors.sifre}
          required
        />
        <Button type="submit" loading={submitting} disabled={submitting}>
          {submitting ? "Giriş yapılıyor…" : "Giriş yap"}
        </Button>
      </form>
      <p>
        <Link className="text-primary-700 underline" to="/sifre-sifirlama-istek">
          Şifremi unuttum
        </Link>
      </p>
      <p>
        Hesabınız yoksa{" "}
        <Link className="text-primary-700 underline" to="/kayit">
          kayıt olun
        </Link>
        .
      </p>
    </>
  );
}
