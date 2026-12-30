"""Örnek veri. Gerçek kişi verisi içermez. İkinci çalıştırmada satır çoğaltmaz."""

import logging

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.learning_seed import seed_learning
from app.db.meslek_seed import seed_professions
from app.db.session import session_scope
from app.models import Kategori, Rol, Rozet

logger = logging.getLogger("promptlab.seed")

ROLES: tuple[tuple[str, str], ...] = (
    ("Öğrenci", "Öğrenme modüllerini ve alıştırmaları kullanan rol."),
    ("Eğitmen", "Ders ve alıştırma içeriğini yöneten rol."),
    ("Yönetici", "Platform kullanıcılarını ve içeriği yöneten rol."),
)

# Kütüphane kategorileri: açıkça örnek / sahte kayıtlar.
CATEGORIES: tuple[str, ...] = (
    "Örnek Özetleme",
    "Örnek Metin Düzenleme",
    "Örnek Soru Hazırlama",
)

# Rozet tanımları: açıkça örnek / sahte kayıtlar. Kullanıcı satırı eklenmez.
BADGES: tuple[tuple[str, str, int], ...] = (
    ("Örnek İlk Adım", "Sahte veri: ilk puan eşiği.", 10),
    ("Örnek Düzenli Çalışma", "Sahte veri: orta puan eşiği.", 50),
    ("Örnek Usta", "Sahte veri: yüksek puan eşiği.", 100),
)


def seed(session: Session) -> None:
    session.flush()
    for ad, aciklama in ROLES:
        if session.scalar(select(Rol.rol_id).where(Rol.rol_adi == ad)) is None:
            session.add(Rol(rol_adi=ad, aciklama=aciklama))
    for ad in CATEGORIES:
        if session.scalar(select(Kategori.kategori_id).where(Kategori.ad == ad)) is None:
            session.add(Kategori(ad=ad))
    for ad, aciklama, puan in BADGES:
        if session.scalar(select(Rozet.rozet_id).where(Rozet.ad == ad)) is None:
            session.add(Rozet(ad=ad, aciklama=aciklama, kosul_puani=puan))
    session.flush()


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s %(message)s")
    with session_scope() as session:
        seed(session)
        seed_learning(session)
        seed_professions(session)
    logger.info("Örnek rol, kategori, rozet ve öğrenme içerikleri hazır.")


if __name__ == "__main__":
    main()
