"""S3-reject-invalid-edit: invalid edits are rejected before the UPDATE; a failed commit leaves the row intact."""

import uuid
from unittest.mock import MagicMock, patch

import pytest
import sqlalchemy as sa

from app.database import engine
from app.services.action_service import ActionService
from app.services.common import ValidationError
from tests.action_support import new_meeting, new_person

REPO = "app.repositories.action_repository.ActionRepository"


def _seed(db, owner_id):
    mid = new_meeting(db)
    aid = db.execute(
        sa.text("INSERT INTO action_items (meeting_id, title, owner_id, due_date, status) "
                "VALUES (:m,:t,:o,'2026-06-30','open') RETURNING id"),
        {"m": mid, "t": f"act-{uuid.uuid4()}", "o": owner_id}).scalar_one()
    db.commit()
    return str(aid)


def _row(aid):
    with engine.connect() as c:
        return tuple(c.execute(
            sa.text("SELECT title, owner_id, due_date, status FROM action_items WHERE id=:i"), {"i": aid}).one())


@pytest.mark.testid("T54")
def test_non_date_due_rejected_before_repository_update():
    with patch(f"{REPO}.update") as upd:
        with pytest.raises(ValidationError) as ei:
            ActionService(MagicMock()).edit(str(uuid.uuid4()), "t", None, "2026-02-30", "open")
        assert "due_date" in ei.value.errors
        upd.assert_not_called()


@pytest.mark.testid("T59")
def test_departed_or_unknown_owner_rejected_before_repository_update(db_session):
    pid, _ = new_person(db_session)
    aid = _seed(db_session, pid)
    before = _row(aid)
    with pytest.raises(ValidationError) as ei:
        ActionService(db_session).edit(aid, "changed", str(uuid.uuid4()), "2026-06-30", "open")
    assert "owner_id" in ei.value.errors
    db_session.rollback()
    assert _row(aid) == before


@pytest.mark.testid("T63")
def test_forced_commit_failure_returns_5xx_and_row_unchanged(client, db_session):
    pid, _ = new_person(db_session)
    aid = _seed(db_session, pid)
    before = _row(aid)
    # A NUL byte is rejected by Postgres at UPDATE time: a real DB failure.
    r = client.put(f"/api/actions/{aid}", json={
        "title": f"edited-{uuid.uuid4()}\x00", "owner_id": pid, "due_date": "2026-12-01", "status": "done"})
    assert 500 <= r.status_code < 600
    assert r.json().get("error")
    assert _row(aid) == before
