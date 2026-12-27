"""S1-set-status-api: atomicity, validation, performance, observability, owner-column fitness tests."""

import contextlib
import logging
import statistics
import time
import uuid

import pytest
import sqlalchemy as sa
from fastapi.testclient import TestClient
from sqlalchemy.exc import OperationalError

from app.database import engine
from app.main import app
from tests.action_support import new_meeting


def _seed(db, status="open", owner=False):
    mid = new_meeting(db)
    aid = str(db.execute(
        sa.text("INSERT INTO action_items (meeting_id, title, status) VALUES (:m,:t,:s) RETURNING id"),
        {"m": mid, "t": f"act-{uuid.uuid4()}", "s": status}).scalar_one())
    db.commit()
    return mid, aid


def _status(aid):
    with engine.connect() as c:
        return c.execute(sa.text("SELECT status FROM action_items WHERE id=:i"), {"i": aid}).scalar_one()


@contextlib.contextmanager
def _boom():
    def _raise(conn):
        raise OperationalError("COMMIT", {}, Exception("injected commit failure"))
    sa.event.listen(engine, "commit", _raise)
    try:
        yield
    finally:
        sa.event.remove(engine, "commit", _raise)


@pytest.mark.testid("T6")
def test_failed_commit_keeps_previous_status(db_session):
    _, aid = _seed(db_session, "open")
    with _boom():
        TestClient(app, raise_server_exceptions=False).request("PATCH", f"/api/actions/{aid}", json={"status": "done"})
    assert _status(aid) == "open"


@pytest.mark.testid("T7")
def test_failed_commit_returns_error_5xx(db_session):
    _, aid = _seed(db_session, "open")
    with _boom():
        r = TestClient(app, raise_server_exceptions=False).request("PATCH", f"/api/actions/{aid}", json={"status": "done"})
    assert r.status_code >= 500 and r.json().get("error")


def _median(fn):
    fn()  # warm
    times = []
    for _ in range(9):
        t = time.perf_counter()
        fn()
        times.append(time.perf_counter() - t)
    return statistics.median(times)


@pytest.mark.testid("T9")
def test_patch_median_under_500ms(client, db_session):
    _, aid = _seed(db_session)
    seq = iter(["done", "open", "in progress"] * 6)
    def go():
        assert client.request("PATCH", f"/api/actions/{aid}", json={"status": next(seq)}).status_code == 200
    assert _median(go) < 0.5


@pytest.mark.testid("T10")
def test_get_meeting_median_under_500ms(client, db_session):
    mid, aid = _seed(db_session)
    assert client.request("PATCH", f"/api/actions/{aid}", json={"status": "done"}).status_code == 200
    def go():
        r = client.get(f"/api/meetings/{mid}")
        assert [a["status"] for a in r.json()["actions"] if a["id"] == aid] == ["done"]
    assert _median(go) < 0.5


@contextlib.contextmanager
def _app_loggers_enabled():
    """Own the logging state: undo fileConfig(disable_existing_loggers) from in-process migrations."""
    owned = ("app", "httpx")  # app.* loggers + the TestClient (httpx) request-line logger
    names = list(owned) + [n for n in logging.root.manager.loggerDict if n.startswith(tuple(f"{o}." for o in owned))]
    loggers = [logging.getLogger(n) for n in names]
    saved = [(lg, lg.disabled, lg.propagate, lg.level) for lg in loggers]
    for lg in loggers:
        lg.disabled, lg.propagate = False, True
        lg.setLevel(logging.DEBUG)
    try:
        yield
    finally:
        for lg, disabled, propagate, level in saved:
            lg.disabled, lg.propagate = disabled, propagate
            lg.setLevel(level)


@pytest.mark.testid("T11")
def test_patch_emits_request_log_line(client, db_session, caplog, capsys):
    _, aid = _seed(db_session)
    with _app_loggers_enabled(), caplog.at_level("DEBUG"):
        assert client.request("PATCH", f"/api/actions/{aid}", json={"status": "done"}).status_code == 200
    out = capsys.readouterr()
    text = caplog.text + out.out + out.err
    assert "PATCH" in text and f"/api/actions/{aid}" in text


@pytest.mark.testid("T16")
def test_invalid_status_422_on_real_row(client, db_session):
    _, aid = _seed(db_session)
    r = client.request("PATCH", f"/api/actions/{aid}", json={"status": "blocked"})
    assert r.status_code == 422
    msg = r.json()["errors"]["status"]
    assert all(s in msg for s in ("open", "in progress", "done"))


@pytest.mark.testid("T17")
def test_invalid_status_row_unchanged(client, db_session):
    _, aid = _seed(db_session, "in progress")
    client.request("PATCH", f"/api/actions/{aid}", json={"status": "blocked"})
    assert _status(aid) == "in progress"


@pytest.mark.testid("T23")
def test_null_owner_and_due_survive_status_change(client, db_session):
    _, aid = _seed(db_session)
    assert client.request("PATCH", f"/api/actions/{aid}", json={"status": "done"}).status_code == 200
    with engine.connect() as c:
        row = c.execute(sa.text("SELECT owner_id, due_date FROM action_items WHERE id=:i"), {"i": aid}).one()
    assert row.owner_id is None and row.due_date is None


@pytest.mark.testid("T24")
def test_owner_id_has_no_foreign_key():
    fks = sa.inspect(engine).get_foreign_keys("action_items")
    assert not [f for f in fks if "owner_id" in f["constrained_columns"]]


@pytest.mark.testid("T25")
def test_owner_id_has_no_index():
    idx = sa.inspect(engine).get_indexes("action_items")
    assert not [i for i in idx if "owner_id" in i["column_names"]]


@pytest.mark.testid("T26")
def test_get_meeting_after_change_on_imported_history_median_under_500ms(client):
    from tests.test_open_meeting_fitness import _history_actions, _meeting_id
    row = _history_actions()[0]
    with engine.connect() as c:
        mid = str(_meeting_id(c, row))
    acts = client.get(f"/api/meetings/{mid}").json()["actions"]
    target = next(a for a in acts if a["title"] == row["title"])
    original = target["status"]
    new = "done" if original != "done" else "open"
    try:
        assert client.request("PATCH", f"/api/actions/{target['id']}", json={"status": new}).status_code == 200
        def go():
            r = client.get(f"/api/meetings/{mid}")
            assert [a["status"] for a in r.json()["actions"] if a["id"] == target["id"]] == [new]
        assert _median(go) < 0.5
    finally:
        client.request("PATCH", f"/api/actions/{target['id']}", json={"status": original})
