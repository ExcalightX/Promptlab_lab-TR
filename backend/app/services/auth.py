"""Kayıt, giriş, yenileme, çıkış ve şifre sıfırlama iş mantığı."""

from __future__ import annotations

import logging
from collections.abc import Callable
from datetime import datetime

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.config import Settings
from app.core.security import (
    LOCK_DURATION,
    MAX_FAILED_LOGINS,
    REFRESH_TOKEN_TTL,
    RESET_TOKEN_TTL,
    create_access_token,
    dummy_verify_password,
    generate_token,
    hash_password,
    hash_token,
    verify_password,
)
from app.models import Kullanici, Rol, SifreSifirlamaJetonu, YenilemeJetonu
from app.schemas.auth import (
    DOGUM_YILI_MIN,
    LoginRequest,
    PasswordResetConfirm,
    PasswordResetRequest,
    RegisterRequest,
    TokenResponse,
    UserPublic,
)
from app.services.mail import MailSender

logger = logging.getLogger("promptlab.auth")

LOGIN_FAILED = "E-posta veya şifre hatalı"
REGISTER_FAILED = "Kayıt tamamlanamadı"
RESET_ACCEPTED = "Eğer bu e-posta kayıtlıysa sıfırlama bağlantısı gönderildi."
RESET_INVALID = "Sıfırlama bağlantısı geçersiz veya süresi dolmuş."
STUDENT_ROLE = "Öğrenci"
Clock = Callable[[], datetime]


class AuthError(Exception):
    def __init__(self, status_code: int, detail: str) -> None:
        super().__init__(detail)
        self.status_code = status_code
        self.detail = detail


def _normalize_email(email: str) -> str:
    return email.strip().lower()


def _public_user(session: Session, user: Kullanici) -> UserPublic:
    role_name = ""
    if user.rol_id is not None:
        role = session.get(Rol, user.rol_id)
        if role is not None:
            role_name = role.rol_adi
    return UserPublic(
        kullanici_id=user.kullanici_id,
        ad_soyad=user.ad_soyad,
        eposta=user.eposta,
        dogum_yili=user.dogum_yili,
        rol=role_name,
        kvkk_metin_surumu=user.kvkk_metin_surumu,
    )


def _issue_tokens(
    session: Session,
    user: Kullanici,
    settings: Settings,
    now: datetime,
) -> tuple[TokenResponse, str]:
    access = create_access_token(
        subject=str(user.kullanici_id),
        secret=settings.secret_key.get_secret_value(),
        now=now,
    )
    raw_refresh = generate_token()
    session.add(
        YenilemeJetonu(
            kullanici_id=user.kullanici_id,
            jeton_ozeti=hash_token(raw_refresh),
            olusturma_zamani=now,
            bitis_zamani=now + REFRESH_TOKEN_TTL,
            iptal_edildi_mi=False,
        )
    )
    session.flush()
    body = TokenResponse(access_token=access, kullanici=_public_user(session, user))
    return body, raw_refresh


def _revoke_all_refresh(session: Session, kullanici_id: int) -> None:
    rows = session.scalars(
        select(YenilemeJetonu).where(
            YenilemeJetonu.kullanici_id == kullanici_id,
            YenilemeJetonu.iptal_edildi_mi.is_(False),
        )
    )
    for row in rows:
        row.iptal_edildi_mi = True


def register_user(
    session: Session,
    payload: RegisterRequest,
    settings: Settings,
    clock: Clock,
) -> UserPublic:
    now = clock()
    if payload.dogum_yili < DOGUM_YILI_MIN or payload.dogum_yili > now.year:
        raise AuthError(422, "Doğum yılı geçersiz.")
    age = now.year - payload.dogum_yili
    if age < 18 and payload.veli_onayi_beyani is not True:
        raise AuthError(422, "18 yaş altı kayıt için veli onayı beyanı zorunludur.")
    email = _normalize_email(str(payload.eposta))
    if payload.sifre.lower() == email:
        raise AuthError(422, "Şifre e-posta ile aynı olamaz.")
    role_id = session.scalar(select(Rol.rol_id).where(Rol.rol_adi == STUDENT_ROLE))
    if role_id is None:
        logger.error("Öğrenci rolü bulunamadı.")
        raise AuthError(500, "Kayıt şu anda tamamlanamıyor.")
    user = Kullanici(
        rol_id=role_id,
        ad_soyad=payload.ad_soyad,
        eposta=email,
        sifre_hash=hash_password(payload.sifre),
        dogum_yili=payload.dogum_yili,
        veli_onayi=bool(payload.veli_onayi_beyani) if age < 18 else False,
        kvkk_onay_tarihi=now,
        kvkk_metin_surumu=settings.kvkk_metin_surumu,
        basarisiz_giris_sayisi=0,
        aktif_mi=True,
    )
    session.add(user)
    try:
        session.commit()
    except IntegrityError:
        session.rollback()
        raise AuthError(409, REGISTER_FAILED) from None
    session.refresh(user)
    logger.info("Kayıt tamamlandı kullanici_id=%s", user.kullanici_id)
    return _public_user(session, user)


