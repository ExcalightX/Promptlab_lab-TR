from collections.abc import Iterator
from typing import Any

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select, text
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session

from app.core.security import create_access_token, utc_now
from app.db.learning_seed import seed_learning
from app.db.seed import seed
from app.main import create_app
from app.models import Alistirma, Deneme, Ders, IcerikDegisikligi, Kullanici, Modul, Rol
from tests.conftest import TEST_SECRET, make_settings, require_test_database_url

API = "/api/v1"
MANAGE = f"{API}/icerik-yonetimi"
MODULE = {"baslik": "Örnek modül", "seviye": "orta", "sira_no": 2}
LESSON = {"baslik": "Örnek ders", "icerik": "Örnek ders metni", "sira_no": 1}
EXERCISE = {
    "gorev_metni": "Bir görev tarif edin.",
    "kriterler": [
        {"anahtar": "gorev", "ad": "Görev", "aciklama": "Görev açık olmalı.", "agirlik": 100}
    ],
    "zorluk": 1,
}
TRUNCATE = text("TRUNCATE roller, moduller RESTART IDENTITY CASCADE")


@pytest.fixture
def learning_env(db_engine: Engine) -> Iterator[tuple[TestClient, dict[str, dict[str, str]]]]:
    with db_engine.begin() as connection:
        connection.execute(TRUNCATE)
    headers = {}
    with Session(db_engine) as session:
        seed(session)
        for role in session.scalars(select(Rol)):
            user = Kullanici(
                rol_id=role.rol_id,
                ad_soyad="Sahte Kullanıcı",
                eposta=f"sahte-{role.rol_id}@example.com",
                sifre_hash="sahte-bcrypt-hash",
                kvkk_onay_tarihi=utc_now(),
            )
            session.add(user)
            session.flush()
            token = create_access_token(subject=str(user.kullanici_id), secret=TEST_SECRET)
            headers[role.rol_adi] = {"Authorization": f"Bearer {token}"}
        session.commit()
    app = create_app(make_settings(database_url=require_test_database_url()))
    with TestClient(app) as client:
        yield client, headers


def _create(
    client: TestClient, headers: dict[str, str], resource: str, payload: dict[str, Any], key: str
) -> int:
    response = client.post(f"{MANAGE}/{resource}", json=payload, headers=headers)
    assert response.status_code == 201, response.json()
    return response.json()[key]


@pytest.mark.parametrize("role", ["Eğitmen", "Yönetici"])
def test_content_crud_and_visibility(
    learning_env: tuple[TestClient, dict[str, dict[str, str]]], db_engine: Engine, role: str
) -> None:
    client, headers = learning_env
    editor, student = headers[role], headers["Öğrenci"]
    module_id = _create(client, editor, "moduller", MODULE, "modul_id")
    lesson_payload = {**LESSON, "modul_id": module_id}
    lesson_id = _create(client, editor, "dersler", lesson_payload, "ders_id")
    exercise_payload = {**EXERCISE, "ders_id": lesson_id}
    exercise_id = _create(client, editor, "alistirmalar", exercise_payload, "alistirma_id")
    paths = (f"moduller/{module_id}", f"dersler/{lesson_id}", f"alistirmalar/{exercise_id}")

    for path in paths:
        assert client.get(f"{API}/{path}", headers=student).status_code == 404
        assert client.get(f"{MANAGE}/{path}", headers=editor).status_code == 200
        assert client.get(f"{MANAGE}/{path}", headers=student).status_code == 403

    for path, payload in zip(
        paths,
        (
            {**MODULE, "yayinda_mi": True},
            {**lesson_payload, "baslik": "Yeni ders başlığı"},
            {**exercise_payload, "zorluk": 3},
        ),
        strict=True,
    ):
        assert client.put(f"{MANAGE}/{path}", json=payload, headers=editor).status_code == 200

    response = client.get(f"{API}/moduller?seviye=orta", headers=student)
    assert [item["modul_id"] for item in response.json()] == [module_id]
    assert (
        client.get(f"{API}/{paths[0]}", headers=student).json()["dersler"][0]["ders_id"]
        == lesson_id
    )
    assert client.get(f"{API}/{paths[1]}", headers=student).json()["baslik"] == "Yeni ders başlığı"
    assert client.get(f"{API}/{paths[2]}", headers=student).json()["zorluk"] == 3

    assert client.put(f"{MANAGE}/{paths[0]}", json=MODULE, headers=editor).status_code == 200
    assert client.get(f"{API}/{paths[2]}", headers=student).status_code == 404
    for path in reversed(paths):
        assert client.delete(f"{MANAGE}/{path}", headers=editor).status_code == 204
        assert client.get(f"{MANAGE}/{path}", headers=editor).status_code == 404

    with Session(db_engine) as session:
        changes = session.scalars(select(IcerikDegisikligi)).all()
        assert len(changes) == 10
        assert {row.islem for row in changes} == {"olusturuldu", "guncellendi", "silindi"}
        assert all(row.kullanici_id is not None and row.zaman is not None for row in changes)


