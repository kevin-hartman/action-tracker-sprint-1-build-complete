import uuid

import pytest
import sqlalchemy as sa
from pytest_bdd import given, parsers, scenario, then, when

from app.database import engine
from tests.action_support import new_meeting

F = "../features/S1-set-status-api.feature"
_NAMES = {
    "T1": "T1 done to open", "T2": "T2 done to open read back", "T3": "T3 open to in progress",
    "T4": "T4 in progress to done", "T5": "T5 same status", "T12": "T12 invalid status",
    "T13": "T13 invalid status leaves status", "T14": "T14 omitted status", "T15": "T15 empty status",
    "T19": "T19 unowned undated status change", "T20": "T20 owner and due stay null",
    "T21": "T21 title and meeting unchanged", "T22": "T22 extra fields ignored",
}


def _mk(tid, name):
    @pytest.mark.testid(tid)
    @scenario(F, name)
    def _t(): ...

    return _t


for _tid, _name in _NAMES.items():
    globals()[f"test_{_tid.lower()}"] = _mk(_tid, _name)


@pytest.fixture
def ctx():
    return {}


@given(parsers.parse('an imported action with status "{status}"'))
def _g(ctx, db_session, status):
    ctx["mid"] = new_meeting(db_session)
    ctx["title"] = f"act-{uuid.uuid4()}"
    ctx["aid"] = str(db_session.execute(
        sa.text("INSERT INTO action_items (meeting_id, title, status) VALUES (:m,:t,:s) RETURNING id"),
        {"m": ctx["mid"], "t": ctx["title"], "s": status}).scalar_one())
    db_session.commit()


@when(parsers.parse('I PATCH its status to "{status}"'))
def _w(ctx, client, status):
    ctx["r"] = client.patch(f"/api/actions/{ctx['aid']}", json={"status": status})


@when("I PATCH its status to an empty string")
def _w_empty(ctx, client):
    ctx["r"] = client.patch(f"/api/actions/{ctx['aid']}", json={"status": ""})


@when("I PATCH with no status")
def _w2(ctx, client):
    ctx["r"] = client.patch(f"/api/actions/{ctx['aid']}", json={})


@when(parsers.parse('I PATCH its status to "{status}" with extra owner and due fields'))
def _w3(ctx, client, status):
    ctx["r"] = client.patch(f"/api/actions/{ctx['aid']}", json={
        "status": status, "owner_id": str(uuid.uuid4()), "due_date": "2026-12-31"})


def _mine(ctx, client):
    body = client.get(f"/api/meetings/{ctx['mid']}").json()
    return [a for a in body["actions"] if a["id"] == ctx["aid"]]


@then(parsers.parse('the response is 200 with status "{status}"'))
def _t1(ctx, status):
    assert ctx["r"].status_code == 200, ctx["r"].text
    assert ctx["r"].json()["status"] == status


@then(parsers.parse('the meeting lists the action with status "{status}"'))
def _t2(ctx, client, status):
    rows = _mine(ctx, client)
    assert len(rows) == 1 and rows[0]["status"] == status


@then("the response is 422 naming the allowed statuses")
def _t3(ctx):
    assert ctx["r"].status_code == 422, ctx["r"].text
    msg = ctx["r"].json()["errors"]["status"]
    assert all(s in msg for s in ("open", "in progress", "done"))


@then("owner and due date are still null in the response and the meeting")
def _t4(ctx, client):
    body = ctx["r"].json()
    assert body.get("owner_id") is None and body.get("owner_name") is None and body.get("due_date") is None
    row = _mine(ctx, client)[0]
    assert row.get("owner_id") is None and row["owner_name"] is None and row["due_date"] is None


@then("title and meeting are unchanged")
def _t5(ctx, client):
    assert ctx["r"].status_code == 200, ctx["r"].text
    assert _mine(ctx, client)[0]["title"] == ctx["title"]
    with engine.connect() as c:
        mid = c.execute(sa.text("SELECT meeting_id FROM action_items WHERE id=:i"), {"i": ctx["aid"]}).scalar_one()
    assert str(mid) == ctx["mid"]
