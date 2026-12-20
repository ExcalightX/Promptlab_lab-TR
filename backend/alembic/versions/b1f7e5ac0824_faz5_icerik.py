"""Ders görselleri ve içerik değişikliği kayıtları."""

import sqlalchemy as sa

from alembic import op

revision = "b1f7e5ac0824"
down_revision = "a3c8f1e24b90"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("dersler", sa.Column("gorsel_yolu", sa.String(240)))
    op.add_column("dersler", sa.Column("gorsel_alternatif_metni", sa.String(150)))
    op.create_table(
        "icerik_degisiklikleri",
        sa.Column("degisiklik_id", sa.BigInteger(), primary_key=True),
        sa.Column(
            "kullanici_id",
            sa.Integer(),
            sa.ForeignKey("kullanicilar.kullanici_id", ondelete="SET NULL"),
        ),
        sa.Column("kaynak", sa.String(15), nullable=False),
        sa.Column("kaynak_id", sa.Integer(), nullable=False),
        sa.Column("islem", sa.String(15), nullable=False),
        sa.Column(
            "zaman",
            sa.DateTime(),
            server_default=sa.text("(TIMEZONE('utc', CURRENT_TIMESTAMP))"),
            nullable=False,
        ),
    )
    op.create_index(
        "ix_icerik_degisiklikleri_kullanici_id", "icerik_degisiklikleri", ["kullanici_id"]
    )


def downgrade() -> None:
    op.drop_table("icerik_degisiklikleri")
    op.drop_column("dersler", "gorsel_alternatif_metni")
    op.drop_column("dersler", "gorsel_yolu")
