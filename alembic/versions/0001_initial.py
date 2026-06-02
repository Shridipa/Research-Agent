"""Initial schema: research_sessions and agent_decisions tables.

Revision ID: 0001_initial
Revises: 
Create Date: 2026-05-26 00:00:00.000000
"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa

revision: str = "0001_initial"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "research_sessions",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("trace_id", sa.String(length=64), nullable=True),
        sa.Column("query", sa.Text(), nullable=False),
        sa.Column("status", sa.String(length=32), nullable=True),
        sa.Column("score", sa.Float(), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=True),
        sa.Column("completed_at", sa.DateTime(), nullable=True),
        sa.Column("report_markdown", sa.Text(), nullable=True),
        sa.Column("report_json", sa.Text(), nullable=True),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_research_sessions_id", "research_sessions", ["id"], unique=False)
    op.create_index("ix_research_sessions_trace_id", "research_sessions", ["trace_id"], unique=True)

    op.create_table(
        "agent_decisions",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("trace_id", sa.String(length=64), nullable=True),
        sa.Column("agent_name", sa.String(length=64), nullable=True),
        sa.Column("action", sa.String(length=64), nullable=True),
        sa.Column("reasoning", sa.Text(), nullable=True),
        sa.Column("timestamp", sa.DateTime(), nullable=True),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_agent_decisions_trace_id", "agent_decisions", ["trace_id"], unique=False)


def downgrade() -> None:
    op.drop_index("ix_agent_decisions_trace_id", table_name="agent_decisions")
    op.drop_table("agent_decisions")
    op.drop_index("ix_research_sessions_trace_id", table_name="research_sessions")
    op.drop_index("ix_research_sessions_id", table_name="research_sessions")
    op.drop_table("research_sessions")
