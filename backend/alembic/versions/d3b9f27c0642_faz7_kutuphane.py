"""Prompt şikâyetleri ve moderasyon kararları."""

import sqlalchemy as sa

from alembic import op

revision = "d3b9f27c0642"
down_revision = "c2a8e16b0531"
branch_labels = None
depends_on = None

UTC_NOW = sa.text("(TIMEZONE('utc', CURRENT_TIMESTAMP))")


def upgrade() -> None:
    op.create_table(
        "prompt_sikayetleri",
        sa.Column("sikayet_id", sa.BigInteger(), primary_key=True),
        sa.Column(
            "prompt_id",
            sa.Integer(),
            sa.ForeignKey("promptlar.prompt_id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "kullanici_id",
            sa.Integer(),
            sa.ForeignKey("kullanicilar.kullanici_id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("neden", sa.String(20), nullable=False),
        sa.Column("cozuldu_mu", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("zaman", sa.DateTime(), nullable=False, server_default=UTC_NOW),
    )
    op.create_index(
        "uq_prompt_sikayetleri_acik",
        "prompt_sikayetleri",
        ["prompt_id", "kullanici_id"],
        unique=True,
        postgresql_where=sa.text("cozuldu_mu = false"),
    )
    op.create_index("ix_prompt_sikayetleri_kullanici_id", "prompt_sikayetleri", ["kullanici_id"])
    op.create_table(
        "prompt_moderasyonlari",
        sa.Column("moderasyon_id", sa.BigInteger(), primary_key=True),
        sa.Column(
            "prompt_id",
            sa.Integer(),
            sa.ForeignKey("promptlar.prompt_id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "kullanici_id",
            sa.Integer(),
            sa.ForeignKey("kullanicilar.kullanici_id", ondelete="SET NULL"),
        ),
        sa.Column("karar", sa.String(15), nullable=False),
        sa.Column("gerekce", sa.String(500)),
        sa.Column("zaman", sa.DateTime(), nullable=False, server_default=UTC_NOW),
    )
    for column in ("prompt_id", "kullanici_id"):
        op.create_index(f"ix_prompt_moderasyonlari_{column}", "prompt_moderasyonlari", [column])


def downgrade() -> None:
    op.drop_table("prompt_moderasyonlari")
    op.drop_table("prompt_sikayetleri")
