import { useState, type FormEvent } from "react";
import { Link } from "react-router-dom";
import { requestPasswordReset } from "../api/auth";
import { RESET_ACCEPTED, userFacingMessage } from "../api/errors";
import { LiveError } from "../components/LiveError";
import { Alert } from "../components/ui/Alert";
import { Button } from "../components/ui/Button";
import { Input } from "../components/ui/Input";
import { usePageTitle } from "../hooks/usePageTitle";
import { firstError, validateResetRequest, type FieldErrors } from "../validation/auth";

export function PasswordResetRequestPage() {
  usePageTitle("Şifre sıfırlama");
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
      setFormError(userFacingMessage(error));
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <>
      <h1 className="text-3xl text-primary-700">Şifre sıfırlama</h1>
      <p>Kayıtlı e-posta adresinizi yazın. Hesap varsa sıfırlama bağlantısı gönderilir.</p>
      <LiveError id="sifirlama-istek-hata" message={formError} />
      {success ? <Alert tone="success">{success}</Alert> : null}
      <form className="grid gap-4" onSubmit={(event) => void onSubmit(event)} noValidate>
        <Input
          id="sifirlama-eposta"
          label="E-posta"
          name="eposta"
          type="email"
          autoComplete="email"
          value={eposta}
          onChange={(event) => {
            setEposta(event.target.value);
            setFieldErrors({});
            setFormError(null);
          }}
          error={fieldErrors.eposta}
          required
        />
        <Button type="submit" loading={submitting} disabled={submitting}>
          {submitting ? "Gönderiliyor…" : "Sıfırlama bağlantısı iste"}
        </Button>
      </form>
      <p>
        <Link className="text-primary-700 underline" to="/giris">
          Giriş sayfasına dön
        </Link>
      </p>
    </>
  );
}
