"""Şifre özeti, JWT ve jeton yardımcıları. Düz şifre veya ham jeton loglanmaz."""

from __future__ import annotations

import hashlib
import secrets
from datetime import UTC, datetime, timedelta
from typing import Any

import bcrypt
import jwt

BCRYPT_ROUNDS = 12
ACCESS_TOKEN_TTL = timedelta(minutes=30)
REFRESH_TOKEN_TTL = timedelta(days=7)
RESET_TOKEN_TTL = timedelta(minutes=30)
LOCK_DURATION = timedelta(minutes=15)
MAX_FAILED_LOGINS = 5
PASSWORD_MIN_LENGTH = 10
JWT_ALGORITHM = "HS256"
ACCESS_CLAIM_TYPE = "access"
KVKK_TEXT_VERSION = "v1"
REFRESH_COOKIE_NAME = "yenileme_jetonu"
REFRESH_COOKIE_PATH = "/api/v1/auth"

if BCRYPT_ROUNDS < 12:
    raise RuntimeError("bcrypt maliyeti 12'nin altında olamaz.")

# Kullanıcı yokken zamanlama farkını kapatmak için sabit sahte özet (maliyet 12).
_DUMMY_PASSWORD_HASH = bcrypt.hashpw(b"timing-safe-dummy", bcrypt.gensalt(rounds=BCRYPT_ROUNDS))


class TokenError(Exception):
    """Geçersiz, süresi dolmuş veya türü uyuşmayan belirteç."""


def utc_now() -> datetime:
    """Saat dilimsiz UTC zaman damgası (veritabanı TIMESTAMP ile uyumlu)."""
    return datetime.now(UTC).replace(tzinfo=None)


def hash_password(password: str) -> str:
    hashed = bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt(rounds=BCRYPT_ROUNDS))
    return hashed.decode("ascii")


def verify_password(password: str, password_hash: str) -> bool:
    try:
        return bcrypt.checkpw(password.encode("utf-8"), password_hash.encode("ascii"))
    except ValueError:
        return False


def dummy_verify_password(password: str) -> None:
    """Kullanıcı bulunamadığında bcrypt maliyetini uygular; sonucu kullanmaz."""
    bcrypt.checkpw(password.encode("utf-8"), _DUMMY_PASSWORD_HASH)


def hash_token(raw_token: str) -> str:
    return hashlib.sha256(raw_token.encode("utf-8")).hexdigest()


def generate_token() -> str:
    return secrets.token_urlsafe(32)


def create_access_token(*, subject: str, secret: str, now: datetime | None = None) -> str:
    issued = now if now is not None else utc_now()
    payload = {
        "sub": subject,
        "type": ACCESS_CLAIM_TYPE,
        "iat": int(issued.replace(tzinfo=UTC).timestamp()),
        "exp": int((issued + ACCESS_TOKEN_TTL).replace(tzinfo=UTC).timestamp()),
    }
    return jwt.encode(payload, secret, algorithm=JWT_ALGORITHM)


def decode_access_token(token: str, secret: str, now: datetime | None = None) -> dict[str, Any]:
    current = now if now is not None else utc_now()
    try:
        payload = jwt.decode(
            token,
            secret,
            algorithms=[JWT_ALGORITHM],
            options={"verify_exp": False, "require": ["sub", "type", "iat", "exp"]},
        )
    except jwt.InvalidTokenError as exc:
        raise TokenError("Geçersiz belirteç.") from exc
    if payload.get("type") != ACCESS_CLAIM_TYPE:
        raise TokenError("Belirteç türü geçersiz.")
    exp = payload.get("exp")
    if not isinstance(exp, int) or current.replace(tzinfo=UTC).timestamp() >= exp:
        raise TokenError("Belirteç süresi dolmuş.")
    return payload