def login_user(
    session: Session,
    payload: LoginRequest,
    settings: Settings,
    clock: Clock,
) -> tuple[TokenResponse, str]:
    now = clock()
    email = _normalize_email(str(payload.eposta))
    user = session.scalar(select(Kullanici).where(Kullanici.eposta == email))
    if user is None:
        dummy_verify_password(payload.sifre)
        raise AuthError(401, LOGIN_FAILED)
    locked = user.kilit_bitis is not None and user.kilit_bitis > now
    password_ok = verify_password(payload.sifre, user.sifre_hash)
    if locked or not password_ok or user.aktif_mi is False:
        if not locked and not password_ok:
            user.basarisiz_giris_sayisi += 1
            if user.basarisiz_giris_sayisi >= MAX_FAILED_LOGINS:
                user.kilit_bitis = now + LOCK_DURATION
                logger.info("Hesap kilitlendi kullanici_id=%s", user.kullanici_id)
            session.commit()
        raise AuthError(401, LOGIN_FAILED)
    user.basarisiz_giris_sayisi = 0
    user.kilit_bitis = None
    body, raw_refresh = _issue_tokens(session, user, settings, now)
    session.commit()
    logger.info("Giriş başarılı kullanici_id=%s", user.kullanici_id)
    return body, raw_refresh


def refresh_session(
    session: Session,
    raw_refresh: str | None,
    settings: Settings,
    clock: Clock,
) -> tuple[TokenResponse, str]:
    if not raw_refresh:
        raise AuthError(401, "Oturum yenilenemedi.")
    now = clock()
    digest = hash_token(raw_refresh)
    row = session.scalar(select(YenilemeJetonu).where(YenilemeJetonu.jeton_ozeti == digest))
    if row is None or row.iptal_edildi_mi or row.bitis_zamani <= now:
        raise AuthError(401, "Oturum yenilenemedi.")
    user = session.get(Kullanici, row.kullanici_id)
    if user is None or user.aktif_mi is False:
        raise AuthError(401, "Oturum yenilenemedi.")
    row.iptal_edildi_mi = True
    body, new_raw = _issue_tokens(session, user, settings, now)
    session.commit()
    return body, new_raw


def logout_session(session: Session, raw_refresh: str | None) -> None:
    if not raw_refresh:
        raise AuthError(401, "Oturum gerekli.")
    digest = hash_token(raw_refresh)
    row = session.scalar(select(YenilemeJetonu).where(YenilemeJetonu.jeton_ozeti == digest))
    if row is None or row.iptal_edildi_mi:
        raise AuthError(401, "Oturum gerekli.")
    row.iptal_edildi_mi = True
    session.commit()


def request_password_reset(
    session: Session,
    payload: PasswordResetRequest,
    settings: Settings,
    mail_sender: MailSender,
    clock: Clock,
) -> str:
    now = clock()
    email = _normalize_email(str(payload.eposta))
    user = session.scalar(select(Kullanici).where(Kullanici.eposta == email))
    if user is not None and user.aktif_mi is not False:
        raw = generate_token()
        session.add(
            SifreSifirlamaJetonu(
                kullanici_id=user.kullanici_id,
                jeton_ozeti=hash_token(raw),
                bitis_zamani=now + RESET_TOKEN_TTL,
                kullanildi_mi=False,
            )
        )
        session.commit()
        reset_url = f"{settings.frontend_base_url.rstrip('/')}/sifre-sifirlama?jeton={raw}"
        mail_sender.send_password_reset(reset_url=reset_url)
        logger.info("Şifre sıfırlama isteği alındı kullanici_id=%s", user.kullanici_id)
    return RESET_ACCEPTED


def confirm_password_reset(
    session: Session,
    payload: PasswordResetConfirm,
    clock: Clock,
) -> None:
    now = clock()
    digest = hash_token(payload.jeton)
    row = session.scalar(
        select(SifreSifirlamaJetonu).where(SifreSifirlamaJetonu.jeton_ozeti == digest)
    )
    if row is None or row.kullanildi_mi or row.bitis_zamani <= now:
        raise AuthError(400, RESET_INVALID)
    user = session.get(Kullanici, row.kullanici_id)
    if user is None or user.aktif_mi is False:
        raise AuthError(400, RESET_INVALID)
    if payload.yeni_sifre.lower() == user.eposta:
        raise AuthError(422, "Şifre e-posta ile aynı olamaz.")
    user.sifre_hash = hash_password(payload.yeni_sifre)
    user.basarisiz_giris_sayisi = 0
    user.kilit_bitis = None
    row.kullanildi_mi = True
    _revoke_all_refresh(session, user.kullanici_id)
    session.commit()
    logger.info("Şifre sıfırlandı kullanici_id=%s", user.kullanici_id)


def current_user_public(session: Session, user: Kullanici) -> UserPublic:
    return _public_user(session, user)
