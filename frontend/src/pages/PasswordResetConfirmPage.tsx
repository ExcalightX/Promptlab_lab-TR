import { useMemo, useState, type FormEvent } from "react";
import { Link, useNavigate, useSearchParams } from "react-router-dom";
import { confirmPasswordReset } from "../api/auth";
import { RESET_INVALID, userFacingMessage } from "../api/errors";
import { LiveError } from "../components/LiveError";
import { Button } from "../components/ui/Button";
import { Input } from "../components/ui/Input";
import { usePageTitle } from "../hooks/usePageTitle";
import { firstError, validateResetConfirm, type FieldErrors } from "../validation/auth";

export function PasswordResetConfirmPage() {
  const [searchParams] = useSearchParams();
  const navigate = useNavigate();
  const jeton = useMemo(() => searchParams.get("jeton")?.trim() ?? "", [searchParams]);
  usePageTitle("Yeni şifre belirle");

  const [yeniSifre, setYeniSifre] = useState("");
  const [fieldErrors, setFieldErrors] = useState<FieldErrors>({});
  const [formError, setFormError] = useState<string | null>(
    jeton ? null : RESET_INVALID,
  );
  const [submitting, setSubmitting] = useState(false);

  async function onSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const errors = validateResetConfirm({ jeton, yeniSifre });
    setFieldErrors(errors);
    const summary = firstError(errors);
    if (summary) {
      setFormError(summary);
      return;
    }

    setSubmitting(true);
    setFormError(null);
    try {
      await confirmPasswordReset(jeton, yeniSifre);
      navigate("/giris", { replace: true });
    } catch (error) {
      setFormError(userFacingMessage(error));
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <>
      <h1 className="text-3xl text-primary-700">Yeni şifre belirle</h1>
      <LiveError id="sifirlama-onay-hata" message={formError} />
      <form className="grid gap-4" onSubmit={(event) => void onSubmit(event)} noValidate>
        <Input
          id="yeni-sifre"
          label="Yeni şifre"
          name="yeni_sifre"
          type="password"
          autoComplete="new-password"
          value={yeniSifre}
          onChange={(event) => {
            setYeniSifre(event.target.value);
            setFieldErrors({});
            setFormError(jeton ? null : RESET_INVALID);
          }}
          hint="En az 10 karakter kullanın."
          error={fieldErrors.yeniSifre}
          required
          minLength={10}
        />
        <Button type="submit" loading={submitting} disabled={submitting || !jeton}>
          {submitting ? "Kaydediliyor…" : "Şifreyi güncelle"}
        </Button>
      </form>
      <p className="flex flex-wrap gap-4">
        <Link className="text-primary-700 underline" to="/sifre-sifirlama-istek">
          Yeni sıfırlama bağlantısı iste
        </Link>
        <Link className="text-primary-700 underline" to="/giris">
          Giriş sayfasına dön
        </Link>
      </p>
    </>
  );
}
