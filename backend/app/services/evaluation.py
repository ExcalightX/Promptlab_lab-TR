from collections.abc import Callable
from datetime import UTC, datetime, timedelta

from fastapi import HTTPException
from pydantic import ValidationError
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import Deneme, Rol, YzIstegi
from app.schemas.evaluation import AttemptQuota, AttemptResult, Rubric
from app.services.ai_provider import AIProvider, ProviderError, evaluate_prompt
from app.services.learning import get_exercise, get_lesson
from app.services.privacy import mask_personal_data
from app.services.progress import lock_account, update_lesson, update_score

MINUTE_LIMIT = 10
DAILY_LIMIT = 5


def _midnight(now: datetime) -> datetime:
    return now.replace(hour=0, minute=0, second=0, microsecond=0)


def quota(session: Session, user_id: int, exercise_id: int, now: datetime) -> AttemptQuota:
    used = (
        session.scalar(
            select(func.count())
            .select_from(Deneme)
            .where(
                Deneme.kullanici_id == user_id,
                Deneme.alistirma_id == exercise_id,
                Deneme.deneme_tarihi >= _midnight(now),
                Deneme.skor.is_not(None),
            )
        )
        or 0
    )
    return AttemptQuota(
        kalan_hak=max(0, DAILY_LIMIT - used),
        yenilenme_zamani=(_midnight(now) + timedelta(days=1)).replace(tzinfo=UTC),
    )


def submit(
    session: Session,
    user_id: int,
    exercise_id: int,
    prompt: str,
    providers: tuple[AIProvider, ...],
    clock: Callable[[], datetime],
) -> AttemptResult:
    user = lock_account(session, user_id)
    exercise = get_exercise(session, exercise_id)
    try:
        rubric = Rubric(kriterler=exercise.kriterler)
    except ValidationError:
        raise HTTPException(status_code=409, detail="Alıştırma ölçütleri hazır değil.") from None
    if not providers:
        raise HTTPException(status_code=503, detail="Değerlendirme servisi hazır değil.")

    now = clock()
    remaining = quota(session, user_id, exercise_id, now)
    if remaining.kalan_hak == 0:
        raise HTTPException(
            status_code=429,
            detail="Bu alıştırmanın günlük deneme hakkı doldu.",
            headers={
                "Retry-After": str(
                    max(
                        1,
                        int(
                            (remaining.yenilenme_zamani.replace(tzinfo=None) - now).total_seconds()
                        ),
                    )
                )
            },
        )
    timestamps = session.scalars(
        select(YzIstegi.zaman)
        .where(YzIstegi.kullanici_id == user_id, YzIstegi.zaman > now - timedelta(minutes=1))
        .order_by(YzIstegi.zaman)
        .limit(MINUTE_LIMIT)
    ).all()
    if len(timestamps) >= MINUTE_LIMIT:
        retry_at = timestamps[0] + timedelta(minutes=1)
        raise HTTPException(
            status_code=429,
            detail="Çok fazla değerlendirme isteği gönderildi.",
            headers={"Retry-After": str(max(1, int((retry_at - now).total_seconds())))},
        )

    usage = YzIstegi(kullanici_id=user_id, zaman=now)
    session.add(usage)
    masked = mask_personal_data(prompt)
    try:
        result, response = evaluate_prompt(
            providers, exercise.gorev_metni, rubric.kriterler, masked
        )
    except ProviderError:
        session.commit()
        raise HTTPException(
            status_code=503,
            detail="Geri bildirim alınamadı. Deneme hakkınız duruyor. Tekrar deneyebilirsiniz.",
        ) from None

    usage.belirtec_sayisi = response.tokens
    attempt = Deneme(
        kullanici_id=user_id,
        alistirma_id=exercise_id,
        prompt_metni=masked,
        skor=result.puan,
        geri_bildirim=result.model_dump_json(),
        deneme_tarihi=now,
        ornek_sonuc=response.demo,
    )
    session.add(attempt)
    session.flush()
    role = session.get(Rol, user.rol_id) if user.rol_id is not None else None
    if role is not None and role.rol_adi == "Öğrenci" and not response.demo:
        if exercise.ders_id is not None:
            update_lesson(
                session, user, get_lesson(session, exercise.ders_id, published=False), now
            )
        update_score(session, user)
    output = AttemptResult(
        **result.model_dump(),
        deneme_id=attempt.deneme_id,
        ornek_sonuc=response.demo,
        kalan_hak=remaining.kalan_hak - 1,
        yenilenme_zamani=remaining.yenilenme_zamani,
    )
    session.commit()
    return output


def appeal(session: Session, user_id: int, attempt_id: int, now: datetime) -> None:
    attempt = session.scalar(select(Deneme).where(Deneme.deneme_id == attempt_id).with_for_update())
    if attempt is None or attempt.skor is None:
        raise HTTPException(status_code=404, detail="Deneme bulunamadı.")
    if attempt.kullanici_id != user_id:
        raise HTTPException(status_code=403, detail="Bu deneme size ait değil.")
    if attempt.itiraz_zamani is None:
        attempt.itiraz_zamani = now
    session.commit()
