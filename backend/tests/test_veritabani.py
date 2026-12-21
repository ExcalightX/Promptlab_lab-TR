"""Şema, kısıt ve migration testleri. Yalnızca adı _test ile biten veritabanında çalışır."""

import os
from collections.abc import Iterator
from datetime import UTC, datetime
from pathlib import Path
from urllib.parse import urlparse

import pytest
from alembic.config import Config
from sqlalchemy import create_engine, select, text
from sqlalchemy.engine import Engine
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from sqlalchemy.pool import NullPool

from alembic import command
from app.db.seed import BADGES, CATEGORIES, ROLES, seed
from app.db.session import create_session_factory
from app.models import (
    Alistirma,
    Degerlendirme,
    Deneme,
    Ders,
    Ilerleme,
    Kategori,
    Kullanici,
    KullaniciRozeti,
    Modul,
    Prompt,
    Rol,
    Rozet,
    SifreSifirlamaJetonu,
    YenilemeJetonu,
)

BACKEND_ROOT = Path(__file__).resolve().parents[1]
SAHTE_HASH = "sahte-bcrypt-hash"
_TEST_URL = ""
TABLES = (
    "roller",
    "kullanicilar",
    "moduller",
    "dersler",
    "alistirmalar",
    "denemeler",
    "ilerlemeler",
    "kategoriler",
    "promptlar",
    "degerlendirmeler",
    "rozetler",
    "kullanici_rozetleri",
    "yenileme_jetonlari",
    "sifre_sifirlama_jetonlari",
    "icerik_degisiklikleri",
    "yz_istekleri",
    "prompt_sikayetleri",
    "prompt_moderasyonlari",
)
TRUNCATE_SQL = text(
    "TRUNCATE TABLE "
    "sifre_sifirlama_jetonlari, yenileme_jetonlari, "
    "kullanici_rozetleri, degerlendirmeler, promptlar, denemeler, "
    "ilerlemeler, alistirmalar, dersler, moduller, kategoriler, "
    "rozetler, kullanicilar, roller "
    "RESTART IDENTITY CASCADE"
)