@pytest.mark.parametrize(
    ("method", "path"),
    [
        ("GET", "/moduller?seviye=bilinmeyen"),
        ("GET", "/moduller/0"),
        ("GET", "/dersler/0"),
        ("GET", "/alistirmalar/0"),
        ("GET", "/icerik-yonetimi/moduller?seviye=bilinmeyen"),
        *[
            (method, f"/icerik-yonetimi/{resource}{suffix}")
            for resource in ("moduller", "dersler", "alistirmalar")
            for method, suffix in (("POST", ""), ("PUT", "/0"), ("DELETE", "/0"), ("GET", "/0"))
        ],
    ],
)
def test_endpoint_auth_and_validation(
    learning_env: tuple[TestClient, dict[str, dict[str, str]]], method: str, path: str
) -> None:
    client, headers = learning_env
    endpoint = f"{API}{path}"
    assert client.request(method, endpoint, json={}).status_code == 401
    if path.startswith("/icerik-yonetimi"):
        assert (
            client.request(method, endpoint, json={}, headers=headers["Öğrenci"]).status_code == 403
        )
    assert client.request(method, endpoint, json={}, headers=headers["Eğitmen"]).status_code == 422


def test_validation_and_attempt_delete_conflict(
    learning_env: tuple[TestClient, dict[str, dict[str, str]]], db_engine: Engine
) -> None:
    client, headers = learning_env
    editor = headers["Eğitmen"]
    module_id = _create(client, editor, "moduller", MODULE, "modul_id")
    lesson = {**LESSON, "modul_id": module_id}
    assert (
        client.post(
            f"{MANAGE}/dersler",
            json={**lesson, "gorsel_yolu": "/ders-gorselleri/ornek.png"},
            headers=editor,
        ).status_code
        == 422
    )
    assert (
        client.post(
            f"{MANAGE}/dersler", json={**lesson, "modul_id": 9999}, headers=editor
        ).status_code
        == 404
    )
    lesson_id = _create(client, editor, "dersler", lesson, "ders_id")
    exercise = {**EXERCISE, "ders_id": lesson_id}
    assert (
        client.post(
            f"{MANAGE}/alistirmalar",
            json={**exercise, "kriterler": EXERCISE["kriterler"] * 2},
            headers=editor,
        ).status_code
        == 422
    )
    exercise_id = _create(client, editor, "alistirmalar", exercise, "alistirma_id")
    with Session(db_engine) as session:
        session.add(Deneme(alistirma_id=exercise_id, prompt_metni="Kurgusal deneme"))
        session.commit()
    assert client.delete(f"{MANAGE}/moduller/{module_id}", headers=editor).status_code == 409
    assert client.get(f"{MANAGE}/alistirmalar/{exercise_id}", headers=editor).status_code == 200
    with Session(db_engine) as session:
        assert len(session.scalars(select(IcerikDegisikligi)).all()) == 3


def test_learning_seed_preserves_content_without_duplicates(db_session: Session) -> None:
    db_session.execute(TRUNCATE)
    seed_learning(db_session)
    db_session.flush()
    module = db_session.scalars(select(Modul)).one()
    module.yayinda_mi = False
    db_session.flush()
    seed_learning(db_session)
    db_session.flush()
    assert db_session.scalars(select(Modul)).one().yayinda_mi is False
    assert len(db_session.scalars(select(Ders)).all()) == 2
    assert len(db_session.scalars(select(Alistirma)).all()) == 2
    assert db_session.scalar(select(Kullanici)) is None
    db_session.rollback()


def test_legacy_exercise_remains_readable(
    learning_env: tuple[TestClient, dict[str, dict[str, str]]], db_engine: Engine
) -> None:
    client, headers = learning_env
    editor = headers["Eğitmen"]
    module_id = _create(client, editor, "moduller", {**MODULE, "yayinda_mi": True}, "modul_id")
    lesson_id = _create(client, editor, "dersler", {**LESSON, "modul_id": module_id}, "ders_id")
    with Session(db_engine) as session:
        row = Alistirma(ders_id=lesson_id, gorev_metni="Eski görev", kriterler={"olcut": "aciklik"})
        session.add(row)
        session.flush()
        exercise_id = row.alistirma_id
        session.commit()
    response = client.get(f"{API}/alistirmalar/{exercise_id}", headers=headers["Öğrenci"])
    assert response.status_code == 200
    assert response.json()["gorev_metni"] == "Eski görev"
    assert response.json()["kriterler"] == []
