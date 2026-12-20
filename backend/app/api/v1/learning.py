from typing import Annotated

from fastapi import APIRouter, Depends, Path

from app.api.deps import DbSession, require_role
from app.models import Alistirma, Ders, Kullanici, Modul
from app.schemas.learning import (
    ExerciseDetail,
    ExerciseInput,
    LessonDetail,
    LessonInput,
    Level,
    ModuleDetail,
    ModuleInput,
    ModuleSummary,
)
from app.services import learning

learning_access = require_role("Öğrenci", "Eğitmen", "Yönetici")
editor_access = require_role("Eğitmen", "Yönetici")
Editor = Annotated[Kullanici, Depends(editor_access)]
ResourceId = Annotated[int, Path(gt=0, le=2147483647)]

router = APIRouter(tags=["öğrenme"], dependencies=[Depends(learning_access)])
management = APIRouter(
    prefix="/icerik-yonetimi", tags=["içerik yönetimi"], dependencies=[Depends(editor_access)]
)


@router.get("/moduller", response_model=list[ModuleSummary])
def list_modules(session: DbSession, seviye: Level | None = None) -> list[Modul]:
    return learning.list_modules(session, seviye, published=True)


@router.get("/moduller/{resource_id}", response_model=ModuleDetail)
def read_module(resource_id: ResourceId, session: DbSession) -> ModuleDetail:
    return learning.module_detail(session, learning.get_module(session, resource_id))


@router.get("/dersler/{resource_id}", response_model=LessonDetail)
def read_lesson(resource_id: ResourceId, session: DbSession) -> LessonDetail:
    return learning.lesson_detail(session, learning.get_lesson(session, resource_id))


@router.get("/alistirmalar/{resource_id}", response_model=ExerciseDetail)
def read_exercise(resource_id: ResourceId, session: DbSession) -> ExerciseDetail:
    return learning.exercise_detail(learning.get_exercise(session, resource_id))


@management.get("/moduller", response_model=list[ModuleSummary])
def list_managed_modules(session: DbSession, seviye: Level | None = None) -> list[Modul]:
    return learning.list_modules(session, seviye, published=False)


@management.get("/moduller/{resource_id}", response_model=ModuleDetail)
def read_managed_module(resource_id: ResourceId, session: DbSession) -> ModuleDetail:
    return learning.module_detail(
        session, learning.get_module(session, resource_id, published=False)
    )


@management.get("/dersler/{resource_id}", response_model=LessonDetail)
def read_managed_lesson(resource_id: ResourceId, session: DbSession) -> LessonDetail:
    return learning.lesson_detail(
        session, learning.get_lesson(session, resource_id, published=False)
    )


@management.get("/alistirmalar/{resource_id}", response_model=ExerciseDetail)
def read_managed_exercise(resource_id: ResourceId, session: DbSession) -> ExerciseDetail:
    return learning.exercise_detail(learning.get_exercise(session, resource_id, published=False))


@management.post("/moduller", response_model=ModuleSummary, status_code=201)
def create_module(payload: ModuleInput, session: DbSession, editor: Editor) -> Modul:
    return learning.save_content(
        session, Modul(**payload.model_dump()), editor.kullanici_id, created=True
    )


@management.put("/moduller/{resource_id}", response_model=ModuleSummary)
def update_module(
    resource_id: ResourceId, payload: ModuleInput, session: DbSession, editor: Editor
) -> Modul:
    return learning.update_content(
        session,
        learning.get_module(session, resource_id, published=False),
        payload,
        editor.kullanici_id,
    )


@management.delete("/moduller/{resource_id}", status_code=204)
def delete_module(resource_id: ResourceId, session: DbSession, editor: Editor) -> None:
    resource = learning.get_module(session, resource_id, published=False)
    learning.save_content(session, resource, editor.kullanici_id, deleted=True)


@management.post("/dersler", response_model=LessonDetail, status_code=201)
def create_lesson(payload: LessonInput, session: DbSession, editor: Editor) -> LessonDetail:
    learning.get_module(session, payload.modul_id, published=False)
    lesson = learning.save_content(
        session, Ders(**payload.model_dump()), editor.kullanici_id, created=True
    )
    return learning.lesson_detail(session, lesson)


@management.put("/dersler/{resource_id}", response_model=LessonDetail)
def update_lesson(
    resource_id: ResourceId, payload: LessonInput, session: DbSession, editor: Editor
) -> LessonDetail:
    lesson = learning.get_lesson(session, resource_id, published=False)
    learning.get_module(session, payload.modul_id, published=False)
    learning.update_content(session, lesson, payload, editor.kullanici_id)
    return learning.lesson_detail(session, lesson)


@management.delete("/dersler/{resource_id}", status_code=204)
def delete_lesson(resource_id: ResourceId, session: DbSession, editor: Editor) -> None:
    resource = learning.get_lesson(session, resource_id, published=False)
    learning.save_content(session, resource, editor.kullanici_id, deleted=True)


@management.post("/alistirmalar", response_model=ExerciseDetail, status_code=201)
def create_exercise(payload: ExerciseInput, session: DbSession, editor: Editor) -> Alistirma:
    learning.get_lesson(session, payload.ders_id, published=False)
    return learning.save_content(
        session, Alistirma(**payload.model_dump()), editor.kullanici_id, created=True
    )


@management.put("/alistirmalar/{resource_id}", response_model=ExerciseDetail)
def update_exercise(
    resource_id: ResourceId, payload: ExerciseInput, session: DbSession, editor: Editor
) -> Alistirma:
    exercise = learning.get_exercise(session, resource_id, published=False)
    learning.get_lesson(session, payload.ders_id, published=False)
    return learning.update_content(session, exercise, payload, editor.kullanici_id)


@management.delete("/alistirmalar/{resource_id}", status_code=204)
def delete_exercise(resource_id: ResourceId, session: DbSession, editor: Editor) -> None:
    resource = learning.get_exercise(session, resource_id, published=False)
    learning.save_content(session, resource, editor.kullanici_id, deleted=True)