# nullable, data_type, character_maximum_length (yoksa None)
EXPECTED_COLUMNS: dict[str, dict[str, tuple[bool, str, int | None]]] = {
    "roller": {
        "rol_id": (False, "integer", None),
        "rol_adi": (False, "character varying", 30),
        "aciklama": (True, "character varying", 200),
    },
    "kullanicilar": {
        "kullanici_id": (False, "integer", None),
        "rol_id": (True, "integer", None),
        "ad_soyad": (False, "character varying", 100),
        "eposta": (False, "character varying", 150),
        "sifre_hash": (False, "character varying", 255),
        "dogum_yili": (True, "smallint", None),
        "veli_onayi": (True, "boolean", None),
        "kvkk_onay_tarihi": (False, "timestamp without time zone", None),
        "toplam_puan": (True, "integer", None),
        "aktif_mi": (True, "boolean", None),
        "kayit_tarihi": (True, "timestamp without time zone", None),
        "basarisiz_giris_sayisi": (False, "integer", None),
        "kilit_bitis": (True, "timestamp without time zone", None),
        "silme_zamani": (True, "timestamp without time zone", None),
        "kvkk_metin_surumu": (False, "character varying", 20),
    },
    "moduller": {
        "modul_id": (False, "integer", None),
        "baslik": (False, "character varying", 150),
        "aciklama": (True, "text", None),
        "seviye": (True, "character varying", 20),
        "sira_no": (False, "smallint", None),
        "yayinda_mi": (True, "boolean", None),
    },
    "dersler": {
        "ders_id": (False, "integer", None),
        "modul_id": (True, "integer", None),
        "baslik": (False, "character varying", 150),
        "icerik": (False, "text", None),
        "gorsel_yolu": (True, "character varying", 240),
        "gorsel_alternatif_metni": (True, "character varying", 150),
        "sure_dk": (True, "smallint", None),
        "sira_no": (False, "smallint", None),
    },
    "prompt_sikayetleri": {
        "sikayet_id": (False, "bigint", None),
        "prompt_id": (False, "integer", None),
        "kullanici_id": (False, "integer", None),
        "neden": (False, "character varying", 20),
        "cozuldu_mu": (False, "boolean", None),
        "zaman": (False, "timestamp without time zone", None),
    },
    "prompt_moderasyonlari": {
        "moderasyon_id": (False, "bigint", None),
        "prompt_id": (False, "integer", None),
        "kullanici_id": (True, "integer", None),
        "karar": (False, "character varying", 15),
        "gerekce": (True, "character varying", 500),
        "zaman": (False, "timestamp without time zone", None),
    },
    "yz_istekleri": {
        "istek_id": (False, "bigint", None),
        "kullanici_id": (False, "integer", None),
        "zaman": (False, "timestamp without time zone", None),
        "belirtec_sayisi": (True, "integer", None),
    },
    "icerik_degisiklikleri": {
        "degisiklik_id": (False, "bigint", None),
        "kullanici_id": (True, "integer", None),
        "kaynak": (False, "character varying", 15),
        "kaynak_id": (False, "integer", None),
        "islem": (False, "character varying", 15),
        "zaman": (False, "timestamp without time zone", None),
    },
    "alistirmalar": {
        "alistirma_id": (False, "integer", None),
        "ders_id": (True, "integer", None),
        "gorev_metni": (False, "text", None),
        "kriterler": (False, "jsonb", None),
        "zorluk": (True, "smallint", None),
        "azami_puan": (True, "smallint", None),
    },
    "denemeler": {
        "deneme_id": (False, "bigint", None),
        "kullanici_id": (True, "integer", None),
        "alistirma_id": (True, "integer", None),
        "prompt_metni": (False, "text", None),
        "yz_yaniti": (True, "text", None),
        "skor": (True, "smallint", None),
        "geri_bildirim": (True, "text", None),
        "ornek_sonuc": (False, "boolean", None),
        "itiraz_zamani": (True, "timestamp without time zone", None),
        "deneme_tarihi": (True, "timestamp without time zone", None),
    },
    "ilerlemeler": {
        "ilerleme_id": (False, "integer", None),
        "kullanici_id": (True, "integer", None),
        "ders_id": (True, "integer", None),
        "durum": (True, "character varying", 15),
        "tamamlanma_tarihi": (True, "timestamp without time zone", None),
    },
    "kategoriler": {
        "kategori_id": (False, "integer", None),
        "ad": (False, "character varying", 60),
    },
    "promptlar": {
        "prompt_id": (False, "integer", None),
        "kullanici_id": (True, "integer", None),
        "kategori_id": (True, "integer", None),
        "baslik": (False, "character varying", 150),
        "metin": (False, "text", None),
        "durum": (True, "character varying", 15),
        "olusturma_tarihi": (True, "timestamp without time zone", None),
    },
    "degerlendirmeler": {
        "degerlendirme_id": (False, "integer", None),
        "prompt_id": (True, "integer", None),
        "kullanici_id": (True, "integer", None),
        "puan": (True, "smallint", None),
        "yorum": (True, "character varying", 500),
    },
    "rozetler": {
        "rozet_id": (False, "integer", None),
        "ad": (False, "character varying", 60),
        "aciklama": (True, "character varying", 200),
        "kosul_puani": (False, "integer", None),
    },
    "kullanici_rozetleri": {
        "kullanici_id": (False, "integer", None),
        "rozet_id": (False, "integer", None),
        "kazanma_tarihi": (True, "timestamp without time zone", None),
    },
    "yenileme_jetonlari": {
        "jeton_id": (False, "integer", None),
        "kullanici_id": (False, "integer", None),
        "jeton_ozeti": (False, "character varying", 64),
        "olusturma_zamani": (False, "timestamp without time zone", None),
        "bitis_zamani": (False, "timestamp without time zone", None),
        "iptal_edildi_mi": (False, "boolean", None),
    },
    "sifre_sifirlama_jetonlari": {
        "jeton_id": (False, "integer", None),
        "kullanici_id": (False, "integer", None),
        "jeton_ozeti": (False, "character varying", 64),
        "bitis_zamani": (False, "timestamp without time zone", None),
        "kullanildi_mi": (False, "boolean", None),
    },
}

EXPECTED_DELETE: dict[tuple[str, str], tuple[str, str, str]] = {
    ("prompt_sikayetleri", "prompt_id"): ("promptlar", "prompt_id", "CASCADE"),
    ("prompt_sikayetleri", "kullanici_id"): ("kullanicilar", "kullanici_id", "CASCADE"),
    ("prompt_moderasyonlari", "prompt_id"): ("promptlar", "prompt_id", "CASCADE"),
    ("prompt_moderasyonlari", "kullanici_id"): ("kullanicilar", "kullanici_id", "SET NULL"),
    ("yz_istekleri", "kullanici_id"): ("kullanicilar", "kullanici_id", "CASCADE"),
    ("icerik_degisiklikleri", "kullanici_id"): ("kullanicilar", "kullanici_id", "SET NULL"),
    ("kullanicilar", "rol_id"): ("roller", "rol_id", "RESTRICT"),
    ("dersler", "modul_id"): ("moduller", "modul_id", "CASCADE"),
    ("alistirmalar", "ders_id"): ("dersler", "ders_id", "CASCADE"),
    ("ilerlemeler", "ders_id"): ("dersler", "ders_id", "CASCADE"),
    ("ilerlemeler", "kullanici_id"): ("kullanicilar", "kullanici_id", "CASCADE"),
    ("denemeler", "kullanici_id"): ("kullanicilar", "kullanici_id", "CASCADE"),
    ("denemeler", "alistirma_id"): ("alistirmalar", "alistirma_id", "RESTRICT"),
    ("promptlar", "kullanici_id"): ("kullanicilar", "kullanici_id", "SET NULL"),
    ("promptlar", "kategori_id"): ("kategoriler", "kategori_id", "RESTRICT"),
    ("degerlendirmeler", "prompt_id"): ("promptlar", "prompt_id", "CASCADE"),
    ("degerlendirmeler", "kullanici_id"): ("kullanicilar", "kullanici_id", "CASCADE"),
    ("kullanici_rozetleri", "kullanici_id"): ("kullanicilar", "kullanici_id", "CASCADE"),
    ("kullanici_rozetleri", "rozet_id"): ("rozetler", "rozet_id", "CASCADE"),
    ("yenileme_jetonlari", "kullanici_id"): ("kullanicilar", "kullanici_id", "CASCADE"),
    ("sifre_sifirlama_jetonlari", "kullanici_id"): (
        "kullanicilar",
        "kullanici_id",
        "CASCADE",
    ),
}

