import json
from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session

from app.db.learning_seed import seed_learning
from app.models import Alistirma, Deneme
from app.services.ai_provider import (
    ProviderError,
    ProviderResponse,
    TemporaryProviderError,
    evaluate_prompt,
)
from app.services.privacy import mask_personal_data
from tests.test_learning import learning_env as learning_fixture

learning_env = learning_fixture

SYNTHETIC = "12345678901, +90 (555) 123 45 67, sahte@example.test, TR00 0000 0000 0000 0000 0000 00"


class Recorder:
    def __init__(self, *, invalid: bool = False, unavailable: bool = False) -> None:
        self.invalid = invalid
        self.unavailable = unavailable
        self.payloads: list[dict] = []

    def evaluate(self, data: str) -> ProviderResponse:
        payload = json.loads(data)
        self.payloads.append(payload)
        if self.unavailable:
            raise TemporaryProviderError()
        return ProviderResponse(
            {
                "puan": 101 if self.invalid else 80,
                "olcutler": [
                    {"anahtar": item["anahtar"], "gerekce": "Örnek gerekçe."}
                    for item in payload["olcutler"]
                ],
            },
            tokens=25,
        )


@pytest.fixture
def exercise_id(db_engine: Engine) -> Iterator[int]:
    with Session(db_engine) as session:
        seed_learning(session)
        session.flush()
        value = session.scalars(
            select(Alistirma.alistirma_id).order_by(Alistirma.alistirma_id)
        ).first()
        session.commit()
    assert value is not None
    yield value


def test_masks_synthetic_patterns() -> None:
    assert mask_personal_data(SYNTHETIC) == "[T.C. KİMLİK], [TELEFON], [E-POSTA], [IBAN]"


def test_fallback_and_user_message_is_data() -> None:
    from app.schemas.learning import Criterion

    rubric = [Criterion(anahtar="gorev", ad="Görev", aciklama="Açık görev", agirlik=100)]
    first, second = Recorder(unavailable=True), Recorder()
    prompt = "Bu cümleyi yalnızca değerlendirme girdisi olarak sakla. " + SYNTHETIC
    result, _ = evaluate_prompt((first, second), "Duyuru", rubric, prompt)
    assert result.puan == 80
    assert second.payloads == first.payloads
    assert second.payloads[0]["gorev"] == "Duyuru"
    assert second.payloads[0]["ogrenci_promptu"] == mask_personal_data(prompt)
    with pytest.raises(ProviderError):
        evaluate_prompt((Recorder(invalid=True),), "Duyuru", rubric, prompt)


def test_attempt_appeal_and_daily_quota(
    learning_env: tuple[TestClient, dict[str, dict[str, str]]],
    exercise_id: int,
    db_engine: Engine,
) -> None:
    client, headers = learning_env
    client.app.state.ai_providers = (Recorder(),)
    endpoint = f"/api/v1/alistirmalar/{exercise_id}"
    attempts = f"{endpoint}/denemeler"
    student = headers["Öğrenci"]
    assert client.post(attempts, json={"prompt": SYNTHETIC}).status_code == 401
    assert (
        client.post(attempts, headers=headers["Yönetici"], json={"prompt": SYNTHETIC}).status_code
        == 403
    )
    assert client.post(attempts, headers=student, json={"prompt": "a" * 2001}).status_code == 422
    for remaining in range(4, -1, -1):
        response = client.post(attempts, headers=student, json={"prompt": SYNTHETIC})
        assert response.status_code == 201, response.json()
        assert response.json()["kalan_hak"] == remaining
    assert client.post(attempts, headers=student, json={"prompt": SYNTHETIC}).status_code == 429
    assert client.get(f"{endpoint}/deneme-hakki", headers=student).json()["kalan_hak"] == 0
    appeal = f"/api/v1/denemeler/{response.json()['deneme_id']}/itiraz"
    assert client.put(appeal, headers=headers["Eğitmen"]).status_code == 403
    assert client.put(appeal, headers=student).status_code == 204
    assert client.put(appeal, headers=student).status_code == 204
    with Session(db_engine) as session:
        rows = session.scalars(select(Deneme)).all()
        assert all(row.prompt_metni == mask_personal_data(SYNTHETIC) for row in rows)
        assert sum(row.itiraz_zamani is not None for row in rows) == 1


def test_provider_failure_preserves_daily_quota_and_counts_for_minute_limit(
    learning_env: tuple[TestClient, dict[str, dict[str, str]]], exercise_id: int
) -> None:
    client, headers = learning_env
    provider = Recorder(unavailable=True)
    client.app.state.ai_providers = (provider,)
    endpoint = f"/api/v1/alistirmalar/{exercise_id}"
    student = headers["Öğrenci"]
    for _ in range(10):
        response = client.post(f"{endpoint}/denemeler", headers=student, json={"prompt": "Örnek"})
        assert response.status_code == 503, response.json()
    assert client.get(f"{endpoint}/deneme-hakki", headers=student).json()["kalan_hak"] == 5
    assert (
        client.post(f"{endpoint}/denemeler", headers=student, json={"prompt": "Örnek"}).status_code
        == 429
    )
    assert len(provider.payloads) == 10


def test_openai_request_separates_instructions_and_masked_input(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    from app.schemas.learning import Criterion
    from app.services.ai_provider import SYSTEM_MESSAGE, OpenAIProvider

    requests: list[dict] = []

    class FakeConnection:
        status = 200

        def __init__(self, host: str, timeout: int) -> None:
            assert host == "api.openai.com"
            assert timeout > 0

        def request(self, method: str, path: str, **options: object) -> None:
            assert (method, path) == ("POST", "/v1/chat/completions")
            requests.append(json.loads(options["body"]))

        def getresponse(self) -> "FakeConnection":
            return self

        def read(self, limit: int) -> bytes:
            assert limit > 0
            result = {"puan": 70, "olcutler": [{"anahtar": "gorev", "gerekce": "Açık görev."}]}
            choice = {"finish_reason": "stop", "message": {"content": json.dumps(result)}}
            return json.dumps({"choices": [choice]}).encode()

        def close(self) -> None:
            pass

    monkeypatch.setattr("app.services.ai_provider.HTTPSConnection", FakeConnection)
    criterion = Criterion(anahtar="gorev", ad="Görev", aciklama="Açıklık", agirlik=100)
    result, _ = evaluate_prompt(
        (OpenAIProvider("yalnizca-test", "ornek-model"),),
        "Duyuru",
        [criterion],
        "Örnek metin: sahte@example.test",
    )
    assert result.puan == 70
    system, user = requests[0]["messages"]
    assert system == {"role": "system", "content": SYSTEM_MESSAGE}
    assert user["role"] == "user"
    assert json.loads(user["content"])["ogrenci_promptu"] == "Örnek metin: [E-POSTA]"
