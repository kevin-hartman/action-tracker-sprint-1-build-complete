"""S1-create-meeting: fitness / invariant tests against the real paired branch."""

import re
import statistics
import time
import uuid
from datetime import date
from pathlib import Path
from unittest.mock import MagicMock, patch

import psycopg.errors
import pytest
import sqlalchemy as sa
from alembic import command
from alembic.config import Config
from alembic.script import ScriptDirectory
from fastapi.testclient import TestClient
from sqlalchemy.exc import IntegrityError, OperationalError
from sqlalchemy.orm import Session

from app.database import SessionLocal, engine
from app.main import app
from app.repositories.session import get_session

ROOT = Path(__file__).resolve().parents[1]
APP_DIR = ROOT / "app"


def _unique_title() -> str:
    return f"mtg-{uuid.uuid4()}"


def _count(title: str) -> int:
    with engine.connect() as c:
        return c.execute(sa.text("SELECT count(*) FROM meetings WHERE title = :t"), {"t": title}).scalar()


def _creates(src: str, table: str) -> bool:
    if re.search(rf"create_table\(\s*['\"]{table}['\"]", src):
        return True
    return any(
        re.search(rf"create_table\(\s*{n}\b", src)
        for n in re.findall(rf"^(\w+)\s*=\s*['\"]{table}['\"]", src, re.M)
    )


class _FailingCommitSession(Session):
    def commit(self):  # real session, real DB; only the commit is forced to fail
        raise OperationalError("COMMIT", {}, Exception("forced commit failure"))


@pytest.fixture
def failing_client():
    def _override():
        db = _FailingCommitSession(bind=engine, autoflush=False)
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_session] = _override
    try:
        yield TestClient(app, raise_server_exceptions=False)
    finally:
        app.dependency_overrides.pop(get_session, None)


@pytest.mark.testid("T4")
@pytest.mark.migration
def test_meetings_migration_downgrade_then_upgrade_round_trip_recreates_schema():
    cfg = Config(str(ROOT / "alembic.ini"))
    cfg.set_main_option("script_location", str(ROOT / "alembic"))
    script = ScriptDirectory.from_config(cfg)
    creators = [s for s in script.walk_revisions() if _creates(Path(s.path).read_text(), "meetings")]
    assert len(creators) == 1
    down = creators[0].down_revision
    command.downgrade(cfg, down if down else "base")
    assert "meetings" not in sa.inspect(engine).get_table_names()
    command.upgrade(cfg, "head")
    insp = sa.inspect(engine)
    cols = {c["name"]: c for c in insp.get_columns("meetings")}
    assert {"id", "title", "meeting_date"} <= set(cols)
    assert not cols["title"]["nullable"] and not cols["meeting_date"]["nullable"]
    assert "ck_meetings_title_not_blank" in {c["name"] for c in insp.get_check_constraints("meetings")}


@pytest.mark.testid("T1")
def test_post_meeting_responds_under_500ms_warm():
    client = TestClient(app)
    client.post("/api/meetings", json={"title": _unique_title(), "date": "2026-03-15"})  # warm up
    samples = []
    for _ in range(9):
        start = time.perf_counter()
        r = client.post("/api/meetings", json={"title": _unique_title(), "date": "2026-03-15"})
        samples.append(time.perf_counter() - start)
        assert r.status_code == 201
    assert statistics.median(samples) < 0.5, samples


@pytest.mark.testid("T3")
def test_no_hardcoded_connection_string_or_credential_under_app():
    dsn = re.compile(r"[a-z+]+://[^\s'\"/:@]+:[^\s'\"/@]+@")
    pw = re.compile(r"""(?i)\bpassword\s*=\s*['"][^'"]+['"]""")
    offenders = []
    for p in APP_DIR.rglob("*.py"):
        if "__pycache__" in p.parts:
            continue
        src = p.read_text()
        if dsn.search(src) or pw.search(src):
            offenders.append(str(p.relative_to(ROOT)))
    assert offenders == []


def _insert(title, meeting_date):
    with engine.begin() as c:
        c.execute(
            sa.text("INSERT INTO meetings (title, meeting_date) VALUES (:t, :d)"),
            {"t": title, "d": meeting_date},
        )


@pytest.mark.testid("T10")
def test_insert_null_title_rejected_by_not_null():
    with pytest.raises(IntegrityError) as ei:
        _insert(None, date(2026, 3, 15))
    assert isinstance(ei.value.orig, psycopg.errors.NotNullViolation)


@pytest.mark.testid("T11")
@pytest.mark.parametrize("bad", ["", "   ", "\t\n "])
def test_insert_blank_title_rejected_by_check(bad):
    with pytest.raises(IntegrityError) as ei:
        _insert(bad, date(2026, 3, 15))
    assert isinstance(ei.value.orig, psycopg.errors.CheckViolation)
    assert "ck_meetings_title_not_blank" in str(ei.value.orig)


@pytest.mark.testid("T17")
def test_insert_null_meeting_date_rejected_by_not_null():
    with pytest.raises(IntegrityError) as ei:
        _insert(_unique_title(), None)
    assert isinstance(ei.value.orig, psycopg.errors.NotNullViolation)


@pytest.mark.testid("T9")
@pytest.mark.parametrize("bad", ["", "   "])
def test_service_blank_title_raises_and_never_adds(bad):
    from app.services.meeting_service import MeetingService, ValidationError

    with patch("app.repositories.meeting_repository.MeetingRepository.add") as add:
        with pytest.raises(ValidationError) as ei:
            MeetingService(MagicMock()).create(bad, "2026-03-15")
    assert "title" in ei.value.errors
    add.assert_not_called()


@pytest.mark.testid("T16")
@pytest.mark.parametrize("bad", [None, "", "15/03/2026", "not-a-date", "2026-02-30"])
def test_service_bad_date_raises_and_never_adds(bad):
    from app.services.meeting_service import MeetingService, ValidationError

    with patch("app.repositories.meeting_repository.MeetingRepository.add") as add:
        with pytest.raises(ValidationError) as ei:
            MeetingService(MagicMock()).create(_unique_title(), bad)
    assert "date" in ei.value.errors
    add.assert_not_called()


@pytest.mark.testid("T25")
def test_commit_failure_rolls_back_and_persists_nothing():
    from app.services.meeting_service import MeetingService, SaveFailedError

    title = _unique_title()
    db = _FailingCommitSession(bind=engine, autoflush=False)
    try:
        with pytest.raises(SaveFailedError):
            MeetingService(db).create(title, "2026-03-15")
    finally:
        db.close()
    assert _count(title) == 0


@pytest.mark.testid("T24")
def test_forced_save_failure_returns_5xx_clear_error_and_no_row(failing_client):
    title = _unique_title()
    r = failing_client.post("/api/meetings", json={"title": title, "date": "2026-03-15"})
    assert 500 <= r.status_code < 600
    assert isinstance(r.json().get("error"), str) and r.json()["error"].strip()
    assert _count(title) == 0
