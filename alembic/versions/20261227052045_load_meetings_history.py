"""load meetings history

Loads the imported meetings history (NFR2/R2) with stable ids so the rows survive
forked branches unchanged. Never rewrite this migration once shipped.

Revision ID: 20261227052045
Revises: 20261227051350
Create Date: 2026-12-26 23:20:45.712074
"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa

revision: str = '20261227052045'
down_revision: Union[str, None] = '20261227051350'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

# (title, meeting_date) of the imported history, in original form.
HISTORY_MEETINGS = [
    ("Quarterly planning kickoff", "2026-01-08"),
    ("Weekly ops sync", "2026-01-15"),
    ("Product roadmap review", "2026-01-22"),
    ("Weekly ops sync", "2026-01-29"),
    ("Budget review", "2026-02-05"),
    ("Customer feedback retro", "2026-02-12"),
    ("Weekly ops sync", "2026-02-19"),
    ("Hiring committee", "2026-02-26"),
]

# Stable ids (one per history row) so forked branches agree on identity.
_HISTORY_ID_PREFIX = "00000000-0000-4000-8000-"


def _history_id(index: int) -> str:
    return f"{_HISTORY_ID_PREFIX}{index + 1:012d}"


def upgrade() -> None:
    insert = sa.text(
        "INSERT INTO meetings (id, title, meeting_date) "
        "VALUES (CAST(:id AS uuid), :title, CAST(:meeting_date AS date)) "
        "ON CONFLICT (id) DO NOTHING"
    )
    for index, (title, meeting_date) in enumerate(HISTORY_MEETINGS):
        op.execute(insert.bindparams(id=_history_id(index), title=title, meeting_date=meeting_date))


def downgrade() -> None:
    ids = [_history_id(i) for i in range(len(HISTORY_MEETINGS))]
    op.execute(
        sa.text("DELETE FROM meetings WHERE id = ANY(CAST(:ids AS uuid[]))").bindparams(ids=ids)
    )
