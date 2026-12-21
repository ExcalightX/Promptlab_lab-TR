import asyncio
import logging
import re
from datetime import UTC, datetime, timedelta

from fastapi import HTTPException
from sqlalchemy import delete, select, update
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session, sessionmaker

from app.core.security import utc_now, verify_password
from app.models import (
    Degerlendirme,
    Deneme,
    IcerikDegisikligi,
    Ilerleme,
    Kullanici,
    KullaniciRozeti,
    Prompt,
    PromptModerasyonu,
    PromptSikayeti,
    SifreSifirlamaJetonu,
    YenilemeJetonu,
    YzIstegi,
)
from app.schemas.auth import EMAIL_MAX, UserPublic
from app.schemas.dashboard import AccountDeletion, AccountUpdate, AttemptHistory
from app.services.auth import current_user_public
from app.services.privacy import mask_personal_data
from app.services.progress import lock_account

logger = logging.getLogger("promptlab.account")
DELETION_DAYS = 30
DELETION_BATCH = 100
POLL_INTERVAL = 60


def _confirm_password(user: Kullanici, password: str) -> None:
    if not verify_password(password, user.sifre_hash):
        raise HTTPException(status_code=403, detail="Mevcut şifre doğrulanamadı.")


def correct_account(
    session: Session, user_id: int, payload: AccountUpdate, now: datetime
) -> UserPublic:
    user = lock_account(session, user_id)
    _confirm_password(user, payload.mevcut_sifre)
    email = str(payload.eposta).strip().lower()
    if len(email) > EMAIL_MAX:
        raise HTTPException(status_code=422, detail="E-posta çok uzun.")
    year = payload.dogum_yili
    if year is not None and year > now.year:
        raise HTTPException(status_code=422, detail="Doğum yılı gelecekte olamaz.")
    if (
        year is not None
        and now.year - year < 18
        and not (user.veli_onayi or payload.veli_onayi_beyani)
    ):
        raise HTTPException(status_code=422, detail="Veli veya vasi onayı beyanı gereklidir.")
    if email != user.eposta:
        session.execute(
            delete(SifreSifirlamaJetonu).where(SifreSifirlamaJetonu.kullanici_id == user_id)
        )
    user.ad_soyad = payload.ad_soyad
    user.eposta = email
    user.dogum_yili = year
    if year is not None and now.year - year < 18:
        user.veli_onayi = bool(user.veli_onayi or payload.veli_onayi_beyani)
    else:
        user.veli_onayi = False
    try:
        session.commit()
    except IntegrityError as error:
        session.rollback()
        if getattr(error.orig, "sqlstate", None) != "23505":
            raise
        raise HTTPException(status_code=409, detail="Hesap bilgileri güncellenemedi.") from None
    return current_user_public(session, user)