REQUIRED_INDEXES: dict[str, set[str]] = {
    "prompt_sikayetleri": {"uq_prompt_sikayetleri_acik", "ix_prompt_sikayetleri_kullanici_id"},
    "prompt_moderasyonlari": {
        "ix_prompt_moderasyonlari_prompt_id",
        "ix_prompt_moderasyonlari_kullanici_id",
    },
    "yz_istekleri": {"ix_yz_istekleri_kullanici_zaman"},
    "icerik_degisiklikleri": {"ix_icerik_degisiklikleri_kullanici_id"},
    "kullanicilar": {"ix_kullanicilar_rol_id", "ix_kullanicilar_silme_zamani"},
    "moduller": {"ix_moduller_yayinda_mi"},
    "dersler": {"ix_dersler_modul_id"},
    "alistirmalar": {"ix_alistirmalar_ders_id"},
    "denemeler": {"ix_denemeler_kullanici_id", "ix_denemeler_alistirma_id"},
    "ilerlemeler": {"ix_ilerlemeler_ders_id"},
    "promptlar": {"ix_promptlar_kullanici_id", "ix_promptlar_kategori_id", "ix_promptlar_durum"},
    "degerlendirmeler": {"ix_degerlendirmeler_kullanici_id"},
    "kullanici_rozetleri": {"ix_kullanici_rozetleri_rozet_id"},
    "yenileme_jetonlari": {"ix_yenileme_jetonlari_kullanici_id"},
    "sifre_sifirlama_jetonlari": {"ix_sifre_sifirlama_jetonlari_kullanici_id"},
}


def _database_name(url: str) -> str:
    return urlparse(url).path.lstrip("/").split("?", 1)[0]


def alembic_config(url: str) -> Config:
    cfg = Config(str(BACKEND_ROOT / "alembic.ini"))
    cfg.set_main_option("sqlalchemy.url", url.replace("%", "%%"))
    return cfg


def _utc_naive() -> datetime:
    return datetime.now(UTC).replace(tzinfo=None)


def _reject(session: Session, obj: object) -> None:
    """Başarısız yazmayı savepoint ile dener; dış işlemdeki satırlar durur."""
    try:
        with session.begin_nested():
            session.add(obj)
            session.flush()
            raise AssertionError("kısıt ihlali bekleniyordu")
    except IntegrityError:
        return


@pytest.fixture(scope="module")
def engine() -> Iterator[Engine]:
    global _TEST_URL
    url = os.environ.get("TEST_DATABASE_URL")
    if not url:
        pytest.fail("TEST_DATABASE_URL tanımlı değil.")
    name = _database_name(url)
    if not name.endswith("_test"):
        pytest.fail(f"TEST_DATABASE_URL veritabanı adı _test ile bitmelidir: {name}")
    _TEST_URL = url
    eng = create_engine(url, pool_pre_ping=True, poolclass=NullPool)
    with eng.begin() as conn:
        conn.execute(text("DROP SCHEMA IF EXISTS public CASCADE"))
        conn.execute(text("CREATE SCHEMA public"))
    command.upgrade(alembic_config(url), "head")
    yield eng
    eng.dispose()


@pytest.fixture
def db_session(engine: Engine) -> Iterator[Session]:
    with engine.begin() as conn:
        conn.execute(TRUNCATE_SQL)
    session = create_session_factory(engine)()
    try:
        yield session
    finally:
        session.rollback()
        session.close()
        with engine.begin() as conn:
            conn.execute(TRUNCATE_SQL)


def _rol(session: Session, ad: str = "Sahte Rol") -> Rol:
    row = Rol(rol_adi=ad, aciklama="Sahte açıklama")
    session.add(row)
    session.flush()
    return row


