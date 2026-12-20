import { useMemo, useState, type FormEvent } from "react";
import { Link, useNavigate, useSearchParams } from "react-router-dom";
import { confirmPasswordReset } from "../api/auth";
import { ApiError, GENERIC_ERROR, RESET_INVALID } from "../api/errors";
import { LiveError } from "../components/LiveError";
import { firstError, validateResetConfirm, type FieldErrors } from "../validation/auth";

export function PasswordResetConfirmPage() {
  const [searchParams] = useSearchParams();
  const navigate = useNavigate();
  const jeton = useMemo(() => searchParams.get("jeton")?.trim() ?? "", [searchParams]);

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
      setFormError(error instanceof ApiError ? error.message : GENERIC_ERROR);
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <>
      <h1>Yeni şifre belirle</h1>
      <LiveError id="sifirlama-onay-hata" message={formError} />
      <form className="form" onSubmit={(event) => void onSubmit(event)} noValidate>
        <div className="field">
          <label htmlFor="yeni-sifre">Yeni şifre</label>
          <input
            id="yeni-sifre"
            name="yeni_sifre"
            type="password"
            autoComplete="new-password"
            value={yeniSifre}
            onChange={(event) => {
              setYeniSifre(event.target.value);
              setFieldErrors({});
              setFormError(jeton ? null : RESET_INVALID);
            }}
            aria-invalid={Boolean(fieldErrors.yeniSifre)}
            aria-describedby={
              fieldErrors.yeniSifre ? "yeni-sifre-hata yeni-sifre-yardim" : "yeni-sifre-yardim"
            }
            required
            minLength={10}
          />
          <p id="yeni-sifre-yardim" className="hint">
            En az 10 karakter kullanın.
          </p>
          {fieldErrors.yeniSifre ? (
            <p id="yeni-sifre-hata" className="field-error">
              {fieldErrors.yeniSifre}
            </p>
          ) : null}
        </div>
        <button type="submit" className="button" disabled={submitting || !jeton}>
          {submitting ? "Kaydediliyor…" : "Şifreyi güncelle"}
        </button>
      </form>
      <p>
        <Link to="/giris">Giriş sayfasına dön</Link>
      </p>
    </>
  );
}
