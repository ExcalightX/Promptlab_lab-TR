"""E-posta gönderimi. Geliştirmede bağlantı konsola yazılır; adres ve jeton loglanmaz."""

from typing import Protocol


class MailSender(Protocol):
    def send_password_reset(self, *, reset_url: str) -> None: ...


class ConsoleMailSender:
    """Yalnızca APP_ENV=development. Üretimde kullanılmaz."""

    def send_password_reset(self, *, reset_url: str) -> None:
        print(f"Şifre sıfırlama bağlantısı: {reset_url}")  # noqa: T201


class NullMailSender:
    """Test ve üretim: gerçek gönderim yok; sır veya kişisel veri yazılmaz."""

    def send_password_reset(self, *, reset_url: str) -> None:
        return None


def mail_sender_for_env(app_env: str) -> MailSender:
    if app_env == "development":
        return ConsoleMailSender()
    return NullMailSender()
