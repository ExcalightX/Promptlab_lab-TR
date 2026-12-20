export const GENERIC_ERROR = "İşlem tamamlanamadı. Lütfen tekrar deneyin.";
export const NETWORK_ERROR = "Bağlantı kurulamadı. Lütfen tekrar deneyin.";
export const LOGIN_FAILED = "E-posta veya şifre hatalı.";
export const REGISTER_FAILED = "Kayıt tamamlanamadı. Bilgilerinizi kontrol edip tekrar deneyin.";
export const VALIDATION_FAILED = "Girdiğiniz bilgiler geçersiz. Lütfen kontrol edin.";
export const RESET_INVALID = "Sıfırlama bağlantısı geçersiz veya süresi dolmuş.";
export const SESSION_REQUIRED = "Bu sayfayı görmek için giriş yapın.";
export const RESET_ACCEPTED =
  "Eğer bu e-posta kayıtlıysa sıfırlama bağlantısı gönderildi.";

export class ApiError extends Error {
  readonly status: number;

  constructor(status: number, message: string) {
    super(message);
    this.name = "ApiError";
    this.status = status;
  }
}

export function messageForStatus(status: number, fallback: string): string {
  if (status === 401) {
    return fallback;
  }
  if (status === 409) {
    return REGISTER_FAILED;
  }
  if (status === 422) {
    return VALIDATION_FAILED;
  }
  if (status === 400) {
    return fallback;
  }
  if (status >= 500) {
    return GENERIC_ERROR;
  }
  return fallback;
}
