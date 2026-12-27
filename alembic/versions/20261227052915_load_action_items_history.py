"""load action items history

Loads the imported action-item history (NFR14) and the people who own them, with
stable ids so the rows survive forked branches unchanged. Includes an unowned, an
undated and a departed-owner action. Never rewrite this migration once shipped.

Revision ID: 20261227052915
Revises: 20261227052914
Create Date: 2026-12-26 23:29:15.000000
"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa

revision: str = '20261227052915'
down_revision: Union[str, None] = '20261227052914'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

_PERSON_PREFIX = "00000000-0000-4000-9000-"
_ACTION_PREFIX = "00000000-0000-4000-a000-"

HISTORY_PEOPLE = [
    {"id": f"{_PERSON_PREFIX}000000000001", "name": "Ada Lovelace"},
    {"id": f"{_PERSON_PREFIX}000000000002", "name": "Grace Hopper"},
]

# Owner of a person who left before the import: no people row exists for this id.
_DEPARTED_OWNER = f"{_PERSON_PREFIX}000000000099"

HISTORY_ACTIONS = [
    {"meeting_title": "Quarterly planning kickoff", "meeting_date": "2026-01-08",
     "title": "Draft Q1 objectives", "owner_id": HISTORY_PEOPLE[0]["id"], "due_date": "2026-01-20", "status": "done"},
    {"meeting_title": "Quarterly planning kickoff", "meeting_date": "2026-01-08",
     "title": "Share planning notes", "owner_id": None, "due_date": "2026-01-12", "status": "done"},
    {"meeting_title": "Weekly ops sync", "meeting_date": "2026-01-15",
     "title": "Review on-call rota", "owner_id": HISTORY_PEOPLE[1]["id"], "due_date": None, "status": "in progress"},
    {"meeting_title": "Product roadmap review", "meeting_date": "2026-01-22",
     "title": "Update roadmap slides", "owner_id": _DEPARTED_OWNER, "due_date": "2026-02-01", "status": "open"},
    {"meeting_title": "Budget review", "meeting_date": "2026-02-05",
     "title": "Reconcile vendor invoices", "owner_id": HISTORY_PEOPLE[0]["id"], "due_date": "2026-02-28", "status": "open"},
]


def _action_id(index: int) -> str:
    return f"{_ACTION_PREFIX}{index + 1:012d}"


def upgrade() -> None:
    person = sa.text(
        "INSERT INTO people (id, name) VALUES (CAST(:id AS uuid), :name) ON CONFLICT (id) DO NOTHING"
    )
    for row in HISTORY_PEOPLE:
        op.execute(person.bindparams(id=row["id"], name=row["name"]))
    action = sa.text(
        "INSERT INTO action_items (id, meeting_id, title, owner_id, due_date, status) "
        "SELECT CAST(:id AS uuid), m.id, :title, CAST(:owner_id AS uuid), CAST(:due_date AS date), :status "
        "FROM meetings m WHERE m.title = :meeting_title AND m.meeting_date = CAST(:meeting_date AS date) "
        "ON CONFLICT (id) DO NOTHING"
    )
    for index, row in enumerate(HISTORY_ACTIONS):
        op.execute(action.bindparams(id=_action_id(index), **row))


def downgrade() -> None:
    action_ids = [_action_id(i) for i in range(len(HISTORY_ACTIONS))]
    op.execute(sa.text("DELETE FROM action_items WHERE id = ANY(CAST(:ids AS uuid[]))").bindparams(ids=action_ids))
    person_ids = [p["id"] for p in HISTORY_PEOPLE]
    op.execute(sa.text("DELETE FROM people WHERE id = ANY(CAST(:ids AS uuid[]))").bindparams(ids=person_ids))
