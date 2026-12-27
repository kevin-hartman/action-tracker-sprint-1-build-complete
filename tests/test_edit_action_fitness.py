"""S1-edit-item-details: edit atomicity, validation, performance, observability, config fitness tests."""

import contextlib
import re
import statistics
import time
import uuid
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest
import sqlalchemy as sa
from fastapi.testclient import TestClient
from sqlalchemy.exc import OperationalError

from app.database import engine
from app.main import app
from app.services.action_service import ActionService
from app.services.common import ValidationError
from tests.action_support import new_meeting, new_person
from tests.test_set_status_fitness import _app_loggers_enabled

APP_DIR = Path(__file__).resolve().parent.parent / "app"
COLS = "title, owner_id, due_date, status"


def _seed(db):
    mid = new_meeting(db)
    pid, _ = new_person(db)
    aid = str(db.execute(
        sa.text("INSERT INTO action_items (meeting_id, title, owner_id, due_date, status) "
                "VALUES (:m,:t,:o,'2026-06-30','open') RETURNING id"),
        {"m": mid, "t": f"act-{uuid.uuid4()}", "o": pid}).scalar_one())
    db.commit()
    return aid, pid


def _row(aid):
    with engine.connect() as c:
        return tuple(c.execute(sa.text(f"SELECT {COLS} FROM action_items WHERE id=:i"), {"i": aid}).one())


def _body(pid, **over):
    body = {"title": f"edited-{uuid.uuid4()}", "owner_id": pid, "due_date": "2026-07-31", "status": "done"}
    body.update(over)
    return body


@contextlib.contextmanager
def _boom():
    def _raise(conn):
        raise OperationalError("COMMIT", {}, Exception("injected commit failure"))
    sa.event.listen(engine, "commit", _raise)
    try:
        yield
    finally:
        sa.event.remove(engine, "commit", _raise)


def _failed_put(aid, pid):
    with _boom():
        return TestClient(app, raise_server_exceptions=False).put(f"/api/actions/{aid}", json=_body(pid))


@pytest.mark.testid("T7")
def test_pi1_failed_edit_commit_leaves_every_column_as_before(db_session):
    aid, pid = _seed(db_session)
    before = _row(aid)
    _failed_put(aid, pid)
    assert _row(aid) == before


@pytest.mark.testid("T8")
def test_blank_title_never_reaches_repository_update():
    with patch("app.repositories.action_repository.ActionRepository.update", create=True) as upd:
        with pytest.raises(ValidationError):
            ActionService(MagicMock()).edit(str(uuid.uuid4()), "   ", None, None, "open")
        upd.assert_not_called()


@pytest.mark.testid("T10")
def test_put_median_under_500ms(client, db_session):
    aid, pid = _seed(db_session)
    def go():
        assert client.put(f"/api/actions/{aid}", json=_body(pid)).status_code == 200
    go()
    times = []
    for _ in range(9):
        t = time.perf_counter()
        go()
        times.append(time.perf_counter() - t)
    assert statistics.median(times) < 0.5


@pytest.mark.testid("T11")
def test_put_emits_request_log_line(client, db_session, caplog, capsys):
    aid, pid = _seed(db_session)
    with _app_loggers_enabled(), caplog.at_level("DEBUG"):
        assert client.put(f"/api/actions/{aid}", json=_body(pid)).status_code == 200
    out = capsys.readouterr()
    text = caplog.text + out.out + out.err
    assert "PUT" in text and f"/api/actions/{aid}" in text


@pytest.mark.testid("T12")
def test_failed_edit_commit_returns_error_body(db_session):
    aid, pid = _seed(db_session)
    r = _failed_put(aid, pid)
    assert r.status_code >= 500 and r.json().get("error")


@pytest.mark.testid("T13")
def test_failed_edit_commit_row_reads_back_prior_values(db_session):
    aid, pid = _seed(db_session)
    before = _row(aid)
    r = _failed_put(aid, pid)
    assert r.status_code >= 500
    assert _row(aid) == before


@pytest.mark.testid("T14")
def test_no_hardcoded_connection_string_under_app():
    dsn = re.compile(r"[a-z+]+://[^\s'\"/:@]+:[^\s'\"/@]+@")
    offenders = [str(p) for p in APP_DIR.rglob("*.py") if "__pycache__" not in p.parts and dsn.search(p.read_text())]
    assert offenders == []
