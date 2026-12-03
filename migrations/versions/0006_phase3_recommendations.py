"""Add explainable learning recommendations.

Revision ID: 0006_phase3_recommendations
Revises: 0005_phase3_resources
Create Date: 2026-12-02
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0006_phase3_recommendations"
down_revision: str | None = "0005_phase3_resources"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "learning_recommendations",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("plan_id", sa.Uuid(), nullable=False),
        sa.Column("owner_user_id", sa.Uuid(), nullable=False),
        sa.Column("task_id", sa.Uuid(), nullable=False),
        sa.Column("title", sa.String(length=200), nullable=False),
        sa.Column("reason", sa.Text(), nullable=False),
        sa.Column("basis", sa.JSON(), nullable=False),
        sa.Column("status", sa.String(length=24), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("responded_at", sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(["plan_id"], ["learning_plans.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["owner_user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "ix_learning_recommendations_plan_id",
        "learning_recommendations",
        ["plan_id"],
    )
    op.create_index(
        "ix_learning_recommendations_owner_user_id",
        "learning_recommendations",
        ["owner_user_id"],
    )
    op.create_index(
        "ix_learning_recommendations_task_id",
        "learning_recommendations",
        ["task_id"],
    )
    op.create_index(
        "ix_learning_recommendations_status",
        "learning_recommendations",
        ["status"],
    )
    op.create_index(
        "ix_learning_recommendations_owner_plan",
        "learning_recommendations",
        ["owner_user_id", "plan_id", "created_at"],
    )


def downgrade() -> None:
    op.drop_index(
        "ix_learning_recommendations_owner_plan",
        table_name="learning_recommendations",
    )
    op.drop_index("ix_learning_recommendations_status", table_name="learning_recommendations")
    op.drop_index("ix_learning_recommendations_task_id", table_name="learning_recommendations")
    op.drop_index(
        "ix_learning_recommendations_owner_user_id",
        table_name="learning_recommendations",
    )
    op.drop_index("ix_learning_recommendations_plan_id", table_name="learning_recommendations")
    op.drop_table("learning_recommendations")
