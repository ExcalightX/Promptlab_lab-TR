"""Kimlik doğrulama uçları. Gerçek PostgreSQL, sahte veri."""

from __future__ import annotations

import logging
from collections.abc import Iterator
from datetime import datetime
from typing import Any
from urllib.parse import parse_qs, urlparse

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select, text
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session

from app.core.security import hash_password
from app.db.seed import seed
from app.main import create_app
from app.models import Kullanici, Rol
from tests.conftest import CaptureMailSender, FrozenClock, make_settings, require_test_database_url

FAKE_PASSWORD = "SahteSifre10"
NEW_PASSWORD = "YeniSahteSifre"
STUDENT_EMAIL = "sahte.ogrenci@example.com"
MISSING_EMAIL = "yok.kullanici@example.com"
LOGIN_FAILED = "E-posta veya şifre hatalı"
TRUNCATE_SQL = text(
    "TRUNCATE TABLE "
    "sifre_sifirlama_jetonlari, yenileme_jetonlari, "
    "kullanici_rozetleri, degerlendirmeler, promptlar, denemeler, "
    "ilerlemeler, alistirmalar, dersler, moduller, kategoriler, "
    "rozetler, kullanicilar, roller "
    "RESTART IDENTITY CASCADE"
)


def _register_body(**overrides: Any) -> dict[str, Any]:
    body: dict[str, Any] = {
        "ad_soyad": "Sahte Öğrenci",
        "eposta": STUDENT_EMAIL,
        "sifre": FAKE_PASSWORD,
        "dogum_yili": 2000,
        "kvkk_onayi": True,
        "veli_onayi_beyani": False,
    }
    body.update(overrides)
    return body


def _assert_no_secrets(payload: Any) -> None:
    dumped = str(payload)
    assert "sifre_hash" not in dumped
    assert "jeton_ozeti" not in dumped
    if isinstance(payload, dict):
        assert "sifre_hash" not in payload
        assert "jeton_ozeti" not in payload
        for value in payload.values():
            _assert_no_secrets(value)
    elif isinstance(payload, list):
        for item in payload:
            _assert_no_secrets(item)


def _token_from_url(reset_url: str) -> str:
    query = parse_qs(urlparse(reset_url).query)
    tokens = query.get("jeton")
    assert tokens
    return tokens[0]


@pytest.fixture
def auth_env(db_engine: Engine) -> Iterator[tuple[TestClient, FrozenClock, CaptureMailSender]]:
    with db_engine.begin() as conn:
        conn.execute(TRUNCATE_SQL)
    session = Session(db_engine)
    try:
        seed(session)
        session.commit()
    finally:
        session.close()

    settings = make_settings(database_url=require_test_database_url(), app_env="test")
    app = create_app(settings)
    clock = FrozenClock()
    mail = CaptureMailSender()
    app.state.clock = clock
    app.state.mail_sender = mail
    with TestClient(app) as client:
        yield client, clock, mail
    with db_engine.begin() as conn:
        conn.execute(TRUNCATE_SQL)


def _register(client: TestClient, **overrides: Any) -> Any:
    return client.post("/api/v1/auth/register", json=_register_body(**overrides))


def _login(client: TestClient, email: str = STUDENT_EMAIL, password: str = FAKE_PASSWORD) -> Any:
    return client.post("/api/v1/auth/login", json={"eposta": email, "sifre": password})


def _auth_header(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}


def _insert_user(
    session: Session,
    *,
    role_name: str,
    email: str,
    password: str = FAKE_PASSWORD,
) -> Kullanici:
    role_id = session.scalar(select(Rol.rol_id).where(Rol.rol_adi == role_name))
    assert role_id is not None
    user = Kullanici(
        rol_id=role_id,
        ad_soyad="Sahte Kullanıcı",
        eposta=email,
        sifre_hash=hash_password(password),
        dogum_yili=1990,
        kvkk_onay_tarihi=datetime(2026, 1, 1, 0, 0, 0),
        kvkk_metin_surumu="v1",
        aktif_mi=True,
    )
    session.add(user)
    session.commit()
    session.refresh(user)
    return user


