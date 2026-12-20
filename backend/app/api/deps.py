"""Veritabanı oturumu, mevcut kullanıcı ve rol bağımlılıkları."""

from collections.abc import Callable, Iterator
from datetime import datetime
from typing import Annotated

from fastapi import Depends, HTTPException, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.core.config import Settings
from app.core.security import TokenError, decode_access_token, utc_now
from app.models import Kullanici, Rol
from app.services.mail import MailSender

_bearer = HTTPBearer(auto_error=False)


def get_settings(request: Request) -> Settings:
    return request.app.state.settings


def get_clock(request: Request) -> Callable[[], datetime]:
    clock = getattr(request.app.state, "clock", None)
    return clock if clock is not None else utc_now


def get_mail_sender(request: Request) -> MailSender:
    return request.app.state.mail_sender


def get_db(request: Request) -> Iterator[Session]:
    factory = getattr(request.app.state, "session_factory", None)
    if factory is None:
        raise HTTPException(status_code=503, detail="Veritabanı kullanılamıyor.")
    session = factory()
    try:
        yield session
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()


DbSession = Annotated[Session, Depends(get_db)]
AppSettings = Annotated[Settings, Depends(get_settings)]
Clock = Annotated[Callable[[], datetime], Depends(get_clock)]
Mail = Annotated[MailSender, Depends(get_mail_sender)]
BearerCreds = Annotated[HTTPAuthorizationCredentials | None, Depends(_bearer)]


def get_current_user(
    request: Request,
    credentials: BearerCreds,
    session: DbSession,
    settings: AppSettings,
    clock: Clock,
) -> Kullanici:
    if credentials is None or credentials.scheme.lower() != "bearer":
        raise HTTPException(status_code=401, detail="Oturum gerekli.")
    try:
        payload = decode_access_token(
            credentials.credentials,
            settings.secret_key.get_secret_value(),
            now=clock(),
        )
        user_id = int(payload["sub"])
    except (TokenError, KeyError, TypeError, ValueError):
        raise HTTPException(status_code=401, detail="Oturum gerekli.") from None
    user = session.get(Kullanici, user_id)
    if user is None or user.aktif_mi is False:
        raise HTTPException(status_code=401, detail="Oturum gerekli.")
    request.state.current_user = user
    return user


CurrentUser = Annotated[Kullanici, Depends(get_current_user)]


def require_role(*roller: str) -> Callable[..., Kullanici]:
    allowed = set(roller)

    def _checker(user: CurrentUser, session: DbSession) -> Kullanici:
        role_name = None
        if user.rol_id is not None:
            role = session.get(Rol, user.rol_id)
            if role is not None:
                role_name = role.rol_adi
        if role_name not in allowed:
            raise HTTPException(status_code=403, detail="Bu işlem için yetkiniz yok.")
        return user

    return _checker
