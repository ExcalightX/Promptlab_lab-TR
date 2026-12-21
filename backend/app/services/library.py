from collections import defaultdict

from fastapi import HTTPException
from sqlalchemy import exists, func, or_, select, text, update
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from app.models import Degerlendirme, Kategori, Prompt, PromptModerasyonu, PromptSikayeti
from app.schemas.library import (
    DecisionInput,
    ModerationItem,
    OwnedPrompt,
    PromptDetail,
    PromptPage,
    PromptSummary,
    RatingInput,
    RatingSummary,
    ReportInput,
    ShareInput,
)
from app.services.privacy import mask_personal_data, normalize_text

PAGE_SIZE = 20
REVIEW_TERMS = ("spam", "sahte belge", "kişisel veri listesi", "reklam bağlantısı")


def _has_personal_data(value: str) -> bool:
    return normalize_text(value) != mask_personal_data(value)


def _is_flagged(value: str) -> bool:
    folded = normalize_text(value).casefold()
    return _has_personal_data(value) or any(term in folded for term in REVIEW_TERMS)


def _check_personal_data(*values: str) -> None:
    if any(_has_personal_data(value) for value in values):
        raise HTTPException(status_code=422, detail="Kişisel veri içeren metin gönderilemez.")


def categories(session: Session) -> list[Kategori]:
    return list(session.scalars(select(Kategori).order_by(Kategori.ad, Kategori.kategori_id)))


def list_prompts(session: Session, search: str, category: int | None, page: int) -> PromptPage:
    query = select(Prompt).where(Prompt.durum == "yayinda")
    if category is not None:
        query = query.where(Prompt.kategori_id == category)
    if search.strip():
        needle = search.strip()
        query = query.where(
            or_(
                Prompt.baslik.icontains(needle, autoescape=True),
                Prompt.metin.icontains(needle, autoescape=True),
            )
        )
    rows = session.scalars(
        query.order_by(Prompt.prompt_id.desc()).offset((page - 1) * PAGE_SIZE).limit(PAGE_SIZE + 1)
    ).all()
    return PromptPage(
        kayitlar=[PromptSummary.model_validate(row) for row in rows[:PAGE_SIZE]],
        sonraki_sayfa=len(rows) > PAGE_SIZE,
    )


def _get_prompt(session: Session, prompt_id: int, *, public: bool, lock: bool = False) -> Prompt:
    query = select(Prompt).where(Prompt.prompt_id == prompt_id)
    if public:
        query = query.where(Prompt.durum == "yayinda")
    if lock:
        query = query.with_for_update()
    row = session.scalar(query)
    if row is None:
        raise HTTPException(status_code=404, detail="Prompt bulunamadı.")
    return row


def _rating(session: Session, prompt_id: int) -> RatingSummary:
    average, count = session.execute(
        select(func.avg(Degerlendirme.puan), func.count(Degerlendirme.puan)).where(
            Degerlendirme.prompt_id == prompt_id
        )
    ).one()
    return RatingSummary(ortalama=float(average) if average is not None else None, oy_sayisi=count)


def read_prompt(session: Session, prompt_id: int) -> PromptDetail:
    row = _get_prompt(session, prompt_id, public=True)
    comments = session.scalars(
        select(Degerlendirme.yorum)
        .where(Degerlendirme.prompt_id == prompt_id, Degerlendirme.yorum.is_not(None))
        .order_by(Degerlendirme.degerlendirme_id.desc())
        .limit(PAGE_SIZE)
    )
    return PromptDetail(
        **PromptSummary.model_validate(row).model_dump(),
        **_rating(session, prompt_id).model_dump(),
        metin=row.metin,
        yorumlar=[comment for comment in comments if comment and not _is_flagged(comment)],
    )


def share(session: Session, user_id: int, payload: ShareInput) -> OwnedPrompt:
    _check_personal_data(payload.baslik, payload.metin)
    if session.get(Kategori, payload.kategori_id) is None:
        raise HTTPException(status_code=404, detail="Kategori bulunamadı.")
    row = Prompt(**payload.model_dump(), kullanici_id=user_id, durum="beklemede")
    session.add(row)
    session.flush()
    result = OwnedPrompt(
        **PromptSummary.model_validate(row).model_dump(), durum=row.durum, gerekce=None
    )
    session.commit()
    return result