def _kullanici(
    session: Session,
    rol_id: int | None = None,
    eposta: str = "sahte.ogrenci@example.com",
) -> Kullanici:
    row = Kullanici(
        rol_id=rol_id,
        ad_soyad="Sahte Kullanıcı",
        eposta=eposta,
        sifre_hash=SAHTE_HASH,
        kvkk_onay_tarihi=_utc_naive(),
    )
    session.add(row)
    session.flush()
    return row


def _agac(session: Session) -> tuple[Modul, Ders, Alistirma]:
    modul = Modul(baslik="Sahte Modül", sira_no=1, seviye="baslangic")
    session.add(modul)
    session.flush()
    ders = Ders(
        modul_id=modul.modul_id,
        baslik="Sahte Ders",
        icerik="Sahte içerik",
        sira_no=1,
    )
    session.add(ders)
    session.flush()
    alistirma = Alistirma(
        ders_id=ders.ders_id,
        gorev_metni="Sahte görev",
        kriterler={"olcut": "aciklik", "agirlik": 1},
    )
    session.add(alistirma)
    session.flush()
    return modul, ders, alistirma


def test_tables_columns_and_types(engine: Engine) -> None:
    with engine.connect() as conn:
        found = conn.execute(
            text(
                "SELECT table_name, column_name, is_nullable, data_type, "
                "character_maximum_length "
                "FROM information_schema.columns "
                "WHERE table_schema = 'public' AND table_name = ANY(:tables)"
            ),
            {"tables": list(TABLES)},
        ).mappings()
        actual: dict[str, dict[str, tuple[bool, str, int | None]]] = {}
        for row in found:
            actual.setdefault(row["table_name"], {})[row["column_name"]] = (
                row["is_nullable"] == "YES",
                row["data_type"],
                row["character_maximum_length"],
            )
    assert set(actual) == set(TABLES)
    assert actual == EXPECTED_COLUMNS
    kullanici_cols = set(actual["kullanicilar"])
    assert kullanici_cols.isdisjoint(
        {"tc_kimlik", "telefon", "adres", "sifre", "parola", "dogum_tarihi"}
    )


def test_foreign_keys_match_delete_rules(engine: Engine) -> None:
    with engine.connect() as conn:
        rows = conn.execute(
            text(
                "SELECT src.relname AS table_name, att.attname AS column_name, "
                "dst.relname AS ref_table, pg_get_constraintdef(con.oid) AS defn "
                "FROM pg_constraint con "
                "JOIN pg_class src ON src.oid = con.conrelid "
                "JOIN pg_class dst ON dst.oid = con.confrelid "
                "JOIN pg_attribute att ON att.attrelid = src.oid AND att.attnum = con.conkey[1] "
                "WHERE con.contype = 'f' AND src.relnamespace = 'public'::regnamespace"
            )
        ).mappings()
        found = {
            (row["table_name"], row["column_name"]): (
                row["ref_table"],
                row["defn"].upper(),
            )
            for row in rows
        }
    assert set(found) == set(EXPECTED_DELETE)
    for key, (ref_table, ref_column, rule) in EXPECTED_DELETE.items():
        actual_table, defn = found[key]
        assert actual_table == ref_table
        assert f"REFERENCES {ref_table.upper()}({ref_column.upper()})" in defn
        assert f"ON DELETE {rule}" in defn


def test_checks_and_uniques(engine: Engine) -> None:
    with engine.connect() as conn:
        checks = conn.execute(
            text(
                "SELECT src.relname AS table_name, pg_get_constraintdef(con.oid) AS defn "
                "FROM pg_constraint con "
                "JOIN pg_class src ON src.oid = con.conrelid "
                "WHERE con.contype = 'c' AND src.relnamespace = 'public'::regnamespace"
            )
        ).mappings()
        uniques = conn.execute(
            text(
                "SELECT src.relname AS table_name, pg_get_constraintdef(con.oid) AS defn "
                "FROM pg_constraint con "
                "JOIN pg_class src ON src.oid = con.conrelid "
                "WHERE con.contype = 'u' AND src.relnamespace = 'public'::regnamespace"
            )
        ).mappings()
    check_text = " ".join(row["defn"] for row in checks)
    for token in (
        "baslangic",
        "orta",
        "ileri",
        "baslamadi",
        "devam",
        "tamamlandi",
        "beklemede",
        "yayinda",
        "reddedildi",
    ):
        assert token in check_text
    compact = check_text.replace(" ", "")
    assert "zorluk>=1" in compact and "zorluk<=5" in compact
    assert "skor>=0" in compact and "skor<=100" in compact
    assert "puan>=1" in compact and "puan<=5" in compact

    unique_text = " | ".join(f"{row['table_name']}:{row['defn']}" for row in uniques)
    assert "UNIQUE (rol_adi)" in unique_text
    assert "UNIQUE (eposta)" in unique_text
    assert "UNIQUE (ad)" in unique_text
    assert "UNIQUE (kullanici_id, ders_id)" in unique_text
    assert "UNIQUE (prompt_id, kullanici_id)" in unique_text
    assert "UNIQUE (jeton_ozeti)" in unique_text


