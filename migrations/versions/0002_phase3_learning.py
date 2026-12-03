"""Add Phase 3 learning fields.

Revision ID: 0002_phase3_learning
Revises: 0001_initial
Create Date: 2026-12-02
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0002_phase3_learning"
down_revision: str | None = "0001_initial"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column(
        "learning_tasks",
        sa.Column("notes", sa.Text(), nullable=False, server_default=""),
    )
    op.add_column(
        "learning_tasks",
        sa.Column("knowledge_keys", sa.JSON(), nullable=False, server_default="[]"),
    )
    op.add_column(
        "learning_tasks",
        sa.Column("depends_on_task_ids", sa.JSON(), nullable=False, server_default="[]"),
    )
    op.add_column(
        "progress_records",
        sa.Column("actual_minutes", sa.Integer(), nullable=True),
    )


def downgrade() -> None:
    op.drop_column("progress_records", "actual_minutes")
    op.drop_column("learning_tasks", "depends_on_task_ids")
    op.drop_column("learning_tasks", "knowledge_keys")
    op.drop_column("learning_tasks", "notes")
