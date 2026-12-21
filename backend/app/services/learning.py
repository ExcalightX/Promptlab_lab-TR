from fastapi import HTTPException
from pydantic import BaseModel, ValidationError
from sqlalchemy import Select, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models import Alistirma, Ders, IcerikDegisikligi, Modul
from app.schemas.learning import (
    ExerciseDetail,
    ExerciseSummary,
    LessonDetail,
    LessonSummary,
    Level,
    ModuleDetail,
    ModuleSummary,
)


def list_modules(session: Session, level: Level | None, *, published: bool) -> list[Modul]:
    query = select(Modul).order_by(Modul.sira_no, Modul.modul_id)
    if published:
        query = query.where(Modul.yayinda_mi.is_(True))
    if level is not None:
        query = query.where(Modul.seviye == level)
    return list(session.scalars(query))


def _read[Content: (Modul, Ders, Alistirma)](
    session: Session, query: Select[tuple[Content]]
) -> Content:
    resource = session.scalar(query)
    if resource is None:
        raise HTTPException(status_code=404, detail="İçerik bulunamadı.")
    return resource


def get_module(session: Session, module_id: int, *, published: bool = True) -> Modul:
    query = select(Modul).where(Modul.modul_id == module_id)
    if published:
        query = query.where(Modul.yayinda_mi.is_(True))
    return _read(session, query)


def get_lesson(session: Session, lesson_id: int, *, published: bool = True) -> Ders:
    query = select(Ders).where(Ders.ders_id == lesson_id)
    if published:
        query = query.join(Modul).where(Modul.yayinda_mi.is_(True))
    return _read(session, query)


def get_exercise(session: Session, exercise_id: int, *, published: bool = True) -> Alistirma:
    query = select(Alistirma).where(Alistirma.alistirma_id == exercise_id)
    if published:
        query = query.join(Ders).join(Modul).where(Modul.yayinda_mi.is_(True))
    return _read(session, query)


def exercise_detail(exercise: Alistirma) -> ExerciseDetail:
    summary = ExerciseSummary.model_validate(exercise).model_dump()
    try:
        return ExerciseDetail(**summary, ders_id=exercise.ders_id, kriterler=exercise.kriterler)
    except ValidationError:
        # Faz 5 öncesindeki JSONB kayıtları serbest biçimde yazılabiliyordu.
        return ExerciseDetail(**summary, ders_id=exercise.ders_id, kriterler=[])


def module_detail(session: Session, module: Modul) -> ModuleDetail:
    lessons = session.scalars(
        select(Ders).where(Ders.modul_id == module.modul_id).order_by(Ders.sira_no, Ders.ders_id)
    )
    return ModuleDetail(
        **ModuleSummary.model_validate(module).model_dump(),
        dersler=[LessonSummary.model_validate(lesson) for lesson in lessons],
    )


def lesson_detail(session: Session, lesson: Ders) -> LessonDetail:
    exercises = session.scalars(
        select(Alistirma)
        .where(Alistirma.ders_id == lesson.ders_id)
        .order_by(Alistirma.alistirma_id)
    )
    return LessonDetail(
        **LessonSummary.model_validate(lesson).model_dump(),
        modul_id=lesson.modul_id,
        icerik=lesson.icerik,
        gorsel_yolu=lesson.gorsel_yolu,
        gorsel_alternatif_metni=lesson.gorsel_alternatif_metni,
        alistirmalar=[ExerciseSummary.model_validate(exercise) for exercise in exercises],
    )


def save_content[Content: (Modul, Ders, Alistirma)](
    session: Session,
    resource: Content,
    actor_id: int,
    *,
    created: bool = False,
    deleted: bool = False,
) -> Content:
    try:
        if deleted:
            session.delete(resource)
        else:
            session.add(resource)
        session.flush()

        if isinstance(resource, Modul):
            kind, resource_id = "modul", resource.modul_id
        elif isinstance(resource, Ders):
            kind, resource_id = "ders", resource.ders_id
        else:
            kind, resource_id = "alistirma", resource.alistirma_id

        action = "silindi" if deleted else "olusturuldu" if created else "guncellendi"
        session.add(
            IcerikDegisikligi(
                kullanici_id=actor_id, kaynak=kind, kaynak_id=resource_id, islem=action
            )
        )
        session.commit()
    except IntegrityError as error:
        session.rollback()
        if getattr(error.orig, "sqlstate", None) != "23503":
            raise
        message = (
            "Bağlı denemeler bulunduğu için içerik silinemedi."
            if deleted
            else "Bağlı içerik bulunamadı."
        )
        raise HTTPException(status_code=409, detail=message) from None
    return resource


def update_content[Content: (Modul, Ders, Alistirma)](
    session: Session, resource: Content, payload: BaseModel, actor_id: int
) -> Content:
    for key, value in payload.model_dump().items():
        setattr(resource, key, value)
    return save_content(session, resource, actor_id)
