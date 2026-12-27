"""Meeting persistence — the only layer that touches the ORM session for meetings."""

import uuid
from datetime import date

from sqlalchemy import Date, Text, Uuid, insert, literal, select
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

    def meeting_and_current_owner(
        self, meeting_id: uuid.UUID, owner_id: uuid.UUID | None
    ) -> tuple[bool, tuple[uuid.UUID, str] | None]:
        """One round trip: does the meeting exist, and who is the owner if they are a current person."""
        owner_name = (
            select(Person.name).where(Person.id == owner_id, Person.left_at.is_(None)).scalar_subquery()
            if owner_id is not None
            else literal(None)
        )
        row = self._db.execute(select(Meeting.id, owner_name).where(Meeting.id == meeting_id)).first()
        if row is None:
            return False, None
        return True, ((owner_id, row[1]) if row[1] is not None else None)

    def add_action(
        self, meeting_id: uuid.UUID, title: str, owner_id: uuid.UUID, due_date: date, status: str
    ) -> uuid.UUID | None:
        """Insert the action only while its owner is still a current person (share-locked until commit).

        Returns the new id, or None when the owner was removed/departed (nothing inserted)."""
        source = (
            select(
                literal(meeting_id, Uuid).label("meeting_id"),
                literal(title, Text).label("title"),
                Person.id,
                literal(due_date, Date).label("due_date"),
                literal(status, Text).label("status"),
            )
            .where(Person.id == owner_id, Person.left_at.is_(None))
            .with_for_update(read=True)
        )
        stmt = (
            insert(ActionItem)
            .from_select(["meeting_id", "title", "owner_id", "due_date", "status"], source)
            .returning(ActionItem.id)
        )
        return self._db.execute(stmt).scalar_one_or_none()

    def actions_with_owner_names(self, meeting_id: uuid.UUID) -> list[tuple[ActionItem, str | None]]:
        """A meeting's actions, each with its current owner's name (None if unowned, unknown or departed)."""
        stmt = (
            select(ActionItem, Person.name)
            .outerjoin(Person, (Person.id == ActionItem.owner_id) & Person.left_at.is_(None))
            .where(ActionItem.meeting_id == meeting_id)
            .order_by(ActionItem.due_date.asc().nulls_last(), ActionItem.title)
        )
        return [(action, name) for action, name in self._db.execute(stmt).all()]
