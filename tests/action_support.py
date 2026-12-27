"""Shared helpers for the create-action-item tests (real paired-branch DB, per-run-unique keys)."""

import uuid

import sqlalchemy as sa

from app.database import engine

SVC_ADD = "app.repositories.meeting_repository.MeetingRepository.add_action"
SVC_COMMIT = "app.repositories.meeting_repository.MeetingRepository.commit"


def new_meeting(db) -> str:
    mid = db.execute(
        sa.text("INSERT INTO meetings (title, meeting_date) VALUES (:t, '2026-03-15') RETURNING id"),
        {"t": f"mtg-{uuid.uuid4()}"},
    ).scalar_one()
    db.commit()
    return str(mid)


def new_person(db, departed=False) -> tuple[str, str]:
    name = f"person-{uuid.uuid4()}"
    pid = db.execute(
        sa.text("INSERT INTO people (name, left_at) VALUES (:n, CASE WHEN :d THEN now() END) RETURNING id"),
        {"n": name, "d": departed},
    ).scalar_one()
    db.commit()
    return str(pid), name


def payload(owner_id, **over):
    body = {"title": f"act-{uuid.uuid4()}", "owner_id": owner_id, "due_date": "2026-06-30"}
    body.update(over)
    return {k: v for k, v in body.items() if v is not ...}


def post(client, mid, body):
    return client.post(f"/api/meetings/{mid}/actions", json=body)


def rows_for(mid, title=None) -> list:
    sql = "SELECT id, owner_id, due_date, status, title FROM action_items WHERE meeting_id=:m"
    params = {"m": mid}
    if title is not None:
        sql += " AND title=:t"
        params["t"] = title
    with engine.connect() as c:
        return list(c.execute(sa.text(sql), params).all())
