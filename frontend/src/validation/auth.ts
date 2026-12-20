export const PASSWORD_MIN_LENGTH = 10;
export const NAME_MAX_LENGTH = 100;
export const EMAIL_MAX_LENGTH = 150;
export const BIRTH_YEAR_MIN = 1900;

const EMAIL_PATTERN = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

export type FieldErrors = Record<string, string>;

export function currentYear(now: Date = new Date()): number {
  return now.getFullYear();
}

export function isUnder18(birthYear: number, year: number = currentYear()): boolean {
  return year - birthYear < 18;
}

export function validateEmail(value: string): string | null {
  const email = value.trim();
  if (!email) {
    return "E-posta adresinizi yazın.";
  }
  if (email.length > EMAIL_MAX_LENGTH || !EMAIL_PATTERN.test(email)) {
    return "Geçerli bir e-posta adresi yazın.";
  }
  return null;
}

export function validatePassword(value: string, email?: string): string | null {
  if (!value) {
    return "Şifrenizi yazın.";
  }
  if (value.length < PASSWORD_MIN_LENGTH) {
    return `Şifre en az ${PASSWORD_MIN_LENGTH} karakter olmalı.`;
  }
  if (email && value.toLowerCase() === email.trim().toLowerCase()) {
    return "Şifre e-posta ile aynı olamaz.";
  }
  return null;
}

export function validateRegister(input: {
  adSoyad: string;
  eposta: string;
  sifre: string;
  dogumYili: string;
  kvkkOnayi: boolean;
  veliOnayi: boolean;
  year?: number;
}): FieldErrors {
  const errors: FieldErrors = {};
  const year = input.year ?? currentYear();
  const name = input.adSoyad.trim();

  if (!name) {
    errors.adSoyad = "Adınızı ve soyadınızı yazın.";
  } else if (name.length > NAME_MAX_LENGTH) {
    errors.adSoyad = "Ad soyad en fazla 100 karakter olabilir.";
  }

  const emailError = validateEmail(input.eposta);
  if (emailError) {
    errors.eposta = emailError;
  }

  const passwordError = validatePassword(input.sifre, input.eposta);
  if (passwordError) {
    errors.sifre = passwordError;
  }

  const birthYear = Number(input.dogumYili);
  if (!input.dogumYili.trim() || !Number.isInteger(birthYear)) {
    errors.dogumYili = "Doğum yılınızı yazın.";
  } else if (birthYear < BIRTH_YEAR_MIN || birthYear > year) {
    errors.dogumYili = "Doğum yılı geçersiz.";
  } else if (isUnder18(birthYear, year) && !input.veliOnayi) {
    errors.veliOnayi = "18 yaş altı kayıt için veli veya vasi onayı gerekli.";
  }

  if (!input.kvkkOnayi) {
    errors.kvkkOnayi = "Devam etmek için açık rıza kutusunu işaretleyin.";
  }

  return errors;
}

export function validateLogin(input: { eposta: string; sifre: string }): FieldErrors {
  const errors: FieldErrors = {};
  const emailError = validateEmail(input.eposta);
  if (emailError) {
    errors.eposta = emailError;
  }
  if (!input.sifre) {
    errors.sifre = "Şifrenizi yazın.";
  }
  return errors;
}

export function validateResetRequest(eposta: string): FieldErrors {
  const errors: FieldErrors = {};
  const emailError = validateEmail(eposta);
  if (emailError) {
    errors.eposta = emailError;
  }
  return errors;
}

export function validateResetConfirm(input: {
  jeton: string;
  yeniSifre: string;
}): FieldErrors {
  const errors: FieldErrors = {};
  if (!input.jeton.trim()) {
    errors.jeton = "Sıfırlama bağlantısı geçersiz veya süresi dolmuş.";
  }
  const passwordError = validatePassword(input.yeniSifre);
  if (passwordError) {
    errors.yeniSifre = passwordError;
  }
  return errors;
}

export function firstError(errors: FieldErrors): string | null {
  const values = Object.values(errors);
  return values[0] ?? null;
}
