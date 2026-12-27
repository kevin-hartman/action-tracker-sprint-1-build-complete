"""create people action items

people + action_items (SC2) and ix_action_items_meeting_id (SC3) in one reversible
migration. owner_id is deliberately unconstrained (NFR3): no FK, no index, so an
owner who has left (no people row) never blocks an action.

Revision ID: 20261227052914
Revises: 20261227052045
Create Date: 2026-12-26 23:29:14.483602
"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa

revision: str = '20261227052914'
down_revision: Union[str, None] = '20261227052045'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "people",
        sa.Column("id", sa.Uuid(), server_default=sa.text("gen_random_uuid()"), nullable=False),
        sa.Column("name", sa.Text(), nullable=False),
        sa.Column("left_at", sa.DateTime(timezone=True), nullable=True),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_table(
        "action_items",
        sa.Column("id", sa.Uuid(), server_default=sa.text("gen_random_uuid()"), nullable=False),
        sa.Column("meeting_id", sa.Uuid(), nullable=False),
        sa.Column("title", sa.Text(), nullable=False),
        sa.Column("owner_id", sa.Uuid(), nullable=True),
        sa.Column("due_date", sa.Date(), nullable=True),
        sa.Column("status", sa.Text(), server_default=sa.text("'open'"), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.ForeignKeyConstraint(["meeting_id"], ["meetings.id"], ondelete="CASCADE"),
        sa.CheckConstraint("status IN ('open', 'in progress', 'done')", name="ck_action_items_status"),
    )
    op.create_index("ix_action_items_meeting_id", "action_items", ["meeting_id"])


def downgrade() -> None:
    op.drop_index("ix_action_items_meeting_id", table_name="action_items")
    op.drop_table("action_items")
    op.drop_table("people")