def test_secondary_indexes(engine: Engine) -> None:
    from sqlalchemy import inspect

    insp = inspect(engine)
    for table, expected in REQUIRED_INDEXES.items():
        names = {idx["name"] for idx in insp.get_indexes(table)}
        assert expected <= names


def test_models_match_migration(engine: Engine) -> None:
    assert engine is not None
    command.check(alembic_config(_TEST_URL))


def test_server_defaults_are_utc(db_session: Session) -> None:
    db_session.execute(
        text(
            "INSERT INTO kullanicilar (ad_soyad, eposta, sifre_hash, kvkk_onay_tarihi) "
            "VALUES ('Sahte Kullanıcı', 'sahte.varsayilan@example.com', :sifre, "
            "TIMEZONE('utc', CURRENT_TIMESTAMP))"
        ),
        {"sifre": SAHTE_HASH},
    )
    db_session.execute(text("INSERT INTO moduller (baslik, sira_no) VALUES ('Sahte Modül', 1)"))
    db_session.execute(
        text(
            "INSERT INTO alistirmalar (gorev_metni, kriterler) "
            "VALUES ('Sahte görev', '{\"olcut\": \"aciklik\"}'::jsonb)"
        )
    )
    db_session.execute(text("INSERT INTO denemeler (prompt_metni) VALUES ('Sahte prompt')"))
    db_session.execute(
        text("INSERT INTO promptlar (baslik, metin) VALUES ('Sahte başlık', 'Sahte metin')")
    )
    kullanici = db_session.scalar(
        select(Kullanici).where(Kullanici.eposta == "sahte.varsayilan@example.com")
    )
    assert kullanici is not None
    assert kullanici.veli_onayi is False
    assert kullanici.toplam_puan == 0
    assert kullanici.aktif_mi is True
    assert kullanici.kayit_tarihi is not None
    assert abs((kullanici.kayit_tarihi - _utc_naive()).total_seconds()) < 120
    assert kullanici.basarisiz_giris_sayisi == 0
    assert kullanici.kilit_bitis is None
    assert kullanici.kvkk_metin_surumu == "v1"

    modul = db_session.scalars(select(Modul)).one()
    assert modul.yayinda_mi is False
    assert modul.seviye is None
    alistirma = db_session.scalars(select(Alistirma)).one()
    assert alistirma.azami_puan == 100
    deneme = db_session.scalars(select(Deneme)).one()
    assert deneme.deneme_tarihi is not None
    assert abs((deneme.deneme_tarihi - _utc_naive()).total_seconds()) < 120
    prompt = db_session.scalars(select(Prompt)).one()
    assert prompt.olusturma_tarihi is not None
    assert abs((prompt.olusturma_tarihi - _utc_naive()).total_seconds()) < 120


def test_unique_constraints(db_session: Session) -> None:
    _rol(db_session, "Tekil Rol")
    _reject(db_session, Rol(rol_adi="Tekil Rol"))
    _kullanici(db_session, eposta="bir@example.com")
    _reject(
        db_session,
        Kullanici(
            ad_soyad="Sahte İkinci",
            eposta="bir@example.com",
            sifre_hash=SAHTE_HASH,
            kvkk_onay_tarihi=_utc_naive(),
        ),
    )
    db_session.add(Kategori(ad="Tekil Kategori"))
    db_session.flush()
    _reject(db_session, Kategori(ad="Tekil Kategori"))

    user = _kullanici(db_session, eposta="ilerleme@example.com")
    _, ders, _alistirma = _agac(db_session)
    db_session.add(Ilerleme(kullanici_id=user.kullanici_id, ders_id=ders.ders_id, durum="devam"))
    db_session.flush()
    _reject(
        db_session,
        Ilerleme(kullanici_id=user.kullanici_id, ders_id=ders.ders_id, durum="baslamadi"),
    )

    kategori = db_session.scalars(select(Kategori)).one()
    prompt = Prompt(
        kullanici_id=user.kullanici_id,
        kategori_id=kategori.kategori_id,
        baslik="Sahte başlık",
        metin="Sahte metin",
        durum="beklemede",
    )
    db_session.add(prompt)
    db_session.flush()
    db_session.add(
        Degerlendirme(prompt_id=prompt.prompt_id, kullanici_id=user.kullanici_id, puan=3)
    )
    db_session.flush()
    _reject(
        db_session,
        Degerlendirme(prompt_id=prompt.prompt_id, kullanici_id=user.kullanici_id, puan=5),
    )


