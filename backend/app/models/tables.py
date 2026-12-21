"""SQLAlchemy modelleri.

Tek kaynak: docs/veritabani_semasi.md (Bölüm 11–12).
TIMESTAMP sütunları saat dilimsizdir; varsayılan değer UTC'dir.
"""

from datetime import datetime
from typing import Any

from sqlalchemy import (
    BigInteger,
    Boolean,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    SmallInteger,
    String,
    Text,
    UniqueConstraint,
    false,
    text,
    true,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base

# PostgreSQL TIMESTAMP WITHOUT TIME ZONE. Değer UTC olarak yazılır.
UTC_NOW = text("(TIMEZONE('utc', CURRENT_TIMESTAMP))")


class Rol(Base):
    __tablename__ = "roller"

    rol_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    rol_adi: Mapped[str] = mapped_column(String(30), unique=True)
    aciklama: Mapped[str | None] = mapped_column(String(200))


class Kullanici(Base):
    __tablename__ = "kullanicilar"
    __table_args__ = (
        Index("ix_kullanicilar_rol_id", "rol_id"),
        Index("ix_kullanicilar_silme_zamani", "silme_zamani"),
    )

    kullanici_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    rol_id: Mapped[int | None] = mapped_column(
        ForeignKey("roller.rol_id", ondelete="RESTRICT"),
    )
    ad_soyad: Mapped[str] = mapped_column(String(100))
    eposta: Mapped[str] = mapped_column(String(150), unique=True)
    sifre_hash: Mapped[str] = mapped_column(String(255))
    dogum_yili: Mapped[int | None] = mapped_column(SmallInteger)
    veli_onayi: Mapped[bool | None] = mapped_column(Boolean, server_default=false(), default=False)
    kvkk_onay_tarihi: Mapped[datetime] = mapped_column(DateTime(timezone=False))
    toplam_puan: Mapped[int | None] = mapped_column(Integer, server_default=text("0"), default=0)
    aktif_mi: Mapped[bool | None] = mapped_column(Boolean, server_default=true(), default=True)
    kayit_tarihi: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=False), server_default=UTC_NOW
    )
    basarisiz_giris_sayisi: Mapped[int] = mapped_column(
        Integer, nullable=False, server_default=text("0"), default=0
    )
    kilit_bitis: Mapped[datetime | None] = mapped_column(DateTime(timezone=False))
    silme_zamani: Mapped[datetime | None] = mapped_column(DateTime(timezone=False))
    kvkk_metin_surumu: Mapped[str] = mapped_column(
        String(20), nullable=False, server_default=text("'v1'"), default="v1"
    )


class YenilemeJetonu(Base):
    __tablename__ = "yenileme_jetonlari"
    __table_args__ = (Index("ix_yenileme_jetonlari_kullanici_id", "kullanici_id"),)

    jeton_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    kullanici_id: Mapped[int] = mapped_column(
        ForeignKey("kullanicilar.kullanici_id", ondelete="CASCADE"),
        nullable=False,
    )
    jeton_ozeti: Mapped[str] = mapped_column(String(64), unique=True, nullable=False)
    olusturma_zamani: Mapped[datetime] = mapped_column(
        DateTime(timezone=False), nullable=False, server_default=UTC_NOW
    )
    bitis_zamani: Mapped[datetime] = mapped_column(DateTime(timezone=False), nullable=False)
    iptal_edildi_mi: Mapped[bool] = mapped_column(
        Boolean, nullable=False, server_default=false(), default=False
    )


class SifreSifirlamaJetonu(Base):
    __tablename__ = "sifre_sifirlama_jetonlari"
    __table_args__ = (Index("ix_sifre_sifirlama_jetonlari_kullanici_id", "kullanici_id"),)

    jeton_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    kullanici_id: Mapped[int] = mapped_column(
        ForeignKey("kullanicilar.kullanici_id", ondelete="CASCADE"),
        nullable=False,
    )
    jeton_ozeti: Mapped[str] = mapped_column(String(64), unique=True, nullable=False)
    bitis_zamani: Mapped[datetime] = mapped_column(DateTime(timezone=False), nullable=False)
    kullanildi_mi: Mapped[bool] = mapped_column(
        Boolean, nullable=False, server_default=false(), default=False
    )


class Modul(Base):
    __tablename__ = "moduller"
    __table_args__ = (
        CheckConstraint(
            "seviye IN ('baslangic', 'orta', 'ileri')",
            name="seviye",
        ),
        Index("ix_moduller_yayinda_mi", "yayinda_mi"),
    )

    modul_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    baslik: Mapped[str] = mapped_column(String(150))
    aciklama: Mapped[str | None] = mapped_column(Text)
    seviye: Mapped[str | None] = mapped_column(String(20))
    sira_no: Mapped[int] = mapped_column(SmallInteger)
    yayinda_mi: Mapped[bool | None] = mapped_column(Boolean, server_default=false(), default=False)


