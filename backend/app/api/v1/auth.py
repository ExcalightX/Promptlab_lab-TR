"""Kimlik doğrulama uçları. İş mantığı services/auth.py içindedir."""

from fastapi import APIRouter, HTTPException, Request, Response

from app.api.deps import AppSettings, Clock, DbSession, Mail
from app.core.config import Settings
from app.core.security import REFRESH_COOKIE_NAME, REFRESH_COOKIE_PATH, REFRESH_TOKEN_TTL
from app.schemas.auth import (
    LoginRequest,
    MessageResponse,
    PasswordResetConfirm,
    PasswordResetRequest,
    RegisterRequest,
    TokenResponse,
    UserPublic,
)
from app.services.auth import (
    AuthError,
    confirm_password_reset,
    login_user,
    logout_session,
    refresh_session,
    register_user,
    request_password_reset,
)

router = APIRouter(prefix="/auth", tags=["kimlik"])


def _raise(exc: AuthError) -> None:
    raise HTTPException(status_code=exc.status_code, detail=exc.detail) from None


def _set_refresh_cookie(response: Response, raw_token: str, settings: Settings) -> None:
    response.set_cookie(
        key=REFRESH_COOKIE_NAME,
        value=raw_token,
        httponly=True,
        samesite="strict",
        secure=settings.is_production,
        path=REFRESH_COOKIE_PATH,
        max_age=int(REFRESH_TOKEN_TTL.total_seconds()),
    )


def _clear_refresh_cookie(response: Response, settings: Settings) -> None:
    response.delete_cookie(
        key=REFRESH_COOKIE_NAME,
        path=REFRESH_COOKIE_PATH,
        httponly=True,
        samesite="strict",
        secure=settings.is_production,
    )


@router.post("/register", response_model=UserPublic, status_code=201)
def register(
    payload: RegisterRequest,
    session: DbSession,
    settings: AppSettings,
    clock: Clock,
) -> UserPublic:
    try:
        return register_user(session, payload, settings, clock)
    except AuthError as exc:
        _raise(exc)
        raise


@router.post("/login", response_model=TokenResponse)
def login(
    payload: LoginRequest,
    response: Response,
    session: DbSession,
    settings: AppSettings,
    clock: Clock,
) -> TokenResponse:
    try:
        body, raw_refresh = login_user(session, payload, settings, clock)
    except AuthError as exc:
        _raise(exc)
        raise
    _set_refresh_cookie(response, raw_refresh, settings)
    return body


@router.post("/refresh", response_model=TokenResponse)
def refresh(
    request: Request,
    response: Response,
    session: DbSession,
    settings: AppSettings,
    clock: Clock,
) -> TokenResponse:
    raw = request.cookies.get(REFRESH_COOKIE_NAME)
    try:
        body, new_raw = refresh_session(session, raw, settings, clock)
    except AuthError as exc:
        _raise(exc)
        raise
    _set_refresh_cookie(response, new_raw, settings)
    return body


@router.post("/logout", status_code=204)
def logout(
    request: Request,
    response: Response,
    session: DbSession,
    settings: AppSettings,
) -> Response:
    raw = request.cookies.get(REFRESH_COOKIE_NAME)
    try:
        logout_session(session, raw)
    except AuthError as exc:
        _raise(exc)
        raise
    _clear_refresh_cookie(response, settings)
    response.status_code = 204
    return response


@router.post("/sifre-sifirlama/istek", response_model=MessageResponse, status_code=202)
def password_reset_request(
    payload: PasswordResetRequest,
    session: DbSession,
    settings: AppSettings,
    mail_sender: Mail,
    clock: Clock,
) -> MessageResponse:
    detail = request_password_reset(session, payload, settings, mail_sender, clock)
    return MessageResponse(detail=detail)


@router.post("/sifre-sifirlama/onay", response_model=MessageResponse)
def password_reset_confirm(
    payload: PasswordResetConfirm,
    session: DbSession,
    clock: Clock,
) -> MessageResponse:
    try:
        confirm_password_reset(session, payload, clock)
    except AuthError as exc:
        _raise(exc)
        raise
    return MessageResponse(detail="Şifre güncellendi.")