def test_not_null_constraints(db_session: Session) -> None:
    _reject(db_session, Rol(rol_adi=None))  # type: ignore[arg-type]
    _reject(
        db_session,
        Kullanici(
            ad_soyad=None,  # type: ignore[arg-type]
            eposta="bos@example.com",
            sifre_hash=SAHTE_HASH,
            kvkk_onay_tarihi=_utc_naive(),
        ),
    )
    _reject(
        db_session,
        Kullanici(
            ad_soyad="Sahte Kullanıcı",
            eposta=None,  # type: ignore[arg-type]
            sifre_hash=SAHTE_HASH,
            kvkk_onay_tarihi=_utc_naive(),
        ),
    )
    _reject(
        db_session,
        Kullanici(
            ad_soyad="Sahte Kullanıcı",
            eposta="hash@example.com",
            sifre_hash=None,  # type: ignore[arg-type]
            kvkk_onay_tarihi=_utc_naive(),
        ),
    )
    _reject(
        db_session,
        Kullanici(
            ad_soyad="Sahte Kullanıcı",
            eposta="kvkk@example.com",
            sifre_hash=SAHTE_HASH,
            kvkk_onay_tarihi=None,  # type: ignore[arg-type]
        ),
    )
    _reject(db_session, Modul(baslik=None, sira_no=1))  # type: ignore[arg-type]
    _reject(db_session, Modul(baslik="Başlık", sira_no=None))  # type: ignore[arg-type]
    _reject(db_session, Ders(baslik="Başlık", icerik=None, sira_no=1))  # type: ignore[arg-type]
    _reject(
        db_session,
        Alistirma(gorev_metni=None, kriterler={"olcut": "aciklik"}),  # type: ignore[arg-type]
    )
    # ORM None değeri JSON null yazabilir; kısıt SQL NULL'u reddeder.
    with pytest.raises(IntegrityError):
        with db_session.begin_nested():
            db_session.execute(
                text("INSERT INTO alistirmalar (gorev_metni, kriterler) VALUES ('Görev', NULL)")
            )
    _reject(db_session, Deneme(prompt_metni=None))  # type: ignore[arg-type]
    _reject(db_session, Kategori(ad=None))  # type: ignore[arg-type]
    _reject(db_session, Prompt(baslik=None, metin="Metin"))  # type: ignore[arg-type]
    _reject(db_session, Prompt(baslik="Başlık", metin=None))  # type: ignore[arg-type]
    _reject(db_session, Rozet(ad=None, kosul_puani=1))  # type: ignore[arg-type]
    _reject(db_session, Rozet(ad="Rozet", kosul_puani=None))  # type: ignore[arg-type]


@pytest.mark.parametrize("seviye", ["baslangic", "orta", "ileri"])
def test_seviye_accepts_schema_values(db_session: Session, seviye: str) -> None:
    db_session.add(Modul(baslik="Sahte Modül", sira_no=1, seviye=seviye))
    db_session.flush()


@pytest.mark.parametrize("seviye", ["uzman", "kolay"])
def test_seviye_rejects_other_values(db_session: Session, seviye: str) -> None:
    _reject(db_session, Modul(baslik="Sahte Modül", sira_no=1, seviye=seviye))


@pytest.mark.parametrize("zorluk", [1, 5])
def test_zorluk_bounds(db_session: Session, zorluk: int) -> None:
    db_session.add(Alistirma(gorev_metni="Görev", kriterler={"olcut": "aciklik"}, zorluk=zorluk))
    db_session.flush()


@pytest.mark.parametrize("zorluk", [0, 6])
def test_zorluk_out_of_range(db_session: Session, zorluk: int) -> None:
    _reject(
        db_session,
        Alistirma(gorev_metni="Görev", kriterler={"olcut": "aciklik"}, zorluk=zorluk),
    )


@pytest.mark.parametrize("skor", [0, 100])
def test_skor_bounds(db_session: Session, skor: int) -> None:
    db_session.add(Deneme(prompt_metni="Sahte prompt", skor=skor))
    db_session.flush()


@pytest.mark.parametrize("skor", [-1, 101])
def test_skor_out_of_range(db_session: Session, skor: int) -> None:
    _reject(db_session, Deneme(prompt_metni="Sahte prompt", skor=skor))


@pytest.mark.parametrize("durum", ["baslamadi", "devam", "tamamlandi"])
def test_ilerleme_durum_values(db_session: Session, durum: str) -> None:
    db_session.add(Ilerleme(durum=durum))
    db_session.flush()


def test_ilerleme_durum_rejects_other_value(db_session: Session) -> None:
    _reject(db_session, Ilerleme(durum="bitti"))


@pytest.mark.parametrize("durum", ["beklemede", "yayinda", "reddedildi"])
def test_prompt_durum_values(db_session: Session, durum: str) -> None:
    db_session.add(Prompt(baslik="Başlık", metin="Metin", durum=durum))
    db_session.flush()