class Ders(Base):
    __tablename__ = "dersler"
    __table_args__ = (Index("ix_dersler_modul_id", "modul_id"),)

    ders_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    modul_id: Mapped[int | None] = mapped_column(
        ForeignKey("moduller.modul_id", ondelete="CASCADE"),
    )
    baslik: Mapped[str] = mapped_column(String(150))
    icerik: Mapped[str] = mapped_column(Text)
    gorsel_yolu: Mapped[str | None] = mapped_column(String(240))
    gorsel_alternatif_metni: Mapped[str | None] = mapped_column(String(150))
    sure_dk: Mapped[int | None] = mapped_column(SmallInteger)
    sira_no: Mapped[int] = mapped_column(SmallInteger)


class Alistirma(Base):
    __tablename__ = "alistirmalar"
    __table_args__ = (
        CheckConstraint("zorluk BETWEEN 1 AND 5", name="zorluk"),
        Index("ix_alistirmalar_ders_id", "ders_id"),
    )

    alistirma_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    ders_id: Mapped[int | None] = mapped_column(
        ForeignKey("dersler.ders_id", ondelete="CASCADE"),
    )
    gorev_metni: Mapped[str] = mapped_column(Text)
    kriterler: Mapped[Any] = mapped_column(JSONB)
    zorluk: Mapped[int | None] = mapped_column(SmallInteger)
    azami_puan: Mapped[int | None] = mapped_column(
        SmallInteger, server_default=text("100"), default=100
    )


class IcerikDegisikligi(Base):
    __tablename__ = "icerik_degisiklikleri"
    __table_args__ = (Index("ix_icerik_degisiklikleri_kullanici_id", "kullanici_id"),)

    degisiklik_id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    kullanici_id: Mapped[int | None] = mapped_column(
        ForeignKey("kullanicilar.kullanici_id", ondelete="SET NULL"),
    )
    kaynak: Mapped[str] = mapped_column(String(15))
    kaynak_id: Mapped[int] = mapped_column(Integer)
    islem: Mapped[str] = mapped_column(String(15))
    zaman: Mapped[datetime] = mapped_column(DateTime(timezone=False), server_default=UTC_NOW)


class Deneme(Base):
    __tablename__ = "denemeler"
    __table_args__ = (
        CheckConstraint("skor BETWEEN 0 AND 100", name="skor"),
        Index("ix_denemeler_kullanici_id", "kullanici_id"),
        Index("ix_denemeler_alistirma_id", "alistirma_id"),
    )

    deneme_id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    kullanici_id: Mapped[int | None] = mapped_column(
        ForeignKey("kullanicilar.kullanici_id", ondelete="CASCADE"),
    )
    alistirma_id: Mapped[int | None] = mapped_column(
        ForeignKey("alistirmalar.alistirma_id", ondelete="RESTRICT"),
    )
    prompt_metni: Mapped[str] = mapped_column(Text)
    yz_yaniti: Mapped[str | None] = mapped_column(Text)
    skor: Mapped[int | None] = mapped_column(SmallInteger)
    geri_bildirim: Mapped[str | None] = mapped_column(Text)
    ornek_sonuc: Mapped[bool] = mapped_column(Boolean, server_default=false(), default=False)
    itiraz_zamani: Mapped[datetime | None] = mapped_column(DateTime(timezone=False))
    deneme_tarihi: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=False), server_default=UTC_NOW
    )


class YzIstegi(Base):
    __tablename__ = "yz_istekleri"
    __table_args__ = (Index("ix_yz_istekleri_kullanici_zaman", "kullanici_id", "zaman"),)

    istek_id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    kullanici_id: Mapped[int] = mapped_column(
        ForeignKey("kullanicilar.kullanici_id", ondelete="CASCADE")
    )
    zaman: Mapped[datetime] = mapped_column(DateTime(timezone=False))
    belirtec_sayisi: Mapped[int | None] = mapped_column(Integer)


class Ilerleme(Base):
    __tablename__ = "ilerlemeler"
    __table_args__ = (
        CheckConstraint(
            "durum IN ('baslamadi', 'devam', 'tamamlandi')",
            name="durum",
        ),
        UniqueConstraint("kullanici_id", "ders_id", name="uq_ilerlemeler_kullanici_ders"),
        Index("ix_ilerlemeler_ders_id", "ders_id"),
    )

    ilerleme_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    kullanici_id: Mapped[int | None] = mapped_column(
        ForeignKey("kullanicilar.kullanici_id", ondelete="CASCADE"),
    )
    ders_id: Mapped[int | None] = mapped_column(
        ForeignKey("dersler.ders_id", ondelete="CASCADE"),
    )
    durum: Mapped[str | None] = mapped_column(String(15))
    tamamlanma_tarihi: Mapped[datetime | None] = mapped_column(DateTime(timezone=False))


