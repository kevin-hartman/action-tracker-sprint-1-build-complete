"""Meeting business rules: validate, then save atomically (NFR1, NFR11)."""

import logging
from dataclasses import dataclass

from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.repositories.meeting_repository import MeetingRepository
from app.repositories.session import get_session
from app.services.common import (
    ListFailedError,
    MeetingNotFoundError,
    OpenFailedError,
    SaveFailedError,
    ValidationError,
    parse_date,
    parse_uuid,
)

__all__ = [
    "MeetingService",
    "MeetingView",
    "ValidationError",
    "SaveFailedError",
    "ListFailedError",
    "MeetingNotFoundError",
    "OpenFailedError",
    "MeetingDetailView",
    "ActionView",
    "get_session",
]

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class MeetingView:
    id: str
    title: str
    date: str

    @classmethod
    def of(cls, meeting) -> "MeetingView":
        return cls(id=str(meeting.id), title=meeting.title, date=meeting.meeting_date.isoformat())


@dataclass(frozen=True)
class ActionView:
    id: str
    title: str
    owner_name: str | None
    due_date: str | None
    status: str

    @classmethod
    def of(cls, action, owner_name: str | None) -> "ActionView":
        due = action.due_date.isoformat() if action.due_date else None
        return cls(id=str(action.id), title=action.title, owner_name=owner_name, due_date=due, status=action.status)


@dataclass(frozen=True)
class MeetingDetailView:
    id: str
    title: str
    date: str
    actions: list[ActionView]


class MeetingService:
    def __init__(self, db: Session):
        self._repo = MeetingRepository(db)

    def create(self, title: object, meeting_date: object) -> MeetingView:
        clean_title = title.strip() if isinstance(title, str) else ""
        parsed_date = parse_date(meeting_date)
        errors: dict[str, str] = {}
        if not clean_title:
            errors["title"] = "Title is required."
        if parsed_date is None:
            errors["date"] = "A valid date is required."
        if errors:
            raise ValidationError(errors)
        try:
            meeting = self._repo.add(clean_title, parsed_date)
            self._repo.commit()
            self._repo.refresh(meeting)
        except SQLAlchemyError as exc:
            self._repo.rollback()
            raise SaveFailedError() from exc
        return MeetingView.of(meeting)

    def list(self) -> list[MeetingView]:
        try:
            meetings = self._repo.list_newest_first()
        except SQLAlchemyError as exc:
            logger.error("Failed to list meetings: %s", exc)
            raise ListFailedError() from exc
        return [MeetingView.of(m) for m in meetings]

    def open(self, meeting_id: str) -> MeetingDetailView:
        parsed_id = parse_uuid(meeting_id)
        if parsed_id is None:
            raise MeetingNotFoundError()
        try:
            meeting = self._repo.get(parsed_id)
            if meeting is None:
                raise MeetingNotFoundError()
            rows = self._repo.actions_with_owner_names(parsed_id)
        except SQLAlchemyError as exc:
            logger.error("Failed to open meeting %s: %s", meeting_id, exc)
            raise OpenFailedError() from exc
        head = MeetingView.of(meeting)
        actions = [ActionView.of(action, name) for action, name in rows]
        return MeetingDetailView(id=head.id, title=head.title, date=head.date, actions=actions)
