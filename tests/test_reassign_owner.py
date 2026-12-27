"""S2 AC3: reassign the owner of an imported action (real branch DB, per-run-unique keys)."""

import uuid
from unittest.mock import patch

import pytest
import sqlalchemy as sa

from app.database import engine
from app.services.action_service import ActionService
from app.services.common import ValidationError
from tests.action_support import new_meeting, new_person

REPO = "app.repositories.action_repository.ActionRepository"


def _seed(db, mid, owner_id=None):
    aid = db.execute(
        sa.text("INSERT INTO action_items (meeting_id, title, owner_id, due_date, status) "
                "VALUES (:m,:t,:o,'2026-05-01','in progress') RETURNING id"),
        {"m": mid, "t": f"imp-{uuid.uuid4()}", "o": owner_id}).scalar_one()
    db.commit()
    return str(aid)


def _row(aid):
    with engine.connect() as c:
        r = c.execute(sa.text("SELECT title, owner_id, due_date, status, meeting_id FROM action_items WHERE id=:i"),
                      {"i": aid}).one()
    return (r[0], str(r[1]) if r[1] else None, str(r[2]), r[3], str(r[4]))


def _body(aid, **over):
    t, _o, d, s, _m = _row(aid)
    body = {"title": t, "due_date": d, "status": s}
    body.update(over)
    return body


def _unowned(db):
    mid = new_meeting(db)
    return mid, _seed(db, mid)


def _departed_owned(db):
    mid = new_meeting(db)
    gone, _ = new_person(db, departed=True)
    return mid, _seed(db, mid, gone), gone


def _names_owner(r):
    assert r.status_code == 422
    assert "owner_id" in r.text


@pytest.mark.testid("T40")
def test_assign_current_owner_returns_200(client, db_session):
    _, a = _unowned(db_session)
    pid, name = new_person(db_session)
    r = client.put(f"/api/actions/{a}", json=_body(a, owner_id=pid))
    assert r.status_code == 200
    assert r.json()["owner_id"] == pid and r.json()["owner_name"] == name


@pytest.mark.testid("T41")
def test_assignment_visible_in_meeting_actions(client, db_session):
    mid, a = _unowned(db_session)
    pid, _ = new_person(db_session)
    assert client.put(f"/api/actions/{a}", json=_body(a, owner_id=pid)).status_code == 200
    r = client.get(f"/api/meetings/{mid}")
    assert r.status_code == 200
    items = [x for x in r.json()["actions"] if x["id"] == a]
    assert len(items) == 1 and items[0]["owner_id"] == pid


@pytest.mark.testid("T42")
def test_assignment_changes_only_owner(client, db_session):
    _, a = _unowned(db_session)
    pid, _ = new_person(db_session)
    before = _row(a)
    assert client.put(f"/api/actions/{a}", json=_body(a, owner_id=pid)).status_code == 200
    after = _row(a)
    assert after[1] == pid and (after[0], after[2], after[3], after[4]) == (before[0], before[2], before[3], before[4])


@pytest.mark.testid("T43")
def test_resubmit_departed_owner_preserved(client, db_session):
    _, a, gone = _departed_owned(db_session)
    assert client.put(f"/api/actions/{a}", json=_body(a, owner_id=gone)).status_code == 200
    assert _row(a)[1] == gone


@pytest.mark.testid("T44")
def test_assign_departed_to_unowned_is_422(client, db_session):
    _, a = _unowned(db_session)
    gone, _ = new_person(db_session, departed=True)
    _names_owner(client.put(f"/api/actions/{a}", json=_body(a, owner_id=gone)))


@pytest.mark.testid("T45")
def test_assign_unknown_to_unowned_is_422(client, db_session):
    _, a = _unowned(db_session)
    _names_owner(client.put(f"/api/actions/{a}", json=_body(a, owner_id=str(uuid.uuid4()))))


@pytest.mark.testid("T46")
def test_rejected_assignment_leaves_owner_null(client, db_session):
    _, a = _unowned(db_session)
    gone, _ = new_person(db_session, departed=True)
    for oid in (gone, str(uuid.uuid4())):
        assert client.put(f"/api/actions/{a}", json=_body(a, owner_id=oid)).status_code == 422
    assert _row(a)[1] is None


@pytest.mark.testid("T47")
def test_switch_departed_to_other_departed_is_422(client, db_session):
    _, a, _g = _departed_owned(db_session)
    other, _ = new_person(db_session, departed=True)
    _names_owner(client.put(f"/api/actions/{a}", json=_body(a, owner_id=other)))


@pytest.mark.testid("T48")
def test_switch_departed_to_unknown_is_422(client, db_session):
    _, a, _g = _departed_owned(db_session)
    _names_owner(client.put(f"/api/actions/{a}", json=_body(a, owner_id=str(uuid.uuid4()))))


@pytest.mark.testid("T49")
def test_rejected_switch_keeps_original_departed_owner(client, db_session):
    _, a, gone = _departed_owned(db_session)
    other, _ = new_person(db_session, departed=True)
    for oid in (other, str(uuid.uuid4())):
        assert client.put(f"/api/actions/{a}", json=_body(a, owner_id=oid)).status_code == 422
    assert _row(a)[1] == gone


@pytest.mark.testid("T50")
def test_malformed_owner_id_is_422(client, db_session):
    _, a = _unowned(db_session)
    _names_owner(client.put(f"/api/actions/{a}", json=_body(a, owner_id="not-a-uuid")))


@pytest.mark.testid("T51")
def test_row_reads_back_with_new_owner_only(client, db_session):
    _, a = _unowned(db_session)
    pid, _ = new_person(db_session)
    before = _row(a)
    assert client.put(f"/api/actions/{a}", json=_body(a, owner_id=pid)).status_code == 200
    assert _row(a) == (before[0], pid, before[2], before[3], before[4])


@pytest.mark.testid("T52")
@pytest.mark.parametrize("kind", ["departed", "unknown"])
def test_service_rejects_unassignable_owner_before_write(db_session, kind):
    _, a = _unowned(db_session)
    oid = new_person(db_session, departed=True)[0] if kind == "departed" else str(uuid.uuid4())
    with patch(f"{REPO}.update") as upd:
        with pytest.raises(ValidationError) as exc:
            ActionService(db_session).edit(a, "t", oid, "2026-05-01", "open")
        assert "owner_id" in exc.value.errors
        upd.assert_not_called()


@pytest.mark.testid("T53")
def test_no_fk_or_index_on_owner_id():
    insp = sa.inspect(engine)
    assert not [f for f in insp.get_foreign_keys("action_items") if "owner_id" in f["constrained_columns"]]
    assert not [i for i in insp.get_indexes("action_items") if "owner_id" in i["column_names"]]
