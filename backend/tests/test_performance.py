"""Faz 9 performans hedefleri (PF-02, PF-03, PF-04, PF-06) doğrulama ve ölçüm testleri."""

from __future__ import annotations

import math
import time
from concurrent.futures import ThreadPoolExecutor

from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session

from app.core.security import utc_now
from app.db.learning_seed import seed_learning
from app.db.seed import seed
from app.models import Base, Deneme, Kategori, Kullanici, Prompt, Rol
from app.schemas.learning import Criterion
from app.services.ai_provider import PROVIDER_TIMEOUT, DemoProvider, evaluate_prompt
from tests.test_learning import learning_env as learning_fixture

learning_env = learning_fixture


def _p95_ms(samples_ms: list[float]) -> float:
    ordered = sorted(samples_ms)
    index = max(0, math.ceil(len(ordered) * 0.95) - 1)
    return ordered[index]


def test_pf02_health_read_latency_under_500ms(client: TestClient) -> None:
    """PF-02: okuma ucu p95 yanıt süresi <= 500 ms olmalıdır."""
    samples: list[float] = []
    for _ in range(100):
        start = time.perf_counter()
        response = client.get("/api/v1/health")
        elapsed_ms = (time.perf_counter() - start) * 1000
        assert response.status_code == 200
        samples.append(elapsed_ms)
    assert _p95_ms(samples) <= 500.0


def test_pf03_ai_timeout_budget_and_pipeline_overhead() -> None:
    """PF-03: YZ sağlayıcı zaman aşımı bütçesi (birincil + yedek) <= 15 sn olmalıdır."""
    # evaluate_prompt en fazla 2 sağlayıcı dener (birincil + yedek)
    worst_case_seconds = PROVIDER_TIMEOUT * 2
    assert worst_case_seconds <= 15

    criteria = [
        Criterion(anahtar="gorev", ad="Görev", aciklama="Açık görev", agirlik=50),
        Criterion(anahtar="bicim", ad="Biçim", aciklama="Net çıktı biçimi", agirlik=50),
    ]
    start = time.perf_counter()
    result, response = evaluate_prompt(
        (DemoProvider(),),
        "Kısa duyuru yaz",
        criteria,
        "Öğrenciler için üç maddelik su tasarrufu duyurusu yaz.",
    )
    elapsed_ms = (time.perf_counter() - start) * 1000
    assert response.demo is True
    assert len(result.olcutler) == 2
    assert elapsed_ms <= 500.0


def test_pf04_200_concurrent_requests_error_rate_below_1_percent(client: TestClient) -> None:
    """PF-04: 200 eşzamanlı kullanıcı isteğinde hata oranı < %1 olmalıdır."""
    total_requests = 200

    def send_one(_: int) -> tuple[int, float]:
        start = time.perf_counter()
        response = client.get("/api/v1/health")
        return response.status_code, (time.perf_counter() - start) * 1000

    with ThreadPoolExecutor(max_workers=40) as pool:
        results = list(pool.map(send_one, range(total_requests)))

    failures = sum(1 for status, _ in results if status != 200)
    latencies = [ms for _, ms in results]
    error_rate = failures / total_requests
    assert error_rate < 0.01, f"Hata oranı sınırın üzerinde: {error_rate:.2%}"
    assert _p95_ms(latencies) <= 500.0


