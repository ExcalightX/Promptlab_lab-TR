from fastapi.testclient import TestClient
from sqlalchemy import func, select
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session

from app.models import Degerlendirme, PromptModerasyonu, PromptSikayeti
from tests.test_learning import learning_env as learning_fixture

learning_env = learning_fixture
ROOT = "/api/v1/kutuphane"


def test_library_publication_rating_reporting_and_notifications(
    learning_env: tuple[TestClient, dict[str, dict[str, str]]], db_engine: Engine
) -> None:
    client, roles = learning_env
    member, admin = roles["Öğrenci"], roles["Yönetici"]
    category, other = client.get(f"{ROOT}/kategoriler").json()[:2]
    payload = {
        "baslik": "Kurgusal örnek",
        "metin": "Bir bilim fuarı duyurusu yaz.",
        **{"kategori_id": category["kategori_id"]},
    }
    assert client.post(f"{ROOT}/promptlar", json=payload).status_code == 401
    assert (
        client.post(
            f"{ROOT}/promptlar", headers=member, json={**payload, "metin": "ornek@example.test"}
        ).status_code
        == 422
    )
    result = client.post(f"{ROOT}/promptlar", headers=member, json=payload)
    assert result.status_code == 201
    assert result.json()["durum"] == "beklemede"
    key = result.json()["prompt_id"]
    path = f"{ROOT}/promptlar/{key}"
    moderation = f"{ROOT}/moderasyon/{key}"
    assert client.get(path).status_code == 404
    assert client.get(f"{ROOT}/moderasyon", headers=member).status_code == 403
    assert client.get(f"{ROOT}/moderasyon", headers=admin).json()[0]["prompt_id"] == key
    assert client.put(moderation, headers=member, json={"karar": "yayinda"}).status_code == 403
    assert client.put(moderation, headers=admin, json={"karar": "yayinda"}).status_code == 204
    assert client.get(path).json()["metin"] == payload["metin"]
    query = {"q": "bilim", "kategori_id": category["kategori_id"]}
    assert len(client.get(f"{ROOT}/promptlar", params=query).json()["kayitlar"]) == 1
    query["kategori_id"] = other["kategori_id"]
    assert client.get(f"{ROOT}/promptlar", params=query).json()["kayitlar"] == []
    assert client.get(f"{ROOT}/promptlar", params={"q": "%"}).json()["kayitlar"] == []

    assert client.put(f"{path}/puan", json={"puan": 3}).status_code == 401
    assert client.put(f"{path}/puan", headers=member, json={"puan": 6}).status_code == 422
    for score in (3, 5):
        result = client.put(f"{path}/puan", headers=member, json={"puan": score, "yorum": "Örnek."})
        assert result.json() == {"ortalama": score, "oy_sayisi": 1}
    assert client.get(path).json()["yorumlar"] == ["Örnek."]

    for _ in range(2):
        result = client.put(f"{path}/sikayet", headers=member, json={"neden": "spam"})
        assert result.status_code == 204
    assert client.get(f"{ROOT}/moderasyon", headers=admin).json()[0]["sikayetler"] == ["spam"]
    assert client.put(moderation, headers=admin, json={"karar": "reddedildi"}).status_code == 422
    decision = {"karar": "reddedildi", "gerekce": "Örnek moderasyon gerekçesi."}
    assert client.put(moderation, headers=admin, json=decision).status_code == 204
    assert client.get(path).status_code == 404
    assert client.get(f"{ROOT}/moderasyon", headers=admin).json() == []
    own = client.get(f"{ROOT}/paylasimlarim", headers=member).json()
    assert own[0]["gerekce"] == decision["gerekce"]
    assert client.get(f"{ROOT}/paylasimlarim", headers=roles["Eğitmen"]).json() == []
    with Session(db_engine) as session:
        for model, expected in ((Degerlendirme, 1), (PromptSikayeti, 1), (PromptModerasyonu, 2)):
            assert session.scalar(select(func.count()).select_from(model)) == expected


def test_keyword_scan_flags_pending_content(
    learning_env: tuple[TestClient, dict[str, dict[str, str]]],
) -> None:
    client, roles = learning_env
    category = client.get(f"{ROOT}/kategoriler").json()[0]["kategori_id"]
    payload = {"baslik": "Örnek Spam", "metin": "Kurgusal metin.", "kategori_id": category}
    assert (
        client.post(f"{ROOT}/promptlar", headers=roles["Öğrenci"], json=payload).status_code == 201
    )
    items = client.get(f"{ROOT}/moderasyon", headers=roles["Yönetici"]).json()
    assert items[0]["tarama_uyarisi"] is True
