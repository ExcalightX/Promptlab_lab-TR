from collections import defaultdict
from datetime import datetime

from fastapi import HTTPException
from sqlalchemy import func, select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from app.models import Alistirma, Deneme, Ders, Ilerleme, Kullanici, KullaniciRozeti, Modul, Rozet
from app.schemas.dashboard import (
    AttemptHistory,
    BadgeSummary,
    LessonProgress,
    ModuleProgress,
    StudentDashboard,
)

HISTORY_LIMIT = 50


def lock_account(session: Session, user_id: int) -> Kullanici:
    user = session.scalar(
        select(Kullanici)
        .where(Kullanici.kullanici_id == user_id)
        .execution_options(populate_existing=True)
        .with_for_update()
    )
    if user is None or user.aktif_mi is False:
        raise HTTPException(status_code=401, detail="Oturum gerekli.")
    return user


def update_score(session: Session, user: Kullanici) -> None:
    best_scores = (
        select(Deneme.alistirma_id, func.max(Deneme.skor).label("score"))
        .where(
            Deneme.kullanici_id == user.kullanici_id,
            Deneme.skor.is_not(None),
            Deneme.ornek_sonuc.is_(False),
        )
        .group_by(Deneme.alistirma_id)
        .subquery()
    )
    total = (
        session.scalar(
            select(func.sum(best_scores.c.score * func.coalesce(Alistirma.azami_puan, 100) // 100))
            .select_from(best_scores)
            .join(Alistirma, Alistirma.alistirma_id == best_scores.c.alistirma_id)
        )
        or 0
    )
    user.toplam_puan = max(user.toplam_puan or 0, int(total))
    eligible = (
        select(Kullanici.kullanici_id, Rozet.rozet_id)
        .select_from(Kullanici)
        .join(Rozet, Rozet.kosul_puani <= user.toplam_puan)
        .where(Kullanici.kullanici_id == user.kullanici_id)
    )
    session.execute(
        insert(KullaniciRozeti)
        .from_select(["kullanici_id", "rozet_id"], eligible)
        .on_conflict_do_nothing(index_elements=["kullanici_id", "rozet_id"])
    )


def update_lesson(
    session: Session, user: Kullanici, lesson: Ders, now: datetime, *, complete_empty: bool = False
) -> LessonProgress:
    state = session.scalar(
        select(Ilerleme).where(
            Ilerleme.kullanici_id == user.kullanici_id, Ilerleme.ders_id == lesson.ders_id
        )
    )
    tasks = (
        session.scalar(
            select(func.count(Alistirma.alistirma_id)).where(Alistirma.ders_id == lesson.ders_id)
        )
        or 0
    )
    attempted = (
        session.scalar(
            select(func.count(func.distinct(Deneme.alistirma_id)))
            .join(Alistirma, Alistirma.alistirma_id == Deneme.alistirma_id)
            .where(
                Alistirma.ders_id == lesson.ders_id,
                Deneme.kullanici_id == user.kullanici_id,
                Deneme.skor.is_not(None),
                Deneme.ornek_sonuc.is_(False),
            )
        )
        or 0
    )
    finished = attempted >= tasks if tasks else complete_empty
    if complete_empty and not finished:
        raise HTTPException(status_code=409, detail="Önce dersin alıştırmalarını değerlendirin.")
    if state is None:
        state = Ilerleme(kullanici_id=user.kullanici_id, ders_id=lesson.ders_id, durum="devam")
        session.add(state)
    if finished and state.durum != "tamamlandi":
        state.durum = "tamamlandi"
        state.tamamlanma_tarihi = now
    return LessonProgress(
        ders_id=lesson.ders_id,
        baslik=lesson.baslik,
        durum="tamamlandi" if state.durum == "tamamlandi" else "devam",
    )


def student_dashboard(session: Session, user: Kullanici) -> StudentDashboard:
    modules = session.scalars(
        select(Modul).where(Modul.yayinda_mi.is_(True)).order_by(Modul.sira_no, Modul.modul_id)
    ).all()
    by_module: dict[int, list[LessonProgress]] = defaultdict(list)
    if modules:
        lessons = session.execute(
            select(Ders, Ilerleme.durum)
            .outerjoin(
                Ilerleme,
                (Ilerleme.ders_id == Ders.ders_id) & (Ilerleme.kullanici_id == user.kullanici_id),
            )
            .where(Ders.modul_id.in_([module.modul_id for module in modules]))
            .order_by(Ders.sira_no, Ders.ders_id)
        )
        for lesson, state in lessons:
            if lesson.modul_id is not None:
                by_module[lesson.modul_id].append(
                    LessonProgress(
                        ders_id=lesson.ders_id, baslik=lesson.baslik, durum=state or "baslamadi"
                    )
                )
    overview = []
    for module in modules:
        lessons = by_module[module.modul_id]
        finished = sum(lesson.durum == "tamamlandi" for lesson in lessons)
        overview.append(
            ModuleProgress(
                modul_id=module.modul_id,
                baslik=module.baslik,
                dersler=lessons,
                yuzde=round(100 * finished / len(lessons)) if lessons else 0,
            )
        )
    badges = session.scalars(
        select(Rozet)
        .join(KullaniciRozeti)
        .where(KullaniciRozeti.kullanici_id == user.kullanici_id)
        .order_by(Rozet.kosul_puani, Rozet.rozet_id)
    )
    attempts = session.scalars(
        select(Deneme)
        .where(Deneme.kullanici_id == user.kullanici_id, Deneme.skor.is_not(None))
        .order_by(Deneme.deneme_tarihi.desc().nulls_last(), Deneme.deneme_id.desc())
        .limit(HISTORY_LIMIT)
    )
    return StudentDashboard(
        toplam_puan=user.toplam_puan or 0,
        moduller=overview,
        rozetler=[BadgeSummary.model_validate(badge, from_attributes=True) for badge in badges],
        denemeler=[AttemptHistory.model_validate(attempt) for attempt in attempts],
    )
