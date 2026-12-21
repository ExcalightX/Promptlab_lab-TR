from datetime import timedelta

from fastapi.testclient import TestClient
from sqlalchemy import func, select
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session

from app.core.security import hash_password, utc_now
from app.db.learning_seed import seed_learning
from app.models import Alistirma, Deneme, Ilerleme, Kullanici, Prompt, Rol
from app.services.account_rights import DELETION_DAYS, purge_due_accounts
from tests.conftest import FrozenClock
from tests.test_evaluation import Recorder
from tests.test_learning import learning_env as learning_fixture

learning_env = learning_fixture


def test_student_progress_points_badges_and_attempt_history(
    learning_env: tuple[TestClient, dict[str, dict[str, str]]], db_engine: Engine
) -> None:
    client, roles = learning_env
    student = roles["Öğrenci"]
    client.app.state.ai_providers = (Recorder(),)
    with Session(db_engine) as session:
        seed_learning(session)
        session.flush()
        task = session.scalars(select(Alistirma).order_by(Alistirma.alistirma_id)).first()
        assert task and task.ders_id
        task_id, lesson_id = task.alistirma_id, task.ders_id
        session.commit()
    endpoint = "/api/v1/panolar/ogrenci"
    assert client.get(endpoint).status_code == 401
    assert client.get(endpoint, headers=roles["Eğitmen"]).status_code == 403
    assert client.get(endpoint, headers=student).json()["moduller"][0]["yuzde"] == 0
    progress_path = f"/api/v1/dersler/{lesson_id}/ilerleme"
    assert client.put(progress_path, headers=student, json={"tamamla": True}).status_code == 409
    assert client.put(progress_path, headers=student, json={}).json()["durum"] == "devam"
    for _ in range(2):
        response = client.post(
            f"/api/v1/alistirmalar/{task_id}/denemeler", headers=student, json={"prompt": "Örnek"}
        )
        assert response.status_code == 201, response.json()
    panel = client.get(endpoint, headers=student).json()
    assert panel["toplam_puan"] == 80
    assert panel["moduller"][0]["yuzde"] == 50
    assert panel["moduller"][0]["dersler"][0]["durum"] == "tamamlandi"
    assert len(panel["rozetler"]) == 2
    assert len(panel["denemeler"]) == 2


def test_instructor_reports_require_five_and_only_expose_aggregate(
    learning_env: tuple[TestClient, dict[str, dict[str, str]]], db_engine: Engine
) -> None:
    client, roles = learning_env
    panel = "/api/v1/panolar/egitmen"
    assert client.get(panel, headers=roles["Öğrenci"]).status_code == 403
    with Session(db_engine) as session:
        seed_learning(session)
        session.flush()
        task = session.scalars(select(Alistirma).order_by(Alistirma.alistirma_id)).first()
        role = session.scalar(select(Rol).where(Rol.rol_adi == "Öğrenci"))
        assert task and role
        task_id, lesson_id, role_id = task.alistirma_id, task.ders_id, role.rol_id
        session.commit()
        for count in range(5):
            with Session(db_engine) as writer:
                user = Kullanici(
                    ad_soyad="Sahte Örnek",
                    eposta=f"anonim-{count}@example.com",
                    rol_id=role_id,
                    sifre_hash="sahte-bcrypt-hash",
                    kvkk_onay_tarihi=utc_now(),
                )
                writer.add(user)
                writer.flush()
                writer.add_all(
                    [
                        Deneme(
                            kullanici_id=user.kullanici_id,
                            alistirma_id=task_id,
                            prompt_metni="Kurgusal deneme",
                            skor=50 + count,
                        ),
                        Ilerleme(
                            kullanici_id=user.kullanici_id, ders_id=lesson_id, durum="tamamlandi"
                        ),
                    ]
                )
                writer.commit()
            report = client.get(panel, headers=roles["Eğitmen"]).json()
            if count < 4:
                assert report == []
            else:
                assert len(report) == 1 and report[0]["ogrenci_sayisi"] == 5
                assert report[0]["ortalama_skor"] == 52
                assert report[0]["tamamlanma_yuzdesi"] == 100
                assert set(report[0]) == {
                    "alistirma_id",
                    "ders_basligi",
                    "gorev_metni",
                    "ortalama_skor",
                    "tamamlanma_yuzdesi",
                    "ogrenci_sayisi",
                }


