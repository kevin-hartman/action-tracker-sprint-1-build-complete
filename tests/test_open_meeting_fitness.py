"""S3-open-meeting: constraint, migration, history and failure fitness tests on the real paired branch."""

import re
import statistics
import time
import uuid
from pathlib import Path

import psycopg.errors as pge
import pytest
import sqlalchemy as sa
from alembic import command
from alembic.config import Config
from alembic.script import ScriptDirectory
from fastapi.testclient import TestClient
from sqlalchemy.exc import IntegrityError, OperationalError
from sqlalchemy.orm import Session

from app.database import engine
from app.main import app
from app.repositories.session import get_session

ROOT = Path(__file__).resolve().parents[1]


def _cfg():
    return Config(str(ROOT / "alembic.ini"))


def _creates(src, table):
    return bool(re.search(rf"create_table\(\s*['\"]{table}['\"]", src)) or any(
        re.search(rf"create_table\(\s*{n}\b", src) for n in re.findall(rf"^(\w+)\s*=\s*['\"]{table}['\"]", src, re.M)
    )


def _creator():
    script = ScriptDirectory.from_config(_cfg())
    found = [s for s in script.walk_revisions() if _creates(Path(s.path).read_text(), "action_items")]
    assert len(found) == 1
    return found[0]


def _history_actions():
    script = ScriptDirectory.from_config(_cfg())
    found = [s for s in script.walk_revisions() if hasattr(s.module, "HISTORY_ACTIONS")]
    assert len(found) == 1, "expected one migration exposing HISTORY_ACTIONS (list of dicts)"
    rows = found[0].module.HISTORY_ACTIONS
    assert rows
    return rows


def _meeting_id(c, row):
    return c.execute(
        sa.text("SELECT id FROM meetings WHERE title=:t AND meeting_date=:d"),
        {"t": row["meeting_title"], "d": row["meeting_date"]},
    ).scalar_one()


def _violation(db, sql, params, exc_type):
    with pytest.raises(IntegrityError) as ei:
        db.execute(sa.text(sql), params)
    assert isinstance(ei.value.orig, exc_type), ei.value.orig
    db.rollback()
    return ei.value.orig


def _new_meeting(db):
    return db.execute(
        sa.text("INSERT INTO meetings (title, meeting_date) VALUES (:t, '2026-03-15') RETURNING id"),
        {"t": f"mtg-{uuid.uuid4()}"},
    ).scalar_one()


@pytest.mark.testid("T44")
def test_action_meeting_fk_enforced(db_session):
    _violation(
        db_session,
        "INSERT INTO action_items (meeting_id, title) VALUES (:m, 'x')",
        {"m": str(uuid.uuid4())},
        pge.ForeignKeyViolation,
    )


@pytest.mark.testid("T45")
def test_action_title_not_null(db_session):
    mid = _new_meeting(db_session)
    err = _violation(
        db_session, "INSERT INTO action_items (meeting_id, title) VALUES (:m, NULL)", {"m": mid}, pge.NotNullViolation
    )
    assert "title" in str(err)


@pytest.mark.testid("T46")
def test_action_status_check(db_session):
    mid = _new_meeting(db_session)
    err = _violation(
        db_session,
        "INSERT INTO action_items (meeting_id, title, status) VALUES (:m, 'x', 'blocked')",
        {"m": mid},
        pge.CheckViolation,
    )
    assert "ck_action_items_status" in str(err)


@pytest.mark.migration
@pytest.mark.testid("T47")
def test_people_action_items_migration_round_trip_downgrade_upgrade():
    rev = _creator()
    down = ScriptDirectory.from_config(_cfg()).get_revision(rev.revision).down_revision
    command.downgrade(_cfg(), down)
    assert not sa.inspect(engine).has_table("action_items")
    assert not sa.inspect(engine).has_table("people")
    command.upgrade(_cfg(), "head")
    insp = sa.inspect(engine)
    assert {"id", "name", "left_at"} <= {c["name"] for c in insp.get_columns("people")}
    cols = {c["name"]: c for c in insp.get_columns("action_items")}
    assert {"id", "meeting_id", "title", "owner_id", "due_date", "status"} <= set(cols)
    assert not cols["title"]["nullable"] and not cols["meeting_id"]["nullable"]
    assert any(fk["referred_table"] == "meetings" for fk in insp.get_foreign_keys("action_items"))
    assert "ck_action_items_status" in {c["name"] for c in insp.get_check_constraints("action_items")}
    assert not {c["name"]: c for c in insp.get_columns("people")}["name"]["nullable"]


@pytest.mark.migration
@pytest.mark.testid("T48")
def test_meeting_index_recreated_after_round_trip():
    rev = _creator()
    down = ScriptDirectory.from_config(_cfg()).get_revision(rev.revision).down_revision
    command.downgrade(_cfg(), down)
    command.upgrade(_cfg(), "head")
    idx = {i["name"]: i for i in sa.inspect(engine).get_indexes("action_items")}
    assert idx["ix_action_items_meeting_id"]["column_names"] == ["meeting_id"]


