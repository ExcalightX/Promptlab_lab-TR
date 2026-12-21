from datetime import datetime

from fastapi import HTTPException
from sqlalchemy import func, select, update
from sqlalchemy.orm import Session

from app.models import (
    Alistirma,
    Deneme,
    Ders,
    Ilerleme,
    Kullanici,
    Modul,
    Rol,
    YenilemeJetonu,
    YzIstegi,
)
from app.schemas.dashboard import AccountModeration, AdminAccount, AdminDashboard, InstructorSummary

MIN_GROUP = 5
ACCOUNTS_PAGE_SIZE = 20


def instructor_summary(session: Session) -> list[InstructorSummary]:
    best = (
        select(Deneme.alistirma_id, Deneme.kullanici_id, func.max(Deneme.skor).label("score"))
        .join(Kullanici, Kullanici.kullanici_id == Deneme.kullanici_id)
        .join(Rol, Rol.rol_id == Kullanici.rol_id)
        .where(
            Deneme.ornek_sonuc.is_(False),
            Deneme.skor.is_not(None),
            Rol.rol_adi == "Öğrenci",
            Kullanici.silme_zamani.is_(None),
        )
        .group_by(Deneme.alistirma_id, Deneme.kullanici_id)
        .subquery()
    )
    results = (
        select(
            best.c.alistirma_id, func.count().label("members"), func.avg(best.c.score).label("avg")
        )
        .group_by(best.c.alistirma_id)
        .having(func.count() >= MIN_GROUP)
        .subquery()
    )
    readers = (
        select(Ilerleme.ders_id, func.count().label("members"))
        .join(Kullanici, Kullanici.kullanici_id == Ilerleme.kullanici_id)
        .join(Rol, Rol.rol_id == Kullanici.rol_id)
        .where(
            Ilerleme.durum.in_(["devam", "tamamlandi"]),
            Rol.rol_adi == "Öğrenci",
            Kullanici.silme_zamani.is_(None),
        )
        .group_by(Ilerleme.ders_id)
        .having(func.count() >= MIN_GROUP)
        .subquery()
    )
    rows = session.execute(
        select(
            Alistirma.alistirma_id,
            Ders.baslik,
            Alistirma.gorev_metni,
            results.c.members,
            results.c.avg,
            readers.c.members,
        )
        .join(Ders, Ders.ders_id == Alistirma.ders_id)
        .join(Modul, Modul.modul_id == Ders.modul_id)
        .join(results, results.c.alistirma_id == Alistirma.alistirma_id)
        .join(readers, readers.c.ders_id == Ders.ders_id)
        .where(Modul.yayinda_mi.is_(True), readers.c.members >= results.c.members)
        .order_by(Alistirma.alistirma_id)
    )
    return [
        InstructorSummary(
            alistirma_id=exercise_id,
            ders_basligi=title,
            gorev_metni=task,
            ortalama_skor=round(float(average), 1),
            tamamlanma_yuzdesi=round(100 * completed / started, 1),
            ogrenci_sayisi=completed,
        )
        for exercise_id, title, task, completed, average, started in rows
    ]


def admin_dashboard(session: Session, now: datetime, page: int) -> AdminDashboard:
    today = now.replace(hour=0, minute=0, second=0, microsecond=0)
    count = session.scalar(select(func.count()).select_from(Kullanici)) or 0
    attempts = (
        session.scalar(
            select(func.count())
            .select_from(Deneme)
            .where(Deneme.deneme_tarihi >= today, Deneme.skor.is_not(None))
        )
        or 0
    )
    uses, tokens = session.execute(
        select(func.count(), func.coalesce(func.sum(YzIstegi.belirtec_sayisi), 0)).where(
            YzIstegi.zaman >= today
        )
    ).one()
    rows = session.execute(
        select(Kullanici, Rol.rol_adi)
        .outerjoin(Rol, Rol.rol_id == Kullanici.rol_id)
        .order_by(Kullanici.kullanici_id)
        .offset((page - 1) * ACCOUNTS_PAGE_SIZE)
        .limit(ACCOUNTS_PAGE_SIZE + 1)
    ).all()
    return AdminDashboard(
        hesap_sayisi=count,
        bugunku_deneme=attempts,
        bugunku_yz_istegi=uses,
        bugunku_yz_belirteci=int(tokens),
        sonraki_sayfa=len(rows) > ACCOUNTS_PAGE_SIZE,
        hesaplar=[
            AdminAccount(
                kullanici_id=user.kullanici_id,
                ad_soyad=user.ad_soyad,
                rol=role,
                aktif=user.aktif_mi is not False,
            )
            for user, role in rows[:ACCOUNTS_PAGE_SIZE]
        ],
    )


def moderate_account(
    session: Session, actor_id: int, target_id: int, payload: AccountModeration
) -> AdminAccount:
    if actor_id == target_id:
        raise HTTPException(
            status_code=403, detail="Kendi rolünüzü veya durumunuzu değiştiremezsiniz."
        )
    if payload.rol is None and not payload.etkisizlestir:
        raise HTTPException(status_code=422, detail="Bir hesap değişikliği seçin.")

    rows = session.scalars(
        select(Kullanici)
        .where(Kullanici.kullanici_id.in_([actor_id, target_id]))
        .order_by(Kullanici.kullanici_id)
        .execution_options(populate_existing=True)
        .with_for_update()
    )
    locked = {user.kullanici_id: user for user in rows}
    actor, target = locked.get(actor_id), locked.get(target_id)
    actor_role = session.get(Rol, actor.rol_id) if actor and actor.rol_id is not None else None
    if (
        actor is None
        or actor.aktif_mi is False
        or actor_role is None
        or actor_role.rol_adi != "Yönetici"
    ):
        raise HTTPException(status_code=403, detail="Bu işlem için yetkiniz yok.")
    if target is None:
        raise HTTPException(status_code=404, detail="Hesap bulunamadı.")
    if target.silme_zamani is not None:
        raise HTTPException(status_code=409, detail="Hesap silinmek üzere işaretlendi.")
    if payload.rol is not None:
        role = session.scalar(select(Rol).where(Rol.rol_adi == payload.rol))
        if role is None:
            raise HTTPException(status_code=422, detail="Rol bulunamadı.")
        target.rol_id = role.rol_id
    else:
        role = session.get(Rol, target.rol_id) if target.rol_id is not None else None
    if payload.etkisizlestir:
        target.aktif_mi = False
        session.execute(
            update(YenilemeJetonu)
            .where(YenilemeJetonu.kullanici_id == target_id)
            .values(iptal_edildi_mi=True)
        )
    result = AdminAccount(
        kullanici_id=target_id,
        ad_soyad=target.ad_soyad,
        rol=role.rol_adi if role else None,
        aktif=target.aktif_mi is not False,
    )
    session.commit()
    return result