def test_admin_controls_and_own_export_correction_scheduled_deletion(
    learning_env: tuple[TestClient, dict[str, dict[str, str]]], db_engine: Engine
) -> None:
    client, roles = learning_env
    now = utc_now()
    client.app.state.clock = FrozenClock(now)
    headers = roles["Öğrenci"]
    password = "SahteMevcutParola01"
    student_id = client.get("/api/v1/me", headers=headers).json()["kullanici_id"]
    admin_id = client.get("/api/v1/me", headers=roles["Yönetici"]).json()["kullanici_id"]
    admin_panel = "/api/v1/panolar/yonetici"
    account_path = f"{admin_panel}/hesaplar/{student_id}"
    assert client.get(admin_panel, headers=headers).status_code == 403
    assert (
        client.patch(account_path, headers=roles["Eğitmen"], json={"rol": "Yönetici"}).status_code
        == 403
    )
    assert client.get(admin_panel, headers=roles["Yönetici"]).json()["hesap_sayisi"] == 3
    assert (
        client.patch(
            f"{admin_panel}/hesaplar/{admin_id}",
            headers=roles["Yönetici"],
            json={"etkisizlestir": True},
        ).status_code
        == 403
    )
    assert (
        client.patch(account_path, headers=roles["Yönetici"], json={"rol": "Eğitmen"}).status_code
        == 200
    )
    assert client.get("/api/v1/panolar/egitmen", headers=headers).status_code == 200

    with Session(db_engine) as session:
        user = session.get(Kullanici, student_id)
        assert user is not None
        user.sifre_hash = hash_password(password)
        session.add_all(
            [
                Prompt(
                    kullanici_id=student_id,
                    baslik="Sahte Kişi",
                    metin="Sahte Kişi",
                    durum="yayinda",
                ),
                Prompt(kullanici_id=student_id, baslik="Taslak", metin="Taslak", durum="beklemede"),
                Deneme(kullanici_id=student_id, prompt_metni="Sahte deneme", skor=20),
            ]
        )
        session.commit()
    export_path = "/api/v1/me/veriler"
    assert client.get(export_path).status_code == 401
    result = client.get(export_path, headers=headers)
    assert result.headers["cache-control"] == "no-store"
    assert len(result.json()["paylasimlar"]) == 2
    assert len(result.json()["denemeler"]) == 1
    assert "hash" not in result.text and "jeton" not in result.text
    corrected = client.patch(
        "/api/v1/me",
        headers=headers,
        json={
            "ad_soyad": "Sahte Kişi",
            "eposta": "degisiklik@example.com",
            "dogum_yili": 2000,
            "mevcut_sifre": password,
        },
    )
    assert corrected.status_code == 200, corrected.json()
    assert corrected.json()["eposta"] == "degisiklik@example.com"
    delete_path = "/api/v1/me/silme-talebi"
    assert (
        client.post(
            delete_path, headers=headers, json={"mevcut_sifre": "YanlisSifre01"}
        ).status_code
        == 403
    )
    assert (
        client.post(delete_path, headers=headers, json={"mevcut_sifre": password}).status_code
        == 202
    )
    assert client.get("/api/v1/me", headers=headers).status_code == 401
    with Session(db_engine) as session:
        assert purge_due_accounts(session, now + timedelta(days=DELETION_DAYS - 1)) == 0
        assert purge_due_accounts(session, now + timedelta(days=DELETION_DAYS)) == 1
        assert purge_due_accounts(session, now + timedelta(days=DELETION_DAYS)) == 0
        assert session.get(Kullanici, student_id) is None
        assert session.scalar(select(func.count()).select_from(Deneme)) == 0
        prompt = session.scalars(select(Prompt)).one()
        assert prompt.kullanici_id is None
        assert prompt.baslik == "[ANONİM]" and prompt.metin == "[ANONİM]"
