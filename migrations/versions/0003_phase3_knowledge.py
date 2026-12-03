"""Add knowledge structure tables.

Revision ID: 0003_phase3_knowledge
Revises: 0002_phase3_learning
Create Date: 2026-12-02
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0003_phase3_knowledge"
down_revision: str | None = "0002_phase3_learning"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "knowledge_nodes",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("owner_user_id", sa.Uuid(), nullable=True),
        sa.Column("key", sa.String(length=120), nullable=False),
        sa.Column("name", sa.String(length=160), nullable=False),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column("topic", sa.String(length=120), nullable=False),
        sa.Column("difficulty", sa.String(length=24), nullable=False),
        sa.Column("objectives", sa.JSON(), nullable=False),
        sa.Column("verification_method", sa.String(length=500), nullable=False),
        sa.Column("source", sa.String(length=500), nullable=False),
        sa.Column("version", sa.Integer(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["owner_user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("owner_user_id", "key", name="uq_knowledge_owner_key"),
    )
    op.create_index("ix_knowledge_nodes_owner_user_id", "knowledge_nodes", ["owner_user_id"])
    op.create_index("ix_knowledge_nodes_topic", "knowledge_nodes", ["topic"])

    op.create_table(
        "knowledge_relations",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("owner_user_id", sa.Uuid(), nullable=True),
        sa.Column("source_node_id", sa.Uuid(), nullable=False),
        sa.Column("target_node_id", sa.Uuid(), nullable=False),
        sa.Column("relation_type", sa.String(length=24), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["owner_user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint(
            "owner_user_id",
            "source_node_id",
            "target_node_id",
            "relation_type",
            name="uq_knowledge_relation",
        ),
    )
    op.create_index(
        "ix_knowledge_relations_owner_user_id",
        "knowledge_relations",
        ["owner_user_id"],
    )
    op.create_index(
        "ix_knowledge_relations_source_node_id",
        "knowledge_relations",
        ["source_node_id"],
    )
    op.create_index(
        "ix_knowledge_relations_target_node_id",
        "knowledge_relations",
        ["target_node_id"],
    )


def downgrade() -> None:
    op.drop_index("ix_knowledge_relations_target_node_id", table_name="knowledge_relations")
    op.drop_index("ix_knowledge_relations_source_node_id", table_name="knowledge_relations")
    op.drop_index("ix_knowledge_relations_owner_user_id", table_name="knowledge_relations")
    op.drop_table("knowledge_relations")
    op.drop_index("ix_knowledge_nodes_topic", table_name="knowledge_nodes")
    op.drop_index("ix_knowledge_nodes_owner_user_id", table_name="knowledge_nodes")
    op.drop_table("knowledge_nodes")