def test_register_success(auth_env: tuple[TestClient, FrozenClock, CaptureMailSender]) -> None:
    client, clock, _mail = auth_env
    response = _register(client)
    assert response.status_code == 201
    body = response.json()
    _assert_no_secrets(body)
    assert body["eposta"] == STUDENT_EMAIL
    assert body["rol"] == "Öğrenci"
    assert body["kvkk_metin_surumu"] == "v1"
    assert "sifre" not in body


def test_register_validation_error(
    auth_env: tuple[TestClient, FrozenClock, CaptureMailSender],
) -> None:
    client, _clock, _mail = auth_env
    response = client.post("/api/v1/auth/register", json={"eposta": "bozuk"})
    assert response.status_code == 422


def test_register_duplicate_email_hides_detail(
    auth_env: tuple[TestClient, FrozenClock, CaptureMailSender],
) -> None:
    client, _clock, _mail = auth_env
    assert _register(client).status_code == 201
    again = _register(client)
    assert again.status_code == 409
    assert STUDENT_EMAIL not in again.text
    assert "kayıtlı" not in again.text.lower()


def test_login_success_sets_refresh_cookie(
    auth_env: tuple[TestClient, FrozenClock, CaptureMailSender],
) -> None:
    client, _clock, _mail = auth_env
    assert _register(client).status_code == 201
    response = _login(client)
    assert response.status_code == 200
    body = response.json()
    _assert_no_secrets(body)
    assert body["access_token"]
    assert body["token_type"] == "bearer"
    cookie = response.headers.get("set-cookie", "")
    assert "yenileme_jetonu=" in cookie
    assert "HttpOnly" in cookie
    assert "SameSite=strict" in cookie or "SameSite=Strict" in cookie
    assert "Secure" not in cookie


def test_login_validation_error(
    auth_env: tuple[TestClient, FrozenClock, CaptureMailSender],
) -> None:
    client, _clock, _mail = auth_env
    response = client.post("/api/v1/auth/login", json={"eposta": "degil"})
    assert response.status_code == 422


def test_login_error_message_same_for_missing_and_wrong_password(
    auth_env: tuple[TestClient, FrozenClock, CaptureMailSender],
) -> None:
    client, _clock, _mail = auth_env
    assert _register(client).status_code == 201
    missing = _login(client, email=MISSING_EMAIL)
    wrong = _login(client, password="YanlisSifre10")
    assert missing.status_code == 401
    assert wrong.status_code == 401
    assert missing.json()["detail"] == LOGIN_FAILED
    assert wrong.json()["detail"] == LOGIN_FAILED


def test_refresh_success_and_rotation(
    auth_env: tuple[TestClient, FrozenClock, CaptureMailSender],
) -> None:
    client, _clock, _mail = auth_env
    assert _register(client).status_code == 201
    login = _login(client)
    old_cookie = login.cookies.get("yenileme_jetonu")
    assert old_cookie
    refreshed = client.post("/api/v1/auth/refresh")
    assert refreshed.status_code == 200
    _assert_no_secrets(refreshed.json())
    new_cookie = refreshed.cookies.get("yenileme_jetonu")
    assert new_cookie
    assert new_cookie != old_cookie
    client.cookies.clear()
    client.cookies.set("yenileme_jetonu", old_cookie)
    reused = client.post("/api/v1/auth/refresh")
    assert reused.status_code == 401


def test_refresh_without_cookie_unauthorized(
    auth_env: tuple[TestClient, FrozenClock, CaptureMailSender],
) -> None:
    client, _clock, _mail = auth_env
    response = client.post("/api/v1/auth/refresh")
    assert response.status_code == 401


def test_logout_success_then_refresh_rejected(
    auth_env: tuple[TestClient, FrozenClock, CaptureMailSender],
) -> None:
    client, _clock, _mail = auth_env
    assert _register(client).status_code == 201
    assert _login(client).status_code == 200
    logout = client.post("/api/v1/auth/logout")
    assert logout.status_code == 204
    refresh = client.post("/api/v1/auth/refresh")
    assert refresh.status_code == 401


def test_logout_without_cookie_unauthorized(
    auth_env: tuple[TestClient, FrozenClock, CaptureMailSender],
) -> None:
    client, _clock, _mail = auth_env
    assert client.post("/api/v1/auth/logout").status_code == 401


