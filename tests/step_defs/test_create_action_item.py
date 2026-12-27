import uuid
from unittest.mock import patch

import pytest
import sqlalchemy as sa
from fastapi.testclient import TestClient
from pytest_bdd import given, scenario, then, when
from sqlalchemy.exc import OperationalError

from app.database import SessionLocal
from app.main import app
from tests.action_support import SVC_ADD, SVC_COMMIT, new_meeting, new_person, payload, post, rows_for

F = "../features/S1-create-action-item.feature"


def _s(tid, name):
    def deco(fn):
        return pytest.mark.testid(tid)(scenario(F, name)(fn))

    return deco


@_s("T27", "Valid create returns an open item")
def test_t27(): ...


@_s("T28", "Created action is listed once under the meeting")
def test_t28(): ...


@_s("T29", "Explicit open status is accepted")
def test_t29(): ...


@_s("T37", "Past due date is accepted")
def test_t37(): ...


@_s("T39", "Missing owner is rejected")
def test_t39(): ...


@_s("T40", "Unknown owner is rejected")
def test_t40(): ...


@_s("T41", "Departed owner is rejected")
def test_t41(): ...


@_s("T43", "Missing due date is rejected")
def test_t43(): ...


@_s("T44", "Non ISO due date is rejected")
def test_t44(): ...


@_s("T45", "Impossible calendar date is rejected")
def test_t45(): ...


@_s("T47", "Non open status is rejected")
def test_t47(): ...


@_s("T49", "Failed save after validation is atomic")
def test_t49(): ...


@_s("T50", "Owner removed before save completes")
def test_t50(): ...


@_s("T56", "Missing title is rejected")
def test_t56(): ...


@_s("T57", "Empty title is rejected")
def test_t57(): ...


@_s("T58", "Whitespace title is rejected")
def test_t58(): ...


@pytest.fixture
def ctx():
    return {}


def _setup(ctx, db_session, departed=False):
    ctx["mid"] = new_meeting(db_session)
    ctx["pid"], ctx["pname"] = new_person(db_session, departed=departed)


@given("a meeting and a current person")
def _g1(ctx, db_session):
    _setup(ctx, db_session)


@given("a meeting and a departed person")
def _g2(ctx, db_session):
    _setup(ctx, db_session, departed=True)


def _send(ctx, client, **over):
    owner = over.pop("owner_id", ctx["pid"])
    ctx["body"] = payload(owner, **over)
    ctx["resp"] = post(client, ctx["mid"], ctx["body"])


@when("a valid action is posted without a status")
def _w1(ctx, client):
    _send(ctx, client)


@when("a valid action is posted with status open")
def _w2(ctx, client):
    _send(ctx, client, status="open")


@when("an action with a past due date is posted")
def _w3(ctx, client):
    _send(ctx, client, due_date="2020-01-15")


@when("an action is posted without an owner")
def _w4(ctx, client):
    _send(ctx, client, owner_id=...)


@when("an action is posted with an unknown owner")
def _w5(ctx, client):
    _send(ctx, client, owner_id=str(uuid.uuid4()))


@when("an action is posted with the departed owner")
def _w6(ctx, client):
    _send(ctx, client)


@when("an action is posted without a due date")
def _w7(ctx, client):
    _send(ctx, client, due_date=...)


@when("an action is posted with due date 30/06/2026")
def _w8(ctx, client):
    _send(ctx, client, due_date="30/06/2026")


@when("an action is posted with due date 2026-02-30")
def _w9(ctx, client):
    _send(ctx, client, due_date="2026-02-30")


@when("an action is posted with status done")
def _w10(ctx, client):
    _send(ctx, client, status="done")


@when("an action is posted without a title")
def _w11(ctx, client):
    _send(ctx, client, title=...)


@when("an action is posted with an empty title")
def _w12(ctx, client):
    _send(ctx, client, title="")


@when("an action is posted with a whitespace title")
def _w13(ctx, client):
    _send(ctx, client, title="   \t ")


@when("the commit fails during a valid create")
def _w14(ctx, client):
    c = TestClient(app, raise_server_exceptions=False)
    ctx["body"] = payload(ctx["pid"])
    with patch(SVC_COMMIT, side_effect=OperationalError("COMMIT", {}, Exception("boom"))):
        ctx["resp"] = post(c, ctx["mid"], ctx["body"])


@when("the owner is removed before the save completes")
def _w15(ctx, client):
    c = TestClient(app, raise_server_exceptions=False)
    ctx["body"] = payload(ctx["pid"])
    from app.repositories.meeting_repository import MeetingRepository

    real = MeetingRepository.add_action
    pid = ctx["pid"]

    def _remove_then_add(self, *a, **k):
        s = SessionLocal()
        try:
            s.execute(sa.text("DELETE FROM people WHERE id=:p"), {"p": pid})
            s.commit()
        finally:
            s.close()
        return real(self, *a, **k)

    with patch(SVC_ADD, _remove_then_add):
        ctx["resp"] = post(c, ctx["mid"], ctx["body"])


@then("the response is 201 with the title owner name due date and status open")
def _t1(ctx):
    r = ctx["resp"]
    assert r.status_code == 201, r.text
    j = r.json()
    b = ctx["body"]
    assert (j["title"], j["owner_id"], j["owner_name"], j["due_date"], j["status"]) == (
        b["title"], ctx["pid"], ctx["pname"], b["due_date"], "open")


@then("the meeting contains exactly that one action owned by the person")
def _t2(ctx):
    assert ctx["resp"].status_code == 201, ctx["resp"].text
    rows = rows_for(ctx["mid"], ctx["body"]["title"])
    assert len(rows) == 1 and str(rows[0].owner_id) == ctx["pid"]


@then("the response is 201 with status open")
def _t3(ctx):
    assert ctx["resp"].status_code == 201, ctx["resp"].text
    assert ctx["resp"].json()["status"] == "open"


@then("the past due date is returned and retrievable unchanged")
def _t4(ctx, client):
    assert ctx["resp"].status_code == 201, ctx["resp"].text
    assert ctx["resp"].json()["due_date"] == "2020-01-15"
    got = client.get(f"/api/meetings/{ctx['mid']}").json()["actions"]
    assert [a["due_date"] for a in got if a["title"] == ctx["body"]["title"]] == ["2020-01-15"]


def _rejects(field):
    def _then(ctx):
        r = ctx["resp"]
        assert r.status_code == 422, r.text
        assert field in r.json()["errors"]
        assert rows_for(ctx["mid"]) == []

    return _then


then("the response is 422 with an error on owner_id and nothing is saved")(_rejects("owner_id"))
then("the response is 422 with an error on due_date and nothing is saved")(_rejects("due_date"))
then("the response is 422 with an error on status and nothing is saved")(_rejects("status"))
then("the response is 422 with an error on title and nothing is saved")(_rejects("title"))


@then("a clear error response is returned and nothing is saved")
def _t5(ctx):
    r = ctx["resp"]
    assert r.status_code >= 400, r.text
    assert isinstance(r.json().get("error"), str) and r.json()["error"]
    assert rows_for(ctx["mid"]) == []
