"""S2-list-meetings: fitness tests against the real paired branch."""

import re
import statistics
import time
import uuid
from pathlib import Path

import pytest
import sqlalchemy as sa
from alembic.config import Config
from alembic.script import ScriptDirectory
from fastapi.testclient import TestClient
from sqlalchemy.exc import OperationalError
from sqlalchemy.orm import Session

from app.database import engine
from app.main import app
from app.repositories.session import get_session

ROOT = Path(__file__).resolve().parents[1]
APP_DIR = ROOT / "app"
CREATE_REVISION = "20261227051350"  # S1's create_table migration (its own pinned id)


def _history_migration():
    """The data migration that loads imported history: any revision other than the create-table one
    that inserts into meetings. It must expose HISTORY_MEETINGS = [(title, 'YYYY-MM-DD'), ...]."""
    script = ScriptDirectory.from_config(Config(str(ROOT / "alembic.ini")))
    found = [
        s
        for s in script.walk_revisions()
        if s.revision != CREATE_REVISION and hasattr(s.module, "HISTORY_MEETINGS")
    ]
    assert len(found) == 1, "expected exactly one history-load migration exposing HISTORY_MEETINGS"
    rows = found[0].module.HISTORY_MEETINGS
    assert len(rows) > 0
    return [(t, str(d)) for t, d in rows]


class _FailingReadSession(Session):
    def execute(self, *a, **k):
        raise OperationalError("SELECT", {}, Exception("database unreachable"))

    def scalars(self, *a, **k):
        raise OperationalError("SELECT", {}, Exception("database unreachable"))


@pytest.fixture
def unreachable_client():
    def _override():
        db = _FailingReadSession(bind=engine, autoflush=False)
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_session] = _override
    yield TestClient(app, raise_server_exceptions=False)
    app.dependency_overrides.pop(get_session, None)


@pytest.mark.testid("T27")
def test_history_meetings_present_unchanged():
    expected = _history_migration()
    with engine.connect() as c:
        rows = {(r[0], r[1].isoformat()) for r in c.execute(sa.text("SELECT title, meeting_date FROM meetings"))}
    missing = [e for e in expected if e not in rows]
    assert not missing, missing


@pytest.mark.testid("T28")
def test_list_endpoint_returns_every_history_meeting(client):
    expected = _history_migration()
    resp = client.get("/api/meetings")
    assert resp.status_code == 200
    got = {(m["title"], m["date"]) for m in resp.json()}
    assert set(expected) <= got


@pytest.mark.testid("T29")
def test_list_responds_under_500ms(client):
    client.get("/api/meetings")  # warm connection
    samples = []
    for _ in range(9):
        start = time.perf_counter()
        resp = client.get("/api/meetings")
        samples.append(time.perf_counter() - start)
        assert resp.status_code == 200
    assert statistics.median(samples) < 0.5, samples


@pytest.mark.testid("T30")
def test_list_unpaginated_with_history_under_500ms(client):
    expected = _history_migration()
    client.get("/api/meetings")
    samples = []
    for _ in range(9):
        start = time.perf_counter()
        r = client.get("/api/meetings")
        samples.append(time.perf_counter() - start)
        assert isinstance(r.json(), list) and len(r.json()) >= len(expected)
    assert statistics.median(samples) < 0.5, samples


@pytest.mark.testid("T32")
def test_no_hardcoded_dsn_under_app():
    dsn = re.compile(r"""['"]postgres(?:ql)?(?:\+\w+)?://[^\s'"{}/]+""")
    offenders = []
    for p in APP_DIR.rglob("*.py"):
        if dsn.search(p.read_text()):
            offenders.append(str(p.relative_to(ROOT)))
    assert not offenders, offenders


@pytest.mark.testid("T37")
def test_list_db_unreachable_returns_clear_error(unreachable_client):
    resp = unreachable_client.get("/api/meetings")
    assert 500 <= resp.status_code < 600
    body = resp.json()
    assert isinstance(body, dict) and isinstance(body.get("error"), str) and body["error"].strip()
    assert not isinstance(body, list)


@pytest.mark.testid("T38")
def test_list_failure_is_logged(unreachable_client, caplog, capsys):
    with caplog.at_level("DEBUG"):
        unreachable_client.get("/api/meetings")
    out = capsys.readouterr()
    logged = any(r.levelno >= 40 for r in caplog.records) or "meeting" in (out.out + out.err).lower()
    assert logged