def test_me_success(auth_env: tuple[TestClient, FrozenClock, CaptureMailSender]) -> None:
    client, _clock, _mail = auth_env
    assert _register(client).status_code == 201
    token = _login(client).json()["access_token"]
    response = client.get("/api/v1/me", headers=_auth_header(token))
    assert response.status_code == 200
    body = response.json()
    _assert_no_secrets(body)
    assert body["eposta"] == STUDENT_EMAIL
    assert body["rol"] == "Öğrenci"


def test_me_unauthorized(auth_env: tuple[TestClient, FrozenClock, CaptureMailSender]) -> None:
    client, _clock, _mail = auth_env
    assert client.get("/api/v1/me").status_code == 401


def test_me_rejects_refresh_token_as_bearer(
    auth_env: tuple[TestClient, FrozenClock, CaptureMailSender],
) -> None:
    client, _clock, _mail = auth_env
    assert _register(client).status_code == 201
    login = _login(client)
    refresh_raw = login.cookies.get("yenileme_jetonu")
    assert refresh_raw
    response = client.get("/api/v1/me", headers=_auth_header(refresh_raw))
    assert response.status_code == 401


def test_password_reset_request_same_202(
    auth_env: tuple[TestClient, FrozenClock, CaptureMailSender],
) -> None:
    client, _clock, mail = auth_env
    assert _register(client).status_code == 201
    known = client.post("/api/v1/auth/sifre-sifirlama/istek", json={"eposta": STUDENT_EMAIL})
    unknown = client.post("/api/v1/auth/sifre-sifirlama/istek", json={"eposta": MISSING_EMAIL})
    assert known.status_code == 202
    assert unknown.status_code == 202
    assert known.json() == unknown.json()
    assert len(mail.reset_urls) == 1


def test_password_reset_request_validation_error(
    auth_env: tuple[TestClient, FrozenClock, CaptureMailSender],
) -> None:
    client, _clock, _mail = auth_env
    response = client.post("/api/v1/auth/sifre-sifirlama/istek", json={"eposta": "bozuk"})
    assert response.status_code == 422


def test_password_reset_confirm_success_single_use_and_revokes_sessions(
    auth_env: tuple[TestClient, FrozenClock, CaptureMailSender],
) -> None:
    client, _clock, mail = auth_env
    assert _register(client).status_code == 201
    login = _login(client)
    old_refresh = login.cookies.get("yenileme_jetonu")
    assert old_refresh
    requested = client.post("/api/v1/auth/sifre-sifirlama/istek", json={"eposta": STUDENT_EMAIL})
    assert requested.status_code == 202
    raw = _token_from_url(mail.reset_urls[-1])
    confirm = client.post(
        "/api/v1/auth/sifre-sifirlama/onay",
        json={"jeton": raw, "yeni_sifre": NEW_PASSWORD},
    )
    assert confirm.status_code == 200
    reuse = client.post(
        "/api/v1/auth/sifre-sifirlama/onay",
        json={"jeton": raw, "yeni_sifre": NEW_PASSWORD},
    )
    assert reuse.status_code == 400
    client.cookies.clear()
    client.cookies.set("yenileme_jetonu", old_refresh)
    assert client.post("/api/v1/auth/refresh").status_code == 401
    assert _login(client, password=FAKE_PASSWORD).status_code == 401
    assert _login(client, password=NEW_PASSWORD).status_code == 200


def test_password_reset_confirm_validation_error(
    auth_env: tuple[TestClient, FrozenClock, CaptureMailSender],
) -> None:
    client, _clock, _mail = auth_env
    response = client.post("/api/v1/auth/sifre-sifirlama/onay", json={"jeton": "x"})
    assert response.status_code == 422


def test_password_reset_expires_after_thirty_minutes(
    auth_env: tuple[TestClient, FrozenClock, CaptureMailSender],
) -> None:
    client, clock, mail = auth_env
    assert _register(client).status_code == 201
    client.post("/api/v1/auth/sifre-sifirlama/istek", json={"eposta": STUDENT_EMAIL})
    raw = _token_from_url(mail.reset_urls[-1])
    clock.advance(minutes=31)
    confirm = client.post(
        "/api/v1/auth/sifre-sifirlama/onay",
        json={"jeton": raw, "yeni_sifre": NEW_PASSWORD},
    )
    assert confirm.status_code == 400


