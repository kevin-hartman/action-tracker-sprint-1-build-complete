"""S2-add-item-from-meeting-page: server-decided validation, people list, and read-latency fitness tests."""

import re
import statistics
import time
from pathlib import Path

import pytest
import sqlalchemy as sa

from app.database import engine
from tests.action_support import new_meeting, new_person, payload, post, rows_for

FORM = Path(__file__).resolve().parents[1] / "client/src/components/AddActionForm.tsx"


@pytest.mark.testid("T60")
def test_owner_dropdown_source_is_current_people_in_native_select(client, db_session):
    _, gone = new_person(db_session, departed=True)
    pid, name = new_person(db_session)
    r = client.get("/api/people")
    assert r.status_code == 200, r.text
    names = {p["name"] for p in r.json()}
    with engine.connect() as c:
        current = {n for (n,) in c.execute(sa.text("SELECT name FROM people WHERE left_at IS NULL"))}
    assert names == current and name in names and gone not in names
    src = FORM.read_text()
    assert re.search(r"<select", src) and 'data-testid="action-owner-select"' in src
    assert not re.search(r'type="text"[^>]*owner|owner[^>]*type="text"', src, re.I)


@pytest.mark.testid("T65")
def test_meeting_read_after_add_under_500ms(client, db_session):
    mid = new_meeting(db_session)
    pid, _ = new_person(db_session)
    body = payload(pid)
    assert post(client, mid, body).status_code == 201
    client.get(f"/api/meetings/{mid}")  # warm
    samples = []
    for _ in range(9):
        start = time.perf_counter()
        r = client.get(f"/api/meetings/{mid}")
        samples.append(time.perf_counter() - start)
        assert r.status_code == 200 and body["title"] in [a["title"] for a in r.json()["actions"]]
    assert statistics.median(samples) < 0.5, samples


@pytest.mark.testid("T69")
def test_missing_owner_error_from_server_and_no_row(client, db_session):
    mid = new_meeting(db_session)
    body = payload(...)  # owner_id placeholder -> sent empty
    body["owner_id"] = ""
    r = post(client, mid, body)
    assert r.status_code == 422 and r.json()["errors"]["owner_id"]
    assert rows_for(mid, body["title"]) == []


@pytest.mark.testid("T73")
def test_bad_due_date_error_from_server_and_no_row(client, db_session):
    mid = new_meeting(db_session)
    pid, _ = new_person(db_session)
    body = payload(pid, due_date="")
    r = post(client, mid, body)
    assert r.status_code == 422 and r.json()["errors"]["due_date"]
    assert rows_for(mid, body["title"]) == []
