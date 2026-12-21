"""Hesap silme zamanlaması ve önceki gerçek denemelerin ilerleme kaydı."""

import sqlalchemy as sa

from alembic import op

revision = "e4c0a38d0753"
down_revision = "d3b9f27c0642"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("kullanicilar", sa.Column("silme_zamani", sa.DateTime()))
    op.create_index("ix_kullanicilar_silme_zamani", "kullanicilar", ["silme_zamani"])
    op.execute(
        """
        WITH asil_denemeler AS (
            SELECT d.kullanici_id, a.ders_id, d.alistirma_id, MAX(d.deneme_tarihi) AS zaman
            FROM denemeler d
            JOIN alistirmalar a USING (alistirma_id)
            JOIN kullanicilar k USING (kullanici_id)
            JOIN roller r USING (rol_id)
            WHERE d.skor IS NOT NULL AND NOT d.ornek_sonuc AND r.rol_adi = 'Öğrenci'
                AND a.ders_id IS NOT NULL
            GROUP BY d.kullanici_id, a.ders_id, d.alistirma_id
        ), ders_ozeti AS (
            SELECT d.kullanici_id, d.ders_id, MAX(d.zaman) AS zaman,
                   COUNT(*) = (SELECT COUNT(*) FROM alistirmalar a WHERE a.ders_id = d.ders_id)
                      AS bitti
            FROM asil_denemeler d GROUP BY d.kullanici_id, d.ders_id
        )
        INSERT INTO ilerlemeler (kullanici_id, ders_id, durum, tamamlanma_tarihi)
        SELECT kullanici_id, ders_id, CASE WHEN bitti THEN 'tamamlandi' ELSE 'devam' END,
               CASE WHEN bitti THEN zaman END
        FROM ders_ozeti
        ON CONFLICT (kullanici_id, ders_id) DO NOTHING
        """
    )
    op.execute(
        """
        WITH en_iyi AS (
            SELECT d.kullanici_id, d.alistirma_id, MAX(d.skor) AS skor
            FROM denemeler d
            JOIN kullanicilar k USING (kullanici_id)
            JOIN roller r USING (rol_id)
            WHERE d.skor IS NOT NULL AND NOT d.ornek_sonuc AND r.rol_adi = 'Öğrenci'
            GROUP BY d.kullanici_id, d.alistirma_id
        ), puanlar AS (
            SELECT e.kullanici_id, SUM(e.skor * COALESCE(a.azami_puan, 100) / 100) AS puan
            FROM en_iyi e JOIN alistirmalar a USING (alistirma_id) GROUP BY e.kullanici_id
        )
        UPDATE kullanicilar k SET toplam_puan = GREATEST(COALESCE(k.toplam_puan, 0), p.puan)
        FROM puanlar p WHERE p.kullanici_id = k.kullanici_id
        """
    )
    op.execute(
        """
        INSERT INTO kullanici_rozetleri (kullanici_id, rozet_id)
        SELECT k.kullanici_id, b.rozet_id
        FROM kullanicilar k JOIN roller r USING (rol_id)
        JOIN rozetler b ON k.toplam_puan >= b.kosul_puani
        WHERE r.rol_adi = 'Öğrenci'
        ON CONFLICT (kullanici_id, rozet_id) DO NOTHING
        """
    )


def downgrade() -> None:
    op.drop_column("kullanicilar", "silme_zamani")
