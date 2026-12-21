"""YZ kullanımı ve deneme itirazları."""

import sqlalchemy as sa

from alembic import op

revision = "c2a8e16b0531"
down_revision = "b1f7e5ac0824"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("denemeler", sa.Column("itiraz_zamani", sa.DateTime()))
    op.add_column(
        "denemeler",
        sa.Column("ornek_sonuc", sa.Boolean(), server_default=sa.false(), nullable=False),
    )
    op.create_table(
        "yz_istekleri",
        sa.Column("istek_id", sa.BigInteger(), primary_key=True),
        sa.Column(
            "kullanici_id",
            sa.Integer(),
            sa.ForeignKey("kullanicilar.kullanici_id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("zaman", sa.DateTime(), nullable=False),
        sa.Column("belirtec_sayisi", sa.Integer()),
    )
    op.create_index("ix_yz_istekleri_kullanici_zaman", "yz_istekleri", ["kullanici_id", "zaman"])


def downgrade() -> None:
    op.drop_table("yz_istekleri")
    op.drop_column("denemeler", "ornek_sonuc")
    op.drop_column("denemeler", "itiraz_zamani")