@pytest.mark.testid("T50")
def test_open_meeting_under_500ms(client):
    with engine.connect() as c:
        mid = _meeting_id(c, _history_actions()[0])
    client.get(f"/api/meetings/{mid}")
    samples = []
    for _ in range(9):
        start = time.perf_counter()
        resp = client.get(f"/api/meetings/{mid}")
        samples.append(time.perf_counter() - start)
        assert resp.status_code == 200
    assert statistics.median(samples) < 0.5, samples


def _present(c, row):
    return c.execute(
        sa.text(
            "SELECT count(*) FROM action_items WHERE meeting_id=:m AND title=:t "
            "AND owner_id IS NOT DISTINCT FROM :o AND due_date IS NOT DISTINCT FROM :d AND status=:s"
        ).bindparams(sa.bindparam("d", type_=sa.Date)),
        {
            "m": _meeting_id(c, row),
            "t": row["title"],
            "o": row.get("owner_id"),
            "d": row.get("due_date"),
            "s": row.get("status", "open"),
        },
    ).scalar_one()


@pytest.mark.testid("T51")
def test_history_actions_present_unchanged():
    rows = _history_actions()
    assert any(r.get("owner_id") is None for r in rows)
    assert any(r.get("due_date") is None for r in rows)
    with engine.connect() as c:
        missing = [r["title"] for r in rows if _present(c, r) < 1]
    assert not missing, missing


@pytest.mark.testid("T52")
def test_open_meeting_returns_imported_actions(client):
    rows = _history_actions()
    with engine.connect() as c:
        pairs = [(str(_meeting_id(c, r)), r["title"]) for r in rows]
    cache = {}
    for mid, title in pairs:
        if mid not in cache:
            resp = client.get(f"/api/meetings/{mid}")
            assert resp.status_code == 200
            cache[mid] = {a["title"] for a in resp.json()["actions"]}
        assert title in cache[mid]


@pytest.mark.testid("T57")
def test_owner_id_has_no_index():
    idx = sa.inspect(engine).get_indexes("action_items")
    assert not [i for i in idx if "owner_id" in i["column_names"]]


@pytest.mark.testid("T58")
def test_history_null_owner_action_present():
    rows = [r for r in _history_actions() if r.get("owner_id") is None]
    assert rows
    with engine.connect() as c:
        assert all(_present(c, r) >= 1 for r in rows)


@pytest.mark.testid("T61")
def test_history_undated_action_present():
    rows = [r for r in _history_actions() if r.get("due_date") is None]
    assert rows
    with engine.connect() as c:
        assert all(_present(c, r) >= 1 for r in rows)


@pytest.mark.testid("T64")
def test_people_name_not_null(db_session):
    err = _violation(db_session, "INSERT INTO people (name) VALUES (NULL)", {}, pge.NotNullViolation)
    assert "name" in str(err)


@pytest.mark.testid("T65")
def test_owner_id_has_no_foreign_key(db_session):
    fks = sa.inspect(engine).get_foreign_keys("action_items")
    assert not [fk for fk in fks if "owner_id" in fk["constrained_columns"]]
    mid = _new_meeting(db_session)
    db_session.execute(
        sa.text("INSERT INTO action_items (meeting_id, title, owner_id) VALUES (:m, 'x', :o)"),
        {"m": mid, "o": str(uuid.uuid4())},
    )
    db_session.rollback()


@pytest.mark.testid("T66")
def test_history_departed_owner_action_present():
    rows = [r for r in _history_actions() if r.get("owner_id") is not None]
    with engine.connect() as c:
        departed = [
            r
            for r in rows
            if c.execute(sa.text("SELECT count(*) FROM people WHERE id=:o"), {"o": r["owner_id"]}).scalar_one() == 0
        ]
        assert departed
        assert all(_present(c, r) >= 1 for r in departed)


class _UnreachableSession(Session):
    def _boom(self, *a, **k):
        raise OperationalError("SELECT", {}, Exception("database unreachable"))

    execute = scalars = scalar = get = query = _boom


@pytest.mark.testid("T73")
def test_open_meeting_db_unreachable_clear_error():
    def _override():
        db = _UnreachableSession(bind=engine, autoflush=False)
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_session] = _override
    try:
        resp = TestClient(app, raise_server_exceptions=False).get(f"/api/meetings/{uuid.uuid4()}")
    finally:
        app.dependency_overrides.pop(get_session, None)
    assert 500 <= resp.status_code < 600
    body = resp.json()
    assert isinstance(body, dict) and isinstance(body.get("error"), str) and body["error"].strip()
    assert "title" not in body and "actions" not in body
