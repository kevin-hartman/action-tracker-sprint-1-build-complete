"""create meetings

Revision ID: 20261227051350
Revises: 
Create Date: 2026-12-26 23:13:50.757879
"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa

revision: str = '20261227051350'
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "meetings",
        sa.Column("id", sa.Uuid(), server_default=sa.text("gen_random_uuid()"), nullable=False),
        sa.Column("title", sa.Text(), nullable=False),
        sa.Column("meeting_date", sa.Date(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.CheckConstraint("title ~ '[^[:space:]]'", name="ck_meetings_title_not_blank"),
    )


def downgrade() -> None:
    op.drop_table("meetings")