def test_lockout_after_five_failures_and_unlocks_after_fifteen_minutes(
    auth_env: tuple[TestClient, FrozenClock, CaptureMailSender],
) -> None:
    client, clock, _mail = auth_env
    assert _register(client).status_code == 201
    for _ in range(5):
        failed = _login(client, password="YanlisSifre10")
        assert failed.status_code == 401
        assert failed.json()["detail"] == LOGIN_FAILED
    locked = _login(client)
    assert locked.status_code == 401
    assert locked.json()["detail"] == LOGIN_FAILED
    clock.advance(minutes=15, seconds=1)
    unlocked = _login(client)
    assert unlocked.status_code == 200


def test_gs04_admin_endpoint_roles(
    auth_env: tuple[TestClient, FrozenClock, CaptureMailSender],
    db_session: Session,
) -> None:
    client, _clock, _mail = auth_env
    _insert_user(db_session, role_name="Öğrenci", email="sahte.ogrenci2@example.com")
    _insert_user(db_session, role_name="Eğitmen", email="sahte.egitmen@example.com")
    _insert_user(db_session, role_name="Yönetici", email="sahte.yonetici@example.com")

    assert client.get("/api/v1/admin/ping").status_code == 401

    student_token = _login(client, email="sahte.ogrenci2@example.com").json()["access_token"]
    instructor_token = _login(client, email="sahte.egitmen@example.com").json()["access_token"]
    admin_token = _login(client, email="sahte.yonetici@example.com").json()["access_token"]

    student = client.get("/api/v1/admin/ping", headers=_auth_header(student_token))
    instructor = client.get("/api/v1/admin/ping", headers=_auth_header(instructor_token))
    admin = client.get("/api/v1/admin/ping", headers=_auth_header(admin_token))
    assert student.status_code == 403
    assert instructor.status_code == 403
    assert admin.status_code == 200


def test_kvkk_consent_required(
    auth_env: tuple[TestClient, FrozenClock, CaptureMailSender],
) -> None:
    client, _clock, _mail = auth_env
    response = _register(client, kvkk_onayi=False)
    assert response.status_code == 422


def test_kvkk_minor_requires_guardian_statement(
    auth_env: tuple[TestClient, FrozenClock, CaptureMailSender],
) -> None:
    client, clock, _mail = auth_env
    minor_year = clock().year - 16
    denied = _register(client, dogum_yili=minor_year, veli_onayi_beyani=False)
    assert denied.status_code == 422
    allowed = _register(
        client,
        eposta="sahte.cocuk@example.com",
        dogum_yili=minor_year,
        veli_onayi_beyani=True,
    )
    assert allowed.status_code == 201


def test_kvkk_server_sets_consent_time_and_version(
    auth_env: tuple[TestClient, FrozenClock, CaptureMailSender],
    db_session: Session,
) -> None:
    client, clock, _mail = auth_env
    response = _register(client)
    assert response.status_code == 201
    user = db_session.scalar(select(Kullanici).where(Kullanici.eposta == STUDENT_EMAIL))
    assert user is not None
    assert user.kvkk_onay_tarihi == clock()
    assert user.kvkk_metin_surumu == "v1"


def test_logs_do_not_contain_email_token_or_password(
    auth_env: tuple[TestClient, FrozenClock, CaptureMailSender],
    caplog: pytest.LogCaptureFixture,
) -> None:
    client, _clock, mail = auth_env
    caplog.set_level(logging.DEBUG)
    assert _register(client).status_code == 201
    login = _login(client)
    access = login.json()["access_token"]
    refresh = login.cookies.get("yenileme_jetonu")
    client.post("/api/v1/auth/sifre-sifirlama/istek", json={"eposta": STUDENT_EMAIL})
    raw_reset = _token_from_url(mail.reset_urls[-1])
    text_blob = caplog.text
    assert STUDENT_EMAIL not in text_blob
    assert FAKE_PASSWORD not in text_blob
    assert access not in text_blob
    assert refresh not in text_blob
    assert raw_reset not in text_blob


def test_refresh_invalid_cookie_unauthorized(
    auth_env: tuple[TestClient, FrozenClock, CaptureMailSender],
) -> None:
    client, _clock, _mail = auth_env
    client.cookies.set("yenileme_jetonu", "gecersiz")
    assert client.post("/api/v1/auth/refresh").status_code == 401
