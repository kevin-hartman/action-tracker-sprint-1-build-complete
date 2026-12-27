"""Meeting persistence — the only layer that touches the ORM session for meetings."""

import uuid
from datetime import date

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import ActionItem, Meeting, Person


class MeetingRepository:
    def __init__(self, db: Session):
        self._db = db

    def add(self, title: str, meeting_date: date) -> Meeting:
        meeting = Meeting(title=title, meeting_date=meeting_date)
        self._db.add(meeting)
        self._db.flush()
        return meeting

    def commit(self) -> None:
        self._db.commit()

    def rollback(self) -> None:
        self._db.rollback()

    def refresh(self, meeting: Meeting) -> None:
        self._db.refresh(meeting)

    def list_newest_first(self) -> list[Meeting]:
        stmt = select(Meeting).order_by(Meeting.meeting_date.desc(), Meeting.created_at.desc())
        return list(self._db.scalars(stmt))

    def get(self, meeting_id: uuid.UUID) -> Meeting | None:
        return self._db.get(Meeting, meeting_id)

    def actions_with_owner_names(self, meeting_id: uuid.UUID) -> list[tuple[ActionItem, str | None]]:
        """A meeting's actions, each with its current owner's name (None if unowned, unknown or departed)."""
        stmt = (
            select(ActionItem, Person.name)
            .outerjoin(Person, (Person.id == ActionItem.owner_id) & Person.left_at.is_(None))
            .where(ActionItem.meeting_id == meeting_id)
            .order_by(ActionItem.due_date.asc().nulls_last(), ActionItem.title)
        )
        return [(action, name) for action, name in self._db.execute(stmt).all()]