def test_prompt_durum_rejects_other_value(db_session: Session) -> None:
    _reject(db_session, Prompt(baslik="Başlık", metin="Metin", durum="silindi"))


@pytest.mark.parametrize("puan", [1, 5])
def test_puan_bounds(db_session: Session, puan: int) -> None:
    db_session.add(Degerlendirme(puan=puan))
    db_session.flush()


@pytest.mark.parametrize("puan", [0, 6])
def test_puan_out_of_range(db_session: Session, puan: int) -> None:
    _reject(db_session, Degerlendirme(puan=puan))


def test_missing_rol_foreign_key_rejected(db_session: Session) -> None:
    _reject(
        db_session,
        Kullanici(
            rol_id=999_999,
            ad_soyad="Sahte Kullanıcı",
            eposta="fk@example.com",
            sifre_hash=SAHTE_HASH,
            kvkk_onay_tarihi=_utc_naive(),
        ),
    )


def test_rol_delete_restricted_when_user_exists(db_session: Session) -> None:
    rol = _rol(db_session)
    user = _kullanici(db_session, rol_id=rol.rol_id)
    rol_id = rol.rol_id
    user_id = user.kullanici_id
    try:
        with db_session.begin_nested():
            db_session.delete(rol)
            db_session.flush()
            raise AssertionError("RESTRICT bekleniyordu")
    except IntegrityError:
        pass
    db_session.expire_all()
    assert db_session.get(Kullanici, user_id) is not None
    assert db_session.get(Rol, rol_id) is not None


def test_modul_delete_cascades_ders(db_session: Session) -> None:
    modul, ders, alistirma = _agac(db_session)
    ders_id = ders.ders_id
    alistirma_id = alistirma.alistirma_id
    db_session.delete(modul)
    db_session.flush()
    db_session.expire_all()
    assert db_session.get(Ders, ders_id) is None
    assert db_session.get(Alistirma, alistirma_id) is None


def test_ders_delete_cascades_alistirma_and_ilerleme(db_session: Session) -> None:
    user = _kullanici(db_session)
    modul, ders, alistirma = _agac(db_session)
    ilerleme = Ilerleme(kullanici_id=user.kullanici_id, ders_id=ders.ders_id, durum="tamamlandi")
    db_session.add(ilerleme)
    db_session.flush()
    ilerleme_id = ilerleme.ilerleme_id
    alistirma_id = alistirma.alistirma_id
    modul_id = modul.modul_id
    db_session.delete(ders)
    db_session.flush()
    db_session.expire_all()
    assert db_session.get(Alistirma, alistirma_id) is None
    assert db_session.get(Ilerleme, ilerleme_id) is None
    assert db_session.get(Modul, modul_id) is not None


def test_kullanici_delete_cascades_and_anonymizes_prompt(db_session: Session) -> None:
    rol = _rol(db_session)
    user = _kullanici(db_session, rol_id=rol.rol_id)
    _modul, ders, alistirma = _agac(db_session)
    deneme = Deneme(
        kullanici_id=user.kullanici_id,
        alistirma_id=alistirma.alistirma_id,
        prompt_metni="Sahte prompt",
    )
    ilerleme = Ilerleme(kullanici_id=user.kullanici_id, ders_id=ders.ders_id, durum="devam")
    kategori = Kategori(ad="Sahte Kategori")
    db_session.add_all([deneme, ilerleme, kategori])
    db_session.flush()
    prompt = Prompt(
        kullanici_id=user.kullanici_id,
        kategori_id=kategori.kategori_id,
        baslik="Sahte başlık",
        metin="Sahte metin",
        durum="yayinda",
    )
    rozet = Rozet(ad="Sahte Rozet", kosul_puani=10)
    db_session.add_all([prompt, rozet])
    db_session.flush()
    degerlendirme = Degerlendirme(
        prompt_id=prompt.prompt_id, kullanici_id=user.kullanici_id, puan=4, yorum="Sahte yorum"
    )
    link = KullaniciRozeti(kullanici_id=user.kullanici_id, rozet_id=rozet.rozet_id)
    db_session.add_all([degerlendirme, link])
    db_session.flush()
    deneme_id = deneme.deneme_id
    ilerleme_id = ilerleme.ilerleme_id
    degerlendirme_id = degerlendirme.degerlendirme_id
    prompt_id = prompt.prompt_id
    rozet_id = rozet.rozet_id
    yenileme = YenilemeJetonu(
        kullanici_id=user.kullanici_id,
        jeton_ozeti="a" * 64,
        bitis_zamani=_utc_naive(),
    )
    sifirlama = SifreSifirlamaJetonu(
        kullanici_id=user.kullanici_id,
        jeton_ozeti="b" * 64,
        bitis_zamani=_utc_naive(),
    )
    db_session.add_all([yenileme, sifirlama])
    db_session.flush()
    yenileme_id = yenileme.jeton_id
    sifirlama_id = sifirlama.jeton_id
    db_session.delete(user)
    db_session.flush()
    db_session.expire_all()
    assert db_session.get(Deneme, deneme_id) is None
    assert db_session.get(Ilerleme, ilerleme_id) is None
    assert db_session.get(Degerlendirme, degerlendirme_id) is None
    assert db_session.get(KullaniciRozeti, (user.kullanici_id, rozet_id)) is None
    assert db_session.get(YenilemeJetonu, yenileme_id) is None
    assert db_session.get(SifreSifirlamaJetonu, sifirlama_id) is None
    kalan = db_session.get(Prompt, prompt_id)
    assert kalan is not None
    assert kalan.kullanici_id is None
    assert db_session.get(Rozet, rozet_id) is not None
    assert db_session.get(Rol, rol.rol_id) is not None