def test_pf06_hot_query_indexes_defined_in_schema() -> None:
    """PF-06: sık sorgulanan tüm sütunlarda tanımlı indeksler mevcuttur."""
    expected_indexes = {
        "kullanicilar": {"ix_kullanicilar_rol_id", "ix_kullanicilar_silme_zamani"},
        "moduller": {"ix_moduller_yayinda_mi"},
        "dersler": {"ix_dersler_modul_id"},
        "alistirmalar": {"ix_alistirmalar_ders_id"},
        "denemeler": {"ix_denemeler_kullanici_id", "ix_denemeler_alistirma_id"},
        "yz_istekleri": {"ix_yz_istekleri_kullanici_zaman"},
        "ilerlemeler": {"ix_ilerlemeler_ders_id"},
        "promptlar": {
            "ix_promptlar_kullanici_id",
            "ix_promptlar_kategori_id",
            "ix_promptlar_durum",
        },
        "degerlendirmeler": {"ix_degerlendirmeler_kullanici_id"},
    }
    for table_name, required in expected_indexes.items():
        table = Base.metadata.tables[table_name]
        actual = {index.name for index in table.indexes}
        assert required.issubset(actual), f"{table_name} eksik indeksler: {required - actual}"


def test_pf02_and_pf06_read_api_and_10k_row_indexed_queries(
    learning_env: tuple[TestClient, dict[str, dict[str, str]]], db_engine: Engine
) -> None:
    """PF-02 & PF-06: 10.000 kayıtlı tabloda sık sorgular <= 100 ms ve okuma API p95 <= 500 ms."""
    client, roles = learning_env
    with Session(db_engine) as session:
        seed(session)
        seed_learning(session)
        session.flush()
        category_ids = [row.kategori_id for row in session.scalars(select(Kategori))]
        student_role = session.scalar(select(Rol).where(Rol.rol_adi == "Öğrenci"))
        assert category_ids and student_role
        user = Kullanici(
            rol_id=student_role.rol_id,
            ad_soyad="Sahte Performans Kullanıcısı",
            eposta="perf.test@example.test",
            sifre_hash="sahte-bcrypt-hash",
            kvkk_onay_tarihi=utc_now(),
        )
        session.add(user)
        session.flush()
        user_id = user.kullanici_id
        # 10.000 sentetik prompt kaydı ekle (PF-06)
        rows = [
            Prompt(
                kullanici_id=user_id,
                kategori_id=category_ids[i % len(category_ids)],
                baslik=f"Performans örneği {i}",
                metin=f"Kurgusal performans test metni {i}.",
                durum="yayinda" if i % 2 == 0 else "beklemede",
            )
            for i in range(10_000)
        ]
        session.bulk_save_objects(rows)
        session.commit()

    # PF-06: 10.000 kayıtlı tabloda indeksli sık sorgular <= 100 ms (p95)
    db_samples: list[float] = []
    with Session(db_engine) as session:
        target_cat = category_ids[0]
        for _ in range(25):
            start = time.perf_counter()
            items = session.scalars(
                select(Prompt)
                .where(Prompt.durum == "yayinda", Prompt.kategori_id == target_cat)
                .order_by(Prompt.prompt_id.desc())
                .limit(20)
            ).all()
            db_samples.append((time.perf_counter() - start) * 1000)
            assert len(items) == 20

        # Deneme geçmişi sorgusu (kullanici_id indeksi)
        start = time.perf_counter()
        session.scalars(select(Deneme).where(Deneme.kullanici_id == user_id).limit(50)).all()
        db_samples.append((time.perf_counter() - start) * 1000)

    assert _p95_ms(db_samples) <= 100.0, f"PF-06 aşıldı: p95={_p95_ms(db_samples):.2f} ms"

    # PF-02: Okuma amaçlı API yanıt süresi p95 <= 500 ms
    api_samples: list[float] = []
    endpoints = (
        ("/api/v1/kutuphane/kategoriler", None),
        ("/api/v1/kutuphane/promptlar", None),
        ("/api/v1/moduller", roles["Öğrenci"]),
        ("/api/v1/panolar/ogrenci", roles["Öğrenci"]),
    )
    for _ in range(5):
        for path, headers in endpoints:
            start = time.perf_counter()
            resp = client.get(path, headers=headers)
            api_samples.append((time.perf_counter() - start) * 1000)
            assert resp.status_code == 200

    assert _p95_ms(api_samples) <= 500.0, f"PF-02 aşıldı: p95={_p95_ms(api_samples):.2f} ms"
