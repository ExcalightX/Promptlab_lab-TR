from typing import Annotated

from fastapi import APIRouter, Depends, Query

from app.api.deps import DbSession, require_role
from app.api.v1.learning import ResourceId
from app.models import Kategori, Kullanici
from app.schemas.library import (
    Category,
    DecisionInput,
    ModerationItem,
    OwnedPrompt,
    PromptDetail,
    PromptPage,
    RatingInput,
    RatingSummary,
    ReportInput,
    ShareInput,
)
from app.services import library

router = APIRouter(prefix="/kutuphane", tags=["prompt kütüphanesi"])
Member = Annotated[Kullanici, Depends(require_role("Öğrenci", "Eğitmen", "Yönetici"))]
Moderator = Annotated[Kullanici, Depends(require_role("Yönetici"))]
Page = Annotated[int, Query(ge=1, le=10000)]


@router.get("/kategoriler", response_model=list[Category])
def categories(session: DbSession) -> list[Kategori]:
    return library.categories(session)


@router.get("/promptlar", response_model=PromptPage)
def list_prompts(
    session: DbSession,
    q: Annotated[str, Query(max_length=100)] = "",
    kategori_id: Annotated[int | None, Query(gt=0, le=2147483647)] = None,
    sayfa: Page = 1,
) -> PromptPage:
    return library.list_prompts(session, q, kategori_id, sayfa)


@router.get("/promptlar/{prompt_id}", response_model=PromptDetail)
def read_prompt(prompt_id: ResourceId, session: DbSession) -> PromptDetail:
    return library.read_prompt(session, prompt_id)


@router.get("/paylasimlarim", response_model=list[OwnedPrompt])
def own_prompts(user: Member, session: DbSession, sayfa: Page = 1) -> list[OwnedPrompt]:
    return library.own_prompts(session, user.kullanici_id, sayfa)


@router.post("/promptlar", response_model=OwnedPrompt, status_code=201)
def share(payload: ShareInput, user: Member, session: DbSession) -> OwnedPrompt:
    return library.share(session, user.kullanici_id, payload)


@router.put("/promptlar/{prompt_id}/puan", response_model=RatingSummary)
def rate(
    prompt_id: ResourceId, payload: RatingInput, user: Member, session: DbSession
) -> RatingSummary:
    return library.rate(session, user.kullanici_id, prompt_id, payload)


@router.put("/promptlar/{prompt_id}/sikayet", status_code=204)
def report(prompt_id: ResourceId, payload: ReportInput, user: Member, session: DbSession) -> None:
    library.report(session, user.kullanici_id, prompt_id, payload)


@router.get("/moderasyon", response_model=list[ModerationItem])
def moderation_queue(_: Moderator, session: DbSession, sayfa: Page = 1) -> list[ModerationItem]:
    return library.moderation_queue(session, sayfa)


@router.put("/moderasyon/{prompt_id}", status_code=204)
def decide(
    prompt_id: ResourceId, payload: DecisionInput, user: Moderator, session: DbSession
) -> None:
    library.decide(session, user.kullanici_id, prompt_id, payload)