def test_alistirma_delete_restricted_when_deneme_exists(db_session: Session) -> None:
    user = _kullanici(db_session)
    _modul, _ders, alistirma = _agac(db_session)
    db_session.add(
        Deneme(
            kullanici_id=user.kullanici_id,
            alistirma_id=alistirma.alistirma_id,
            prompt_metni="Sahte prompt",
        )
    )
    db_session.flush()
    alistirma_id = alistirma.alistirma_id
    try:
        with db_session.begin_nested():
            db_session.delete(alistirma)
            db_session.flush()
            raise AssertionError("RESTRICT bekleniyordu")
    except IntegrityError:
        pass
    db_session.expire_all()
    assert db_session.get(Alistirma, alistirma_id) is not None


def test_kategori_delete_restricted_when_prompt_exists(db_session: Session) -> None:
    kategori = Kategori(ad="Silinmez Kategori")
    db_session.add(kategori)
    db_session.flush()
    db_session.add(
        Prompt(
            kategori_id=kategori.kategori_id,
            baslik="Sahte başlık",
            metin="Sahte metin",
            durum="beklemede",
        )
    )
    db_session.flush()
    kategori_id = kategori.kategori_id
    try:
        with db_session.begin_nested():
            db_session.delete(kategori)
            db_session.flush()
            raise AssertionError("RESTRICT bekleniyordu")
    except IntegrityError:
        pass
    db_session.expire_all()
    assert db_session.get(Kategori, kategori_id) is not None


def test_prompt_delete_cascades_degerlendirme(db_session: Session) -> None:
    user = _kullanici(db_session)
    prompt = Prompt(baslik="Sahte başlık", metin="Sahte metin", durum="beklemede")
    db_session.add(prompt)
    db_session.flush()
    degerlendirme = Degerlendirme(
        prompt_id=prompt.prompt_id, kullanici_id=user.kullanici_id, puan=2
    )
    db_session.add(degerlendirme)
    db_session.flush()
    degerlendirme_id = degerlendirme.degerlendirme_id
    db_session.delete(prompt)
    db_session.flush()
    db_session.expire_all()
    assert db_session.get(Degerlendirme, degerlendirme_id) is None
    assert db_session.get(Kullanici, user.kullanici_id) is not None


def test_rozet_delete_cascades_link(db_session: Session) -> None:
    user = _kullanici(db_session)
    rozet = Rozet(ad="Silinen Rozet", kosul_puani=5)
    db_session.add(rozet)
    db_session.flush()
    db_session.add(KullaniciRozeti(kullanici_id=user.kullanici_id, rozet_id=rozet.rozet_id))
    db_session.flush()
    db_session.delete(rozet)
    db_session.flush()
    db_session.expire_all()
    assert db_session.get(KullaniciRozeti, (user.kullanici_id, rozet.rozet_id)) is None
    assert db_session.get(Kullanici, user.kullanici_id) is not None


def test_seed_is_idempotent_and_has_no_people(db_session: Session) -> None:
    seed(db_session)
    seed(db_session)
    assert {row.rol_adi for row in db_session.scalars(select(Rol))} == {ad for ad, _ in ROLES}
    assert {row.ad for row in db_session.scalars(select(Kategori))} == set(CATEGORIES)
    assert {(row.ad, row.kosul_puani) for row in db_session.scalars(select(Rozet))} == {
        (ad, puan) for ad, _aciklama, puan in BADGES
    }
    assert db_session.scalar(select(Kullanici.kullanici_id)) is None


def test_zz_migration_downgrade_and_upgrade(engine: Engine) -> None:
    from sqlalchemy import inspect

    cfg = alembic_config(_TEST_URL)
    try:
        command.downgrade(cfg, "base")
        # alembic_version tablosu migration dışında kalır; uygulama tabloları gider.
        assert set(inspect(engine).get_table_names()) <= {"alembic_version"}
    finally:
        command.upgrade(cfg, "head")
    assert set(TABLES) <= set(inspect(engine).get_table_names())
