"""S1 AC3: editing an imported null-owner/null-due action works (real branch DB, per-run-unique keys)."""

import uuid

import pytest
import sqlalchemy as sa

from app.database import engine
from tests.action_support import new_meeting


def _seed_imported(db, mid, title=None):
    aid = db.execute(
        sa.text("INSERT INTO action_items (meeting_id, title, owner_id, due_date, status) "
                "VALUES (:m,:t,NULL,NULL,'open') RETURNING id"),
        {"m": mid, "t": title or f"imp-{uuid.uuid4()}"}).scalar_one()
    db.commit()
    return str(aid)


def _row(aid):
    with engine.connect() as c:
        return tuple(c.execute(
            sa.text("SELECT title, owner_id, due_date, status FROM action_items WHERE id=:i"),
            {"i": aid}).one())


def _meeting_rows(mid):
    with engine.connect() as c:
        return sorted(tuple(r) for r in c.execute(
            sa.text("SELECT id::text, title, owner_id, due_date, status FROM action_items WHERE meeting_id=:m"),
            {"m": mid}).all())


def _setup(db):
    mid = new_meeting(db)
    a = _seed_imported(db, mid)
    b = _seed_imported(db, mid)
    return mid, a, b


def _body(**over):
    body = {"title": f"edited-{uuid.uuid4()}", "owner_id": None, "due_date": None, "status": "open"}
    body.update(over)
    return {k: v for k, v in body.items() if v is not ...}


@pytest.mark.testid("T19")
def test_put_null_owner_due_returns_200(client, db_session):
    _, a, _b = _setup(db_session)
    body = _body()
    r = client.put(f"/api/actions/{a}", json=body)
    assert r.status_code == 200
    j = r.json()
    assert j["title"] == body["title"] and j["owner_id"] is None and j["due_date"] is None


@pytest.mark.testid("T20")
def test_reread_shows_new_title_with_empty_owner_due(client, db_session):
    _, a, _b = _setup(db_session)
    body = _body()
    assert client.put(f"/api/actions/{a}", json=body).status_code == 200
    assert _row(a) == (body["title"], None, None, "open")


@pytest.mark.testid("T21")
def test_edit_leaves_other_actions_unchanged(client, db_session):
    mid, a, _b = _setup(db_session)
    before = {r[0]: r for r in _meeting_rows(mid)}
    assert client.put(f"/api/actions/{a}", json=_body()).status_code == 200
    after = {r[0]: r for r in _meeting_rows(mid)}
    others = [k for k in before if k != a]
    assert others and all(after[k] == before[k] for k in others)


@pytest.mark.testid("T22")
def test_put_omitting_owner_and_due_stores_null(client, db_session):
    _, a, _b = _setup(db_session)
    body = _body(owner_id=..., due_date=...)
    assert "owner_id" not in body and "due_date" not in body
    assert client.put(f"/api/actions/{a}", json=body).status_code == 200
    assert _row(a) == (body["title"], None, None, "open")


@pytest.mark.testid("T23")
def test_put_omitting_title_is_422(client, db_session):
    _, a, _b = _setup(db_session)
    before = _row(a)
    r = client.put(f"/api/actions/{a}", json=_body(title=...))
    assert r.status_code == 422
    assert "title" in r.text.lower()
    assert _row(a) == before


@pytest.mark.testid("T24")
def test_put_omitting_status_is_422(client, db_session):
    _, a, _b = _setup(db_session)
    before = _row(a)
    r = client.put(f"/api/actions/{a}", json=_body(status=...))
    assert r.status_code == 422
    assert "status" in r.text.lower()
    assert _row(a) == before


@pytest.mark.testid("T25")
def test_nfr1_put_null_owner_due_is_200(client, db_session):
    _, a, _b = _setup(db_session)
    assert client.put(f"/api/actions/{a}", json=_body()).status_code == 200


@pytest.mark.testid("T26")
def test_nfr1_reads_back_null_owner_due(client, db_session):
    _, a, _b = _setup(db_session)
    assert client.put(f"/api/actions/{a}", json=_body()).status_code == 200
    _, owner, due, _s = _row(a)
    assert owner is None and due is None


@pytest.mark.testid("T27")
def test_nfr1_reads_back_new_title(client, db_session):
    _, a, _b = _setup(db_session)
    body = _body()
    assert client.put(f"/api/actions/{a}", json=body).status_code == 200
    assert _row(a)[0] == body["title"]


@pytest.mark.testid("T28")
def test_nfr2_other_actions_read_back_unchanged(client, db_session):
    mid, a, b = _setup(db_session)
    before_b = [r for r in _meeting_rows(mid) if r[0] == b]
    assert client.put(f"/api/actions/{a}", json=_body()).status_code == 200
    assert [r for r in _meeting_rows(mid) if r[0] == b] == before_b


@pytest.mark.testid("T29")
def test_nfr3_no_foreign_key_on_owner_id():
    fks = sa.inspect(engine).get_foreign_keys("action_items")
    assert not [fk for fk in fks if "owner_id" in fk["constrained_columns"]]


@pytest.mark.testid("T30")
def test_nfr3_no_index_on_owner_id():
    idx = sa.inspect(engine).get_indexes("action_items")
    assert not [i for i in idx if "owner_id" in i["column_names"]]
