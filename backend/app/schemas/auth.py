"""Kimlik doğrulama istek ve yanıt şemaları. İç alanlar (hash, özet) yer almaz."""

from pydantic import BaseModel, EmailStr, Field, field_validator

from app.core.security import PASSWORD_MIN_LENGTH

AD_SOYAD_MAX = 100
EMAIL_MAX = 150
PASSWORD_MAX_BYTES = 72
DOGUM_YILI_MIN = 1900


class RegisterRequest(BaseModel):
    ad_soyad: str = Field(min_length=1, max_length=AD_SOYAD_MAX)
    eposta: EmailStr
    sifre: str = Field(min_length=PASSWORD_MIN_LENGTH, max_length=128)
    dogum_yili: int
    kvkk_onayi: bool
    veli_onayi_beyani: bool = False

    @field_validator("ad_soyad")
    @classmethod
    def _strip_name(cls, value: str) -> str:
        stripped = value.strip()
        if not stripped:
            raise ValueError("Ad soyad boş olamaz.")
        return stripped

    @field_validator("eposta")
    @classmethod
    def _email_length(cls, value: EmailStr) -> EmailStr:
        if len(str(value)) > EMAIL_MAX:
            raise ValueError("E-posta çok uzun.")
        return value

    @field_validator("sifre")
    @classmethod
    def _password_bytes(cls, value: str) -> str:
        if len(value.encode("utf-8")) > PASSWORD_MAX_BYTES:
            raise ValueError("Şifre çok uzun.")
        return value

    @field_validator("kvkk_onayi")
    @classmethod
    def _kvkk_required(cls, value: bool) -> bool:
        if value is not True:
            raise ValueError("KVKK onayı zorunludur.")
        return value


class LoginRequest(BaseModel):
    eposta: EmailStr
    sifre: str = Field(min_length=1, max_length=128)


class PasswordResetRequest(BaseModel):
    eposta: EmailStr


class PasswordResetConfirm(BaseModel):
    jeton: str = Field(min_length=1, max_length=200)
    yeni_sifre: str = Field(min_length=PASSWORD_MIN_LENGTH, max_length=128)

    @field_validator("yeni_sifre")
    @classmethod
    def _password_bytes(cls, value: str) -> str:
        if len(value.encode("utf-8")) > PASSWORD_MAX_BYTES:
            raise ValueError("Şifre çok uzun.")
        return value


class UserPublic(BaseModel):
    kullanici_id: int
    ad_soyad: str
    eposta: str
    dogum_yili: int | None
    rol: str
    kvkk_metin_surumu: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"  # noqa: S105


class MessageResponse(BaseModel):
    detail: str
