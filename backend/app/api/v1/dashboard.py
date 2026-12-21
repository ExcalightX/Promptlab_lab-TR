from typing import Annotated

from fastapi import APIRouter, Depends, Query, Response
from fastapi.encoders import jsonable_encoder
from fastapi.responses import JSONResponse

from app.api.deps import Clock, CurrentUser, DbSession, require_role
from app.api.v1.learning import ResourceId
from app.core.security import REFRESH_COOKIE_NAME, REFRESH_COOKIE_PATH
from app.models import Kullanici
from app.schemas.auth import UserPublic
from app.schemas.dashboard import (
    AccountDeletion,
    AccountModeration,
    AccountUpdate,
    AdminAccount,
    AdminDashboard,
    InstructorSummary,
    LessonProgress,
    PasswordConfirmation,
    ProgressInput,
    StudentDashboard,
)
from app.services import account_rights, dashboard, progress
from app.services.learning import get_lesson

router = APIRouter(tags=["panolar ve hesap hakları"])
Student = Annotated[Kullanici, Depends(require_role("Öğrenci"))]
Instructor = Annotated[Kullanici, Depends(require_role("Eğitmen", "Yönetici"))]
Admin = Annotated[Kullanici, Depends(require_role("Yönetici"))]


@router.get("/panolar/ogrenci", response_model=StudentDashboard)
def student_panel(user: Student, session: DbSession) -> StudentDashboard:
    return progress.student_dashboard(session, user)


@router.put("/dersler/{lesson_id}/ilerleme", response_model=LessonProgress)
def set_lesson_progress(
    lesson_id: ResourceId,
    payload: ProgressInput,
    user: Student,
    session: DbSession,
    clock: Clock,
) -> LessonProgress:
    account = progress.lock_account(session, user.kullanici_id)
    lesson = get_lesson(session, lesson_id)
    result = progress.update_lesson(
        session, account, lesson, clock(), complete_empty=payload.tamamla
    )
    session.commit()
    return result


@router.get("/panolar/egitmen", response_model=list[InstructorSummary])
def instructor_panel(_: Instructor, session: DbSession) -> list[InstructorSummary]:
    return dashboard.instructor_summary(session)


@router.get("/panolar/yonetici", response_model=AdminDashboard)
def admin_panel(
    _: Admin, session: DbSession, clock: Clock, sayfa: Annotated[int, Query(ge=1, le=10000)] = 1
) -> AdminDashboard:
    return dashboard.admin_dashboard(session, clock(), sayfa)


@router.patch("/panolar/yonetici/hesaplar/{user_id}", response_model=AdminAccount)
def change_account(
    user_id: ResourceId, payload: AccountModeration, actor: Admin, session: DbSession
) -> AdminAccount:
    return dashboard.moderate_account(session, actor.kullanici_id, user_id, payload)


@router.get("/me/veriler")
def download_account(user: CurrentUser, session: DbSession) -> JSONResponse:
    return JSONResponse(
        jsonable_encoder(account_rights.export_account(session, user)),
        headers={
            "Content-Disposition": 'attachment; filename="promptlab-verilerim.json"',
            "Cache-Control": "no-store",
        },
    )


@router.patch("/me", response_model=UserPublic)
def update_account(
    payload: AccountUpdate, user: CurrentUser, session: DbSession, clock: Clock
) -> UserPublic:
    return account_rights.correct_account(session, user.kullanici_id, payload, clock())


@router.post("/me/silme-talebi", response_model=AccountDeletion, status_code=202)
def delete_account(
    payload: PasswordConfirmation,
    response: Response,
    user: CurrentUser,
    session: DbSession,
    clock: Clock,
) -> AccountDeletion:
    result = account_rights.request_deletion(
        session, user.kullanici_id, payload.mevcut_sifre, clock()
    )
    response.delete_cookie(REFRESH_COOKIE_NAME, path=REFRESH_COOKIE_PATH, httponly=True)
    return result