class Kategori(Base):
    __tablename__ = "kategoriler"

    kategori_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    ad: Mapped[str] = mapped_column(String(60), unique=True)


class Prompt(Base):
    __tablename__ = "promptlar"
    __table_args__ = (
        CheckConstraint(
            "durum IN ('beklemede', 'yayinda', 'reddedildi')",
            name="durum",
        ),
        Index("ix_promptlar_kullanici_id", "kullanici_id"),
        Index("ix_promptlar_kategori_id", "kategori_id"),
        Index("ix_promptlar_durum", "durum"),
    )

    prompt_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    kullanici_id: Mapped[int | None] = mapped_column(
        ForeignKey("kullanicilar.kullanici_id", ondelete="SET NULL"),
    )
    kategori_id: Mapped[int | None] = mapped_column(
        ForeignKey("kategoriler.kategori_id", ondelete="RESTRICT"),
    )
    baslik: Mapped[str] = mapped_column(String(150))
    metin: Mapped[str] = mapped_column(Text)
    durum: Mapped[str | None] = mapped_column(String(15))
    olusturma_tarihi: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=False), server_default=UTC_NOW
    )


class PromptSikayeti(Base):
    __tablename__ = "prompt_sikayetleri"
    __table_args__ = (
        Index(
            "uq_prompt_sikayetleri_acik",
            "prompt_id",
            "kullanici_id",
            unique=True,
            postgresql_where=text("cozuldu_mu = false"),
        ),
        Index("ix_prompt_sikayetleri_kullanici_id", "kullanici_id"),
    )

    sikayet_id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    prompt_id: Mapped[int] = mapped_column(ForeignKey("promptlar.prompt_id", ondelete="CASCADE"))
    kullanici_id: Mapped[int] = mapped_column(
        ForeignKey("kullanicilar.kullanici_id", ondelete="CASCADE")
    )
    neden: Mapped[str] = mapped_column(String(20))
    cozuldu_mu: Mapped[bool] = mapped_column(Boolean, server_default=false())
    zaman: Mapped[datetime] = mapped_column(DateTime(timezone=False), server_default=UTC_NOW)


class PromptModerasyonu(Base):
    __tablename__ = "prompt_moderasyonlari"
    __table_args__ = (
        Index("ix_prompt_moderasyonlari_prompt_id", "prompt_id"),
        Index("ix_prompt_moderasyonlari_kullanici_id", "kullanici_id"),
    )

    moderasyon_id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    prompt_id: Mapped[int] = mapped_column(ForeignKey("promptlar.prompt_id", ondelete="CASCADE"))
    kullanici_id: Mapped[int | None] = mapped_column(
        ForeignKey("kullanicilar.kullanici_id", ondelete="SET NULL")
    )
    karar: Mapped[str] = mapped_column(String(15))
    gerekce: Mapped[str | None] = mapped_column(String(500))
    zaman: Mapped[datetime] = mapped_column(DateTime(timezone=False), server_default=UTC_NOW)


class Degerlendirme(Base):
    __tablename__ = "degerlendirmeler"
    __table_args__ = (
        CheckConstraint("puan BETWEEN 1 AND 5", name="puan"),
        UniqueConstraint("prompt_id", "kullanici_id", name="uq_degerlendirmeler_prompt_kullanici"),
        Index("ix_degerlendirmeler_kullanici_id", "kullanici_id"),
    )

    degerlendirme_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    prompt_id: Mapped[int | None] = mapped_column(
        ForeignKey("promptlar.prompt_id", ondelete="CASCADE"),
    )
    kullanici_id: Mapped[int | None] = mapped_column(
        ForeignKey("kullanicilar.kullanici_id", ondelete="CASCADE"),
    )
    puan: Mapped[int | None] = mapped_column(SmallInteger)
    yorum: Mapped[str | None] = mapped_column(String(500))


class Rozet(Base):
    __tablename__ = "rozetler"

    rozet_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    ad: Mapped[str] = mapped_column(String(60))
    aciklama: Mapped[str | None] = mapped_column(String(200))
    kosul_puani: Mapped[int] = mapped_column(Integer)


class KullaniciRozeti(Base):
    __tablename__ = "kullanici_rozetleri"
    __table_args__ = (Index("ix_kullanici_rozetleri_rozet_id", "rozet_id"),)

    kullanici_id: Mapped[int] = mapped_column(
        ForeignKey("kullanicilar.kullanici_id", ondelete="CASCADE"),
        primary_key=True,
    )
    rozet_id: Mapped[int] = mapped_column(
        ForeignKey("rozetler.rozet_id", ondelete="CASCADE"),
        primary_key=True,
    )
    kazanma_tarihi: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=False), server_default=UTC_NOW
    )
