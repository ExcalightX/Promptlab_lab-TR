"""faz3 kimlik

Revision ID: a3c8f1e24b90
Revises: 0f9e26a82142
Create Date: 2026-12-20 19:40:00.000000

"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

revision: str = "a3c8f1e24b90"
down_revision: str | Sequence[str] | None = "0f9e26a82142"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column(
        "kullanicilar",
        sa.Column(
            "basarisiz_giris_sayisi",
            sa.Integer(),
            server_default=sa.text("0"),
            nullable=False,
        ),
    )
    op.add_column("kullanicilar", sa.Column("kilit_bitis", sa.DateTime(), nullable=True))
    op.add_column(
        "kullanicilar",
        sa.Column(
            "kvkk_metin_surumu",
            sa.String(length=20),
            server_default=sa.text("'v1'"),
            nullable=False,
        ),
    )
    op.create_table(
        "yenileme_jetonlari",
        sa.Column("jeton_id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("kullanici_id", sa.Integer(), nullable=False),
        sa.Column("jeton_ozeti", sa.String(length=64), nullable=False),
        sa.Column(
            "olusturma_zamani",
            sa.DateTime(),
            server_default=sa.text("(TIMEZONE('utc', CURRENT_TIMESTAMP))"),
            nullable=False,
        ),
        sa.Column("bitis_zamani", sa.DateTime(), nullable=False),
        sa.Column(
            "iptal_edildi_mi",
            sa.Boolean(),
            server_default=sa.text("false"),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(
            ["kullanici_id"],
            ["kullanicilar.kullanici_id"],
            name=op.f("fk_yenileme_jetonlari_kullanici_id_kullanicilar"),
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("jeton_id", name=op.f("pk_yenileme_jetonlari")),
        sa.UniqueConstraint("jeton_ozeti", name=op.f("uq_yenileme_jetonlari_jeton_ozeti")),
    )
    op.create_index(
        "ix_yenileme_jetonlari_kullanici_id",
        "yenileme_jetonlari",
        ["kullanici_id"],
        unique=False,
    )
    op.create_table(
        "sifre_sifirlama_jetonlari",
        sa.Column("jeton_id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("kullanici_id", sa.Integer(), nullable=False),
        sa.Column("jeton_ozeti", sa.String(length=64), nullable=False),
        sa.Column("bitis_zamani", sa.DateTime(), nullable=False),
        sa.Column(
            "kullanildi_mi",
            sa.Boolean(),
            server_default=sa.text("false"),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(
            ["kullanici_id"],
            ["kullanicilar.kullanici_id"],
            name=op.f("fk_sifre_sifirlama_jetonlari_kullanici_id_kullanicilar"),
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("jeton_id", name=op.f("pk_sifre_sifirlama_jetonlari")),
        sa.UniqueConstraint("jeton_ozeti", name=op.f("uq_sifre_sifirlama_jetonlari_jeton_ozeti")),
    )
    op.create_index(
        "ix_sifre_sifirlama_jetonlari_kullanici_id",
        "sifre_sifirlama_jetonlari",
        ["kullanici_id"],
        unique=False,
    )


def downgrade() -> None:
    op.drop_index(
        "ix_sifre_sifirlama_jetonlari_kullanici_id",
        table_name="sifre_sifirlama_jetonlari",
    )
    op.drop_table("sifre_sifirlama_jetonlari")
    op.drop_index("ix_yenileme_jetonlari_kullanici_id", table_name="yenileme_jetonlari")
    op.drop_table("yenileme_jetonlari")
    op.drop_column("kullanicilar", "kvkk_metin_surumu")
    op.drop_column("kullanicilar", "kilit_bitis")
    op.drop_column("kullanicilar", "basarisiz_giris_sayisi")
