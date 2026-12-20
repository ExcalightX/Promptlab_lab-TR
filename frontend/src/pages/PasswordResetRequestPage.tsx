import { useState, type FormEvent } from "react";
import { Link } from "react-router-dom";
import { requestPasswordReset } from "../api/auth";
import { ApiError, GENERIC_ERROR, RESET_ACCEPTED } from "../api/errors";
import { LiveError } from "../components/LiveError";
import { firstError, validateResetRequest, type FieldErrors } from "../validation/auth";

export function PasswordResetRequestPage() {
  const [eposta, setEposta] = useState("");
  const [fieldErrors, setFieldErrors] = useState<FieldErrors>({});
  const [formError, setFormError] = useState<string | null>(null);
  const [success, setSuccess] = useState<string | null>(null);
  const [submitting, setSubmitting] = useState(false);

  async function onSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const errors = validateResetRequest(eposta);
    setFieldErrors(errors);
    const summary = firstError(errors);
    if (summary) {
      setFormError(summary);
      setSuccess(null);
      return;
    }

    setSubmitting(true);
    setFormError(null);
    try {
      await requestPasswordReset(eposta.trim());
      setSuccess(RESET_ACCEPTED);
    } catch (error) {
      setSuccess(null);
      setFormError(error instanceof ApiError ? error.message : GENERIC_ERROR);
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <>
      <h1>Şifre sıfırlama</h1>
      <p>Kayıtlı e-posta adresinizi yazın. Hesap varsa sıfırlama bağlantısı gönderilir.</p>
      <LiveError id="sifirlama-istek-hata" message={formError} />
      {success ? (
        <p className="success" role="status" aria-live="polite">
          {success}
        </p>
      ) : null}
      <form className="form" onSubmit={(event) => void onSubmit(event)} noValidate>
        <div className="field">
          <label htmlFor="sifirlama-eposta">E-posta</label>
          <input
            id="sifirlama-eposta"
            name="eposta"
            type="email"
            autoComplete="email"
            value={eposta}
            onChange={(event) => {
              setEposta(event.target.value);
              setFieldErrors({});
              setFormError(null);
            }}
            aria-invalid={Boolean(fieldErrors.eposta)}
            aria-describedby={fieldErrors.eposta ? "sifirlama-eposta-hata" : undefined}
            required
          />
          {fieldErrors.eposta ? (
            <p id="sifirlama-eposta-hata" className="field-error">
              {fieldErrors.eposta}
            </p>
          ) : null}
        </div>
        <button type="submit" className="button" disabled={submitting}>
          {submitting ? "Gönderiliyor…" : "Sıfırlama bağlantısı iste"}
        </button>
      </form>
      <p>
        <Link to="/giris">Giriş sayfasına dön</Link>
      </p>
    </>
  );
}
