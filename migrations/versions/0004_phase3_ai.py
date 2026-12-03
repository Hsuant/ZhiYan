"""Add AI execution records.

Revision ID: 0004_phase3_ai
Revises: 0003_phase3_knowledge
Create Date: 2026-12-02
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0004_phase3_ai"
down_revision: str | None = "0003_phase3_knowledge"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "ai_execution_records",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("user_id", sa.Uuid(), nullable=False),
        sa.Column("capability", sa.String(length=40), nullable=False),
        sa.Column("provider_name", sa.String(length=80), nullable=False),
        sa.Column("model_name", sa.String(length=160), nullable=False),
        sa.Column("prompt_id", sa.String(length=80), nullable=False),
        sa.Column("prompt_version", sa.String(length=40), nullable=False),
        sa.Column("idempotency_key", sa.String(length=128), nullable=False),
        sa.Column("request_digest", sa.String(length=64), nullable=False),
        sa.Column("input_summary", sa.String(length=300), nullable=False),
        sa.Column("result_payload", sa.JSON(), nullable=True),
        sa.Column("status", sa.String(length=24), nullable=False),
        sa.Column("error_code", sa.String(length=64), nullable=True),
        sa.Column("latency_ms", sa.Integer(), nullable=True),
        sa.Column("input_tokens", sa.Integer(), nullable=True),
        sa.Column("output_tokens", sa.Integer(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("completed_at", sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("user_id", "idempotency_key", name="uq_ai_user_idempotency"),
    )
    op.create_index("ix_ai_execution_records_user_id", "ai_execution_records", ["user_id"])
    op.create_index("ix_ai_execution_records_capability", "ai_execution_records", ["capability"])
    op.create_index("ix_ai_execution_records_status", "ai_execution_records", ["status"])


def downgrade() -> None:
    op.drop_index("ix_ai_execution_records_status", table_name="ai_execution_records")
    op.drop_index("ix_ai_execution_records_capability", table_name="ai_execution_records")
    op.drop_index("ix_ai_execution_records_user_id", table_name="ai_execution_records")
    op.drop_table("ai_execution_records")
