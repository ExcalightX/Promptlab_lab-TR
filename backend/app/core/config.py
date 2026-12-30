"""Uygulama ayarları. Tüm değerler ortam değişkenlerinden okunur; kodda sır tutulmaz."""

from typing import Literal

from pydantic import Field, SecretStr, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

_PLACEHOLDER_MARKERS = ("change-me", "changeme", "example")


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        # backend/ içinden çalıştırıldığında depo kökündeki .env de okunur
        env_file=(".env", "../.env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_env: Literal["development", "test", "production"] = "development"
    # Varsayılanı yoktur: tanımlı değilse uygulama açılmaz (GS-08).
    secret_key: SecretStr = Field(min_length=32)
    database_url: SecretStr | None = None
    cors_origins: list[str] = ["http://localhost:5173"]
    kvkk_metin_surumu: str = Field(default="v1", min_length=1, max_length=20)
    frontend_base_url: str = "http://localhost:5173"

    ai_provider: Literal["disabled", "demo", "openai", "groq"] = "disabled"
    ai_api_key: SecretStr | None = Field(default=None, repr=False)
    ai_model: str = Field(default="gpt-4.1-mini", min_length=1)
    ai_fallback_model: str = ""

    @field_validator("secret_key")
    @classmethod
    def _reject_placeholder(cls, value: SecretStr) -> SecretStr:
        text = value.get_secret_value().lower()
        if any(marker in text for marker in _PLACEHOLDER_MARKERS):
            raise ValueError("SECRET_KEY örnek/yer tutucu bir değer olamaz.")
        return value

    @field_validator("cors_origins")
    @classmethod
    def _reject_wildcard(cls, value: list[str]) -> list[str]:
        if "*" in value:
            raise ValueError("CORS_ORIGINS içinde '*' kullanılamaz.")
        return value

    @property
    def is_production(self) -> bool:
        return self.app_env == "production"
