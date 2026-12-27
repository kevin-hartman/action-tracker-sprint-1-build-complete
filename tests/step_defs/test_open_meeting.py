import uuid

import pytest
import sqlalchemy as sa
from fastapi.testclient import TestClient
from pytest_bdd import given, scenario, then, when
from sqlalchemy.exc import OperationalError
from sqlalchemy.orm import Session

from app.database import engine
from app.main import app
from app.repositories.session import get_session

F = "../features/open_meeting.feature"


class _UnreachableSession(Session):
    def _boom(self, *a, **k):
        raise OperationalError("SELECT", {}, Exception("database unreachable"))

    execute = scalars = scalar = get = query = _boom


@pytest.fixture
def ctx():
    return {}


@pytest.fixture
def unreachable_client():
    def _override():
        db = _UnreachableSession(bind=engine, autoflush=False)
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_session] = _override
    yield TestClient(app, raise_server_exceptions=False)
    app.dependency_overrides.pop(get_session, None)


def _meeting(db):
    title = f"mtg-{uuid.uuid4()}"
    mid = db.execute(
        sa.text("INSERT INTO meetings (title, meeting_date) VALUES (:t, '2026-03-15') RETURNING id"), {"t": title}
    ).scalar_one()
    return str(mid), title


def _person(db, name):
    return str(db.execute(sa.text("INSERT INTO people (name) VALUES (:n) RETURNING id"), {"n": name}).scalar_one())


def _action(db, mid, title, owner_id=None, due=None, status="open"):
    db.execute(
        sa.text(
            "INSERT INTO action_items (meeting_id, title, owner_id, due_date, status) "
            "VALUES (:m, :t, :o, :d, :s)"
        ),
        {"m": mid, "t": title, "o": owner_id, "d": due, "s": status},
    )


@pytest.mark.testid("T41")
@scenario(F, "Open meeting returns its owned dated action")
def test_open_owned_dated():
    pass


@pytest.mark.testid("T42")
@scenario(F, "Open meeting returns only its own actions")
def test_open_only_own_actions():
    pass


@pytest.mark.testid("T43")
@scenario(F, "Unknown meeting id returns 404")
def test_open_unknown_404():
    pass


@pytest.mark.testid("T56")
@scenario(F, "Unowned action has a null owner name")
def test_unowned_null_owner():
    pass


@pytest.mark.testid("T60")
@scenario(F, "Undated action has a null due date")
def test_undated_null_due():
    pass


@pytest.mark.testid("T63")
@scenario(F, "Departed owner action has a null owner name")
def test_departed_owner_null():
    pass


@pytest.mark.testid("T72")
@scenario(F, "Unreachable database returns a clear error")
def test_unreachable_503():
    pass


@given("a meeting seeded with an owned dated action")
def _g_owned(ctx, db_session):
    mid, title = _meeting(db_session)
    pid = _person(db_session, f"p-{uuid.uuid4()}")
    atitle = f"act-{uuid.uuid4()}"
    _action(db_session, mid, atitle, owner_id=pid, due="2026-04-01", status="in progress")
    pname = db_session.execute(sa.text("SELECT name FROM people WHERE id=:i"), {"i": pid}).scalar_one()
    db_session.commit()
    ctx.update(mid=mid, title=title, atitle=atitle, owner=pname)


@given("a meeting seeded with several actions and another meeting with an action")
def _g_several(ctx, db_session):
    mid, title = _meeting(db_session)
    other, _ = _meeting(db_session)
    titles = {f"act-{uuid.uuid4()}" for _ in range(3)}
    for t in titles:
        _action(db_session, mid, t)
    ctx["other_title"] = f"act-{uuid.uuid4()}"
    _action(db_session, other, ctx["other_title"])
    db_session.commit()
    ctx.update(mid=mid, titles=titles)


@given("an id that matches no meeting")
def _g_none(ctx):
    ctx["mid"] = str(uuid.uuid4())


@given("a meeting seeded with an action whose owner is null")
def _g_unowned(ctx, db_session):
    mid, _ = _meeting(db_session)
    _action(db_session, mid, f"act-{uuid.uuid4()}", owner_id=None, due="2026-04-01")
    db_session.commit()
    ctx["mid"] = mid


@given("a meeting seeded with an action that has no due date")
def _g_undated(ctx, db_session):
    mid, _ = _meeting(db_session)
    _action(db_session, mid, f"act-{uuid.uuid4()}", due=None)
    db_session.commit()
    ctx["mid"] = mid


@given("a meeting seeded with an action whose owner matches no people row")
def _g_departed(ctx, db_session):
    mid, title = _meeting(db_session)
    _action(db_session, mid, f"act-{uuid.uuid4()}", owner_id=str(uuid.uuid4()), due="2026-04-01")
    db_session.commit()
    ctx.update(mid=mid, title=title)


@when("the organizer opens the meeting")
def _w_open(ctx, client):
    ctx["resp"] = client.get(f"/api/meetings/{ctx['mid']}")


@when("the organizer opens the meeting and the database is unreachable")
def _w_open_unreachable(ctx, unreachable_client):
    ctx["resp"] = unreachable_client.get(f"/api/meetings/{ctx['mid']}")


@then("the response is 200 with the meeting and that action's title owner name due date and status")
def _t_owned(ctx):
    r = ctx["resp"]
    assert r.status_code == 200
    b = r.json()
    assert (b["id"], b["title"], b["date"]) == (ctx["mid"], ctx["title"], "2026-03-15")
    [a] = b["actions"]
    assert (a["title"], a["owner_name"], a["due_date"], a["status"]) == (
        ctx["atitle"],
        ctx["owner"],
        "2026-04-01",
        "in progress",
    )


@then("the response lists every one of its actions and none from the other meeting")
def _t_several(ctx):
    r = ctx["resp"]
    assert r.status_code == 200
    got = {a["title"] for a in r.json()["actions"]}
    assert got == ctx["titles"]
    assert ctx["other_title"] not in got


@then("the response is 404 with an error body")
def _t_404(ctx):
    r = ctx["resp"]
    assert r.status_code == 404
    assert isinstance(r.json().get("error"), str) and r.json()["error"].strip()


@then("the action has a null owner name")
def _t_null_owner(ctx):
    r = ctx["resp"]
    assert r.status_code == 200
    [a] = r.json()["actions"]
    assert a["owner_name"] is None


@then("the action has a null due date")
def _t_null_due(ctx):
    r = ctx["resp"]
    assert r.status_code == 200
    [a] = r.json()["actions"]
    assert a["due_date"] is None


@then("the action has a null owner name and the meeting is intact")
def _t_departed(ctx):
    r = ctx["resp"]
    assert r.status_code == 200
    b = r.json()
    assert (b["id"], b["title"]) == (ctx["mid"], ctx["title"])
    [a] = b["actions"]
    assert a["owner_name"] is None


@then("the response is 503 with a clear error and no partial meeting")
def _t_503(ctx):
    r = ctx["resp"]
    assert r.status_code == 503
    b = r.json()
    assert isinstance(b.get("error"), str) and b["error"].strip()
    assert "title" not in b and "actions" not in b and "id" not in b
