import uuid

import pytest
from fastapi.testclient import TestClient
from pytest_bdd import given, scenario, then, when
from sqlalchemy.exc import OperationalError
from sqlalchemy.orm import Session

from app.database import engine
from app.main import app
from app.repositories.session import get_session

F = "../features/create_meeting.feature"


class _FailingCommitSession(Session):
    def commit(self):
        raise OperationalError("COMMIT", {}, Exception("forced commit failure"))


@pytest.fixture
def ctx():
    return {}


@pytest.fixture
def failing_app():
    def _override():
        db = _FailingCommitSession(bind=engine, autoflush=False)
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_session] = _override
    yield TestClient(app, raise_server_exceptions=False)
    app.dependency_overrides.pop(get_session, None)


@pytest.mark.testid("T22")
@scenario(F, "Failed commit returns a clear error")
def test_failed_commit_clear_error():
    pass


@pytest.mark.testid("T23")
@scenario(F, "Failed commit returns no created meeting")
def test_failed_commit_no_created_meeting():
    pass


@given("a valid meeting title and date")
def _given(ctx):
    ctx["payload"] = {"title": f"mtg-{uuid.uuid4()}", "date": "2026-03-15"}


@when("the organizer posts it and the commit fails")
def _when(ctx, failing_app):
    ctx["resp"] = failing_app.post("/api/meetings", json=ctx["payload"])


@then("the response is a 5xx with a non-empty error message")
def _then_error(ctx):
    r = ctx["resp"]
    assert 500 <= r.status_code < 600
    assert isinstance(r.json().get("error"), str) and r.json()["error"].strip()


@then("the response body carries no created meeting id")
def _then_no_id(ctx):
    r = ctx["resp"]
    assert 500 <= r.status_code < 600
    assert "id" not in r.json()