def export_account(session: Session, user: Kullanici) -> dict[str, object]:
    user_id = user.kullanici_id
    attempts = session.scalars(
        select(Deneme).where(Deneme.kullanici_id == user_id).order_by(Deneme.deneme_id)
    )
    return {
        "hesap": current_user_public(session, user),
        "kayit_tarihi": user.kayit_tarihi,
        "kvkk_onay_tarihi": user.kvkk_onay_tarihi,
        "veli_onayi": user.veli_onayi,
        "toplam_puan": user.toplam_puan,
        "denemeler": [AttemptHistory.model_validate(attempt) for attempt in attempts],
        "ilerlemeler": [
            dict(row)
            for row in session.execute(
                select(Ilerleme.ders_id, Ilerleme.durum, Ilerleme.tamamlanma_tarihi).where(
                    Ilerleme.kullanici_id == user_id
                )
            ).mappings()
        ],
        "paylasimlar": [
            dict(row)
            for row in session.execute(
                select(
                    Prompt.prompt_id, Prompt.baslik, Prompt.metin, Prompt.durum, Prompt.kategori_id
                ).where(Prompt.kullanici_id == user_id)
            ).mappings()
        ],
        "puanlamalar": [
            dict(row)
            for row in session.execute(
                select(Degerlendirme.prompt_id, Degerlendirme.puan, Degerlendirme.yorum).where(
                    Degerlendirme.kullanici_id == user_id
                )
            ).mappings()
        ],
        "rozetler": [
            dict(row)
            for row in session.execute(
                select(KullaniciRozeti.rozet_id, KullaniciRozeti.kazanma_tarihi).where(
                    KullaniciRozeti.kullanici_id == user_id
                )
            ).mappings()
        ],
        "sikayetler": [
            dict(row)
            for row in session.execute(
                select(PromptSikayeti.prompt_id, PromptSikayeti.neden, PromptSikayeti.zaman).where(
                    PromptSikayeti.kullanici_id == user_id
                )
            ).mappings()
        ],
        "yz_kullanimi": [
            dict(row)
            for row in session.execute(
                select(YzIstegi.zaman, YzIstegi.belirtec_sayisi).where(
                    YzIstegi.kullanici_id == user_id
                )
            ).mappings()
        ],
        "icerik_islemleri": [
            dict(row)
            for row in session.execute(
                select(
                    IcerikDegisikligi.kaynak,
                    IcerikDegisikligi.kaynak_id,
                    IcerikDegisikligi.islem,
                    IcerikDegisikligi.zaman,
                ).where(IcerikDegisikligi.kullanici_id == user_id)
            ).mappings()
        ],
        "moderasyon_kararlari": [
            dict(row)
            for row in session.execute(
                select(
                    PromptModerasyonu.prompt_id, PromptModerasyonu.karar, PromptModerasyonu.zaman
                ).where(PromptModerasyonu.kullanici_id == user_id)
            ).mappings()
        ],
    }


def request_deletion(
    session: Session, user_id: int, password: str, now: datetime
) -> AccountDeletion:
    user = lock_account(session, user_id)
    _confirm_password(user, password)
    due = now + timedelta(days=DELETION_DAYS)
    user.aktif_mi = False
    user.silme_zamani = due
    session.execute(
        update(YenilemeJetonu)
        .where(YenilemeJetonu.kullanici_id == user_id)
        .values(iptal_edildi_mi=True)
    )
    session.execute(
        delete(SifreSifirlamaJetonu).where(SifreSifirlamaJetonu.kullanici_id == user_id)
    )
    session.commit()
    return AccountDeletion(silme_zamani=due.replace(tzinfo=UTC))


def purge_due_accounts(session: Session, now: datetime) -> int:
    users = session.scalars(
        select(Kullanici)
        .where(Kullanici.silme_zamani <= now, Kullanici.aktif_mi.is_(False))
        .order_by(Kullanici.silme_zamani, Kullanici.kullanici_id)
        .limit(DELETION_BATCH)
        .with_for_update(skip_locked=True)
    ).all()
    for user in users:
        shares = session.scalars(
            select(Prompt).where(Prompt.kullanici_id == user.kullanici_id).with_for_update()
        ).all()
        for row in shares:
            if row.durum == "yayinda":
                name = re.compile(rf"(?<!\w){re.escape(user.ad_soyad)}(?!\w)", re.IGNORECASE)
                row.baslik = mask_personal_data(name.sub("[ANONİM]", row.baslik))[:150]
                row.metin = mask_personal_data(name.sub("[ANONİM]", row.metin))
            else:
                session.delete(row)
        session.flush()
        session.delete(user)
    session.commit()
    return len(users)


def _purge_batch(factory: sessionmaker[Session]) -> int:
    with factory() as session:
        return purge_due_accounts(session, utc_now())


async def run_deletion_worker(factory: sessionmaker[Session]) -> None:
    while True:
        try:
            while await asyncio.to_thread(_purge_batch, factory) == DELETION_BATCH:
                await asyncio.sleep(0)
        except SQLAlchemyError:
            logger.error("Zamanlanmış hesap silme işlemi tamamlanamadı.")
        await asyncio.sleep(POLL_INTERVAL)
