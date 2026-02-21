"""initial schema

Revision ID: 0001_init
Revises: 
Create Date: 2026-02-15

"""

from __future__ import annotations

from alembic import op
import sqlalchemy as sa

revision = "0001_init"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "analyses",
        sa.Column("id", sa.CHAR(length=36), primary_key=True, nullable=False),
        sa.Column("target_role", sa.String(length=255), nullable=False),
        sa.Column("input_type", sa.Enum("text", "json", name="input_type"), nullable=False),
        sa.Column("profile_hash", sa.String(length=128), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("label", sa.String(length=255), nullable=True),
    )

    op.create_table(
        "extracted_profiles",
        sa.Column("id", sa.CHAR(length=36), primary_key=True, nullable=False),
        sa.Column("analysis_id", sa.CHAR(length=36), sa.ForeignKey("analyses.id", ondelete="CASCADE"), nullable=False),
        sa.Column("headline", sa.Text(), nullable=False),
        sa.Column("about", sa.Text(), nullable=False),
        sa.Column("experiences", sa.JSON(), nullable=False),
        sa.Column("projects", sa.JSON(), nullable=False),
        sa.Column("skills", sa.JSON(), nullable=False),
    )

    op.create_table(
        "scores",
        sa.Column("id", sa.CHAR(length=36), primary_key=True, nullable=False),
        sa.Column("analysis_id", sa.CHAR(length=36), sa.ForeignKey("analyses.id", ondelete="CASCADE"), nullable=False),
        sa.Column("clarity_score", sa.Integer(), nullable=False),
        sa.Column("consistency_score", sa.Integer(), nullable=False),
        sa.Column("searchability_score", sa.Integer(), nullable=False),
        sa.Column("credibility_score", sa.Integer(), nullable=False),
        sa.Column("breakdown", sa.JSON(), nullable=False),
    )

    op.create_table(
        "recommendations",
        sa.Column("id", sa.CHAR(length=36), primary_key=True, nullable=False),
        sa.Column("analysis_id", sa.CHAR(length=36), sa.ForeignKey("analyses.id", ondelete="CASCADE"), nullable=False),
        sa.Column("title", sa.String(length=255), nullable=False),
        sa.Column("reason", sa.Text(), nullable=False),
        sa.Column("fix", sa.Text(), nullable=False),
        sa.Column("example", sa.Text(), nullable=False),
    )

    op.create_table(
        "rewrites",
        sa.Column("id", sa.CHAR(length=36), primary_key=True, nullable=False),
        sa.Column("analysis_id", sa.CHAR(length=36), sa.ForeignKey("analyses.id", ondelete="CASCADE"), nullable=False),
        sa.Column("headline_variants", sa.JSON(), nullable=False),
        sa.Column("about_variant", sa.Text(), nullable=False),
        sa.Column("experience_bullets", sa.JSON(), nullable=False),
    )


def downgrade() -> None:
    op.drop_table("rewrites")
    op.drop_table("recommendations")
    op.drop_table("scores")
    op.drop_table("extracted_profiles")
    op.drop_table("analyses")
