"""Add learning resources.

Revision ID: 0005_phase3_resources
Revises: 0004_phase3_ai
Create Date: 2026-12-02
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0005_phase3_resources"
down_revision: str | None = "0004_phase3_ai"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "learning_resources",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("owner_user_id", sa.Uuid(), nullable=False),
        sa.Column("title", sa.String(length=200), nullable=False),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column("resource_type", sa.String(length=24), nullable=False),
        sa.Column("url", sa.String(length=2000), nullable=True),
        sa.Column("source_name", sa.String(length=200), nullable=False),
        sa.Column("language", sa.String(length=20), nullable=False),
        sa.Column("difficulty", sa.String(length=24), nullable=False),
        sa.Column("knowledge_keys", sa.JSON(), nullable=False),
        sa.Column("verification_status", sa.String(length=24), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["owner_user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "ix_learning_resources_owner_user_id",
        "learning_resources",
        ["owner_user_id"],
    )
    op.create_index(
        "ix_learning_resources_owner_created",
        "learning_resources",
        ["owner_user_id", "created_at"],
    )

    op.create_table(
        "task_resources",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("owner_user_id", sa.Uuid(), nullable=False),
        sa.Column("plan_id", sa.Uuid(), nullable=False),
        sa.Column("task_id", sa.Uuid(), nullable=False),
        sa.Column("resource_id", sa.Uuid(), nullable=False),
        sa.ForeignKeyConstraint(["owner_user_id"], ["users.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(
            ["resource_id"],
            ["learning_resources.id"],
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint(
            "owner_user_id",
            "plan_id",
            "task_id",
            "resource_id",
            name="uq_task_resource",
        ),
    )
    op.create_index("ix_task_resources_owner_user_id", "task_resources", ["owner_user_id"])
    op.create_index("ix_task_resources_plan_id", "task_resources", ["plan_id"])
    op.create_index("ix_task_resources_task_id", "task_resources", ["task_id"])
    op.create_index("ix_task_resources_resource_id", "task_resources", ["resource_id"])


def downgrade() -> None:
    op.drop_index("ix_task_resources_resource_id", table_name="task_resources")
    op.drop_index("ix_task_resources_task_id", table_name="task_resources")
    op.drop_index("ix_task_resources_plan_id", table_name="task_resources")
    op.drop_index("ix_task_resources_owner_user_id", table_name="task_resources")
    op.drop_table("task_resources")
    op.drop_index("ix_learning_resources_owner_created", table_name="learning_resources")
    op.drop_index("ix_learning_resources_owner_user_id", table_name="learning_resources")
    op.drop_table("learning_resources")
