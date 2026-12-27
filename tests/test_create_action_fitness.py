"""S1-create-action-item: validation, atomicity, history, owner-column and performance fitness tests."""

import logging
import re
import statistics
import time
import uuid
from pathlib import Path
from unittest.mock import patch

import pytest
import sqlalchemy as sa
from alembic.config import Config
from alembic.script import ScriptDirectory
from fastapi.testclient import TestClient
from sqlalchemy.exc import OperationalError

from app.database import SessionLocal, engine
from app.main import app
from tests.action_support import SVC_ADD, SVC_COMMIT, new_meeting, new_person, payload, post, rows_for

ROOT = Path(__file__).resolve().parents[1]
ERR_CLIENT = lambda: TestClient(app, raise_server_exceptions=False)  # noqa: E731


def _script():
    return ScriptDirectory.from_config(Config(str(ROOT / "alembic.ini")))


def _history_actions():
    found = [s for s in _script().walk_revisions() if hasattr(s.module, "HISTORY_ACTIONS")]
    assert found, "no migration defines HISTORY_ACTIONS"
    return found[0].module.HISTORY_ACTIONS


def _never_written(client, db, body_over, field, status_key=None):
    mid = new_meeting(db)
    pid, _ = new_person(db)
    over = dict(body_over)
    body = payload(over.pop("owner_id", pid), **over)
    with patch(SVC_ADD) as add:
        r = post(client, mid, body)
        add.assert_not_called()
    assert r.status_code == 422, r.text
    assert field in r.json()["errors"]
    assert rows_for(mid) == []


@pytest.mark.testid("T30")
def test_valid_post_persists_exactly_one_open_row(client, db_session):
    mid = new_meeting(db_session)
    pid, _ = new_person(db_session)
    body = payload(pid)
    assert post(client, mid, body).status_code == 201
    rows = rows_for(mid, body["title"])
    assert len(rows) in (1,) and str(rows[0].owner_id) == pid and rows[0].status == "open"


@pytest.mark.testid("T31")
def test_history_rows_present_unchanged_after_head():
    rows = _history_actions()
    assert any(r["owner_id"] is None for r in rows) and any(r["due_date"] is None for r in rows)
    sql = sa.text(
        "SELECT count(*) FROM action_items a JOIN meetings m ON m.id=a.meeting_id WHERE m.title=:mt "
        "AND a.title=:t AND a.owner_id IS NOT DISTINCT FROM :o AND a.due_date IS NOT DISTINCT FROM :d AND a.status=:s"
    ).bindparams(sa.bindparam("d", type_=sa.Date))
    with engine.connect() as c:
        for r in rows:
            n = c.execute(sql, {"mt": r["meeting_title"], "t": r["title"], "o": r["owner_id"],
                                "d": r["due_date"], "s": r["status"]}).scalar_one()
            assert n >= 1, r["title"]


@pytest.mark.testid("T32")
def test_no_migration_updates_or_deletes_existing_action_rows():
    offenders = []
    for s in _script().walk_revisions():
        if hasattr(s.module, "HISTORY_ACTIONS"):
            continue  # the history loader's own downgrade removes only its inserted rows
        src = Path(s.path).read_text()
        up = src.split("def downgrade", 1)[0]
        if re.search(r"(update|delete\s+from)\s+action_items", up, re.I):
            offenders.append(s.revision)
    assert not offenders, offenders


@pytest.mark.testid("T33")
def test_owner_id_has_no_foreign_key():
    fks = sa.inspect(engine).get_foreign_keys("action_items")
    assert not [f for f in fks if "owner_id" in f["constrained_columns"]]


@pytest.mark.testid("T34")
def test_owner_id_has_no_index():
    idx = sa.inspect(engine).get_indexes("action_items")
    assert not [i for i in idx if "owner_id" in i["column_names"]]


@pytest.mark.testid("T36")
def test_create_action_under_500ms(client, db_session):
    mid = new_meeting(db_session)
    pid, _ = new_person(db_session)
    post(client, mid, payload(pid))  # warm
    samples = []
    for _ in range(9):
        start = time.perf_counter()
        r = post(client, mid, payload(pid))
        samples.append(time.perf_counter() - start)
        assert r.status_code == 201, r.text
    assert statistics.median(samples) < 0.5, samples


@pytest.mark.testid("T38")
def test_past_due_date_row_persisted(client, db_session):
    mid = new_meeting(db_session)
    pid, _ = new_person(db_session)
    body = payload(pid, due_date="2020-01-15")
    assert post(client, mid, body).status_code == 201
    rows = rows_for(mid, body["title"])
    assert len(rows) in (1,) and rows[0].due_date.isoformat() == "2020-01-15"


@pytest.mark.testid("T42")
def test_bad_owner_never_reaches_repository_write(client, db_session):
    _never_written(client, db_session, {"owner_id": ...}, "owner_id")
    _never_written(client, db_session, {"owner_id": str(uuid.uuid4())}, "owner_id")


@pytest.mark.testid("T46")
def test_bad_due_date_never_reaches_repository_write(client, db_session):
    for bad in (..., "30/06/2026", "2026-02-30"):
        _never_written(client, db_session, {"due_date": bad}, "due_date")


@pytest.mark.testid("T48")
def test_bad_status_never_reaches_repository_write(client, db_session):
    _never_written(client, db_session, {"status": "done"}, "status")


@pytest.mark.testid("T59")
def test_bad_title_never_reaches_repository_write(client, db_session):
    for bad in (..., "", "  \t "):
        _never_written(client, db_session, {"title": bad}, "title")


def _failed_post(db, patcher):
    mid = new_meeting(db)
    pid, _ = new_person(db)
    body = payload(pid)
    with patcher(pid):
        r = post(ERR_CLIENT(), mid, body)
    return mid, body, r


def _commit_boom(_pid):
    return patch(SVC_COMMIT, side_effect=OperationalError("COMMIT", {}, Exception("boom")))


def _remove_owner_first(pid):
    from app.repositories.meeting_repository import MeetingRepository

    real = MeetingRepository.add_action

    def _wrapped(self, *a, **k):
        s = SessionLocal()
        try:
            s.execute(sa.text("DELETE FROM people WHERE id=:p"), {"p": pid})
            s.commit()
        finally:
            s.close()
        return real(self, *a, **k)

    return patch(SVC_ADD, _wrapped)


@pytest.mark.testid("T51")
def test_owner_row_removed_returns_error_and_no_null_owner_row(db_session):
    mid, body, r = _failed_post(db_session, _remove_owner_first)
    assert r.status_code >= 400 and r.json().get("error")
    assert rows_for(mid) == []


@pytest.mark.testid("T52")
def test_commit_failure_returns_error_and_no_row(db_session):
    mid, body, r = _failed_post(db_session, _commit_boom)
    assert r.status_code >= 400 and r.json().get("error")
    assert rows_for(mid) == []


@pytest.mark.testid("T53")
def test_owner_deleted_before_locked_recheck_rolls_back(db_session):
    mid, body, r = _failed_post(db_session, _remove_owner_first)
    assert r.status_code >= 400
    assert rows_for(mid, body["title"]) == []


@pytest.mark.testid("T54")
def test_failed_create_logs_error(db_session, caplog):
    with caplog.at_level(logging.ERROR):
        _failed_post(db_session, _commit_boom)
    assert [rec for rec in caplog.records if rec.levelno >= logging.ERROR]


@pytest.mark.testid("T55")
def test_health_ok_after_failed_create(db_session):
    _failed_post(db_session, _commit_boom)
    assert TestClient(app).get("/health").status_code == 200
