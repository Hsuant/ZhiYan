"""Add optional task marker for schedule adjustments.

Revision ID: 0008_phase3_schedule_adjustments
Revises: 0007_phase3_events
Create Date: 2026-12-02
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0008_phase3_schedule_adjustments"
down_revision: str | None = "0007_phase3_events"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column(
        "learning_tasks",
        sa.Column("is_optional", sa.Boolean(), nullable=False, server_default=sa.false()),
    )


def downgrade() -> None:
    op.drop_column("learning_tasks", "is_optional")
