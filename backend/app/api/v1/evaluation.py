from typing import Annotated

from fastapi import APIRouter, Depends, Path, Request

from app.api.deps import Clock, DbSession, require_role
from app.api.v1.learning import ResourceId
from app.models import Kullanici
from app.schemas.evaluation import AttemptInput, AttemptQuota, AttemptResult
from app.services import evaluation
from app.services.learning import get_exercise

router = APIRouter(tags=["değerlendirme"])
Participant = Annotated[Kullanici, Depends(require_role("Öğrenci", "Eğitmen"))]
AttemptId = Annotated[int, Path(gt=0, le=9223372036854775807)]


@router.get("/alistirmalar/{exercise_id}/deneme-hakki", response_model=AttemptQuota)
def read_quota(
    exercise_id: ResourceId, user: Participant, session: DbSession, clock: Clock
) -> AttemptQuota:
    get_exercise(session, exercise_id)
    return evaluation.quota(session, user.kullanici_id, exercise_id, clock())


@router.post("/alistirmalar/{exercise_id}/denemeler", response_model=AttemptResult, status_code=201)
def submit_attempt(
    exercise_id: ResourceId,
    payload: AttemptInput,
    request: Request,
    user: Participant,
    session: DbSession,
    clock: Clock,
) -> AttemptResult:
    return evaluation.submit(
        session,
        user.kullanici_id,
        exercise_id,
        payload.prompt,
        request.app.state.ai_providers,
        clock,
    )


@router.put("/denemeler/{attempt_id}/itiraz", status_code=204)
def appeal_attempt(
    attempt_id: AttemptId, user: Participant, session: DbSession, clock: Clock
) -> None:
    evaluation.appeal(session, user.kullanici_id, attempt_id, clock())