def own_prompts(session: Session, user_id: int, page: int) -> list[OwnedPrompt]:
    latest_reason = (
        select(PromptModerasyonu.gerekce)
        .where(PromptModerasyonu.prompt_id == Prompt.prompt_id)
        .order_by(PromptModerasyonu.moderasyon_id.desc())
        .limit(1)
        .scalar_subquery()
    )
    rows = session.execute(
        select(Prompt, latest_reason)
        .where(Prompt.kullanici_id == user_id)
        .order_by(Prompt.prompt_id.desc())
        .offset((page - 1) * PAGE_SIZE)
        .limit(PAGE_SIZE)
    )
    return [
        OwnedPrompt(
            **PromptSummary.model_validate(row).model_dump(), durum=row.durum, gerekce=reason
        )
        for row, reason in rows
    ]


def rate(session: Session, user_id: int, prompt_id: int, payload: RatingInput) -> RatingSummary:
    _get_prompt(session, prompt_id, public=True, lock=True)
    if payload.yorum and _is_flagged(payload.yorum):
        raise HTTPException(status_code=422, detail="Yorum içerik taramasından geçmedi.")
    values = payload.model_dump()
    session.execute(
        insert(Degerlendirme)
        .values(prompt_id=prompt_id, kullanici_id=user_id, **values)
        .on_conflict_do_update(constraint="uq_degerlendirmeler_prompt_kullanici", set_=values)
    )
    result = _rating(session, prompt_id)
    session.commit()
    return result


def report(session: Session, user_id: int, prompt_id: int, payload: ReportInput) -> None:
    _get_prompt(session, prompt_id, public=True, lock=True)
    session.execute(
        insert(PromptSikayeti)
        .values(prompt_id=prompt_id, kullanici_id=user_id, neden=payload.neden)
        .on_conflict_do_nothing(
            index_elements=["prompt_id", "kullanici_id"],
            index_where=text("cozuldu_mu = false"),
        )
    )
    session.commit()


def moderation_queue(session: Session, page: int) -> list[ModerationItem]:
    has_reports = exists().where(
        PromptSikayeti.prompt_id == Prompt.prompt_id, PromptSikayeti.cozuldu_mu.is_(False)
    )
    rows = session.scalars(
        select(Prompt)
        .where(or_(Prompt.durum == "beklemede", has_reports))
        .order_by(Prompt.prompt_id)
        .offset((page - 1) * PAGE_SIZE)
        .limit(PAGE_SIZE)
    ).all()
    reasons: dict[int, list[str]] = defaultdict(list)
    for prompt_id, reason in session.execute(
        select(PromptSikayeti.prompt_id, PromptSikayeti.neden)
        .where(
            PromptSikayeti.prompt_id.in_([row.prompt_id for row in rows]),
            PromptSikayeti.cozuldu_mu.is_(False),
        )
        .distinct()
    ):
        reasons[prompt_id].append(reason)
    return [
        ModerationItem(
            **PromptSummary.model_validate(row).model_dump(),
            metin=row.metin,
            durum=row.durum,
            tarama_uyarisi=_is_flagged(f"{row.baslik}\n{row.metin}"),
            sikayetler=sorted(reasons[row.prompt_id]),
        )
        for row in rows
    ]


def decide(session: Session, user_id: int, prompt_id: int, payload: DecisionInput) -> None:
    row = _get_prompt(session, prompt_id, public=False, lock=True)
    if payload.karar == "yayinda":
        _check_personal_data(row.baslik, row.metin)
    if payload.gerekce:
        _check_personal_data(payload.gerekce)
    row.durum = payload.karar
    session.add(
        PromptModerasyonu(prompt_id=prompt_id, kullanici_id=user_id, **payload.model_dump())
    )
    session.execute(
        update(PromptSikayeti).where(PromptSikayeti.prompt_id == prompt_id).values(cozuldu_mu=True)
    )
    session.commit()
