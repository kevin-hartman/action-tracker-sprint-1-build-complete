"""Meeting business rules: validate, then save atomically (NFR1, NFR11)."""

import logging
import uuid
from dataclasses import dataclass
from datetime import date

from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.repositories.meeting_repository import MeetingRepository
from app.repositories.session import get_session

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

SAVE_FAILED_MESSAGE = "Could not save the meeting. Please try again."
LIST_FAILED_MESSAGE = "Could not load meetings. Please try again."
OPEN_FAILED_MESSAGE = "Could not open the meeting. Please try again."
NOT_FOUND_MESSAGE = "Meeting not found."


class ValidationError(Exception):
    def __init__(self, errors: dict[str, str]):
        super().__init__("; ".join(errors.values()))
        self.errors = errors


class SaveFailedError(Exception):
    def __init__(self, message: str = SAVE_FAILED_MESSAGE):
        super().__init__(message)
        self.message = message


class ListFailedError(Exception):
    def __init__(self, message: str = LIST_FAILED_MESSAGE):
        super().__init__(message)
        self.message = message


class MeetingNotFoundError(Exception):
    def __init__(self, message: str = NOT_FOUND_MESSAGE):
        super().__init__(message)
        self.message = message


class OpenFailedError(Exception):
    def __init__(self, message: str = OPEN_FAILED_MESSAGE):
        super().__init__(message)
        self.message = message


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


def _parse_uuid(value: str) -> uuid.UUID | None:
    try:
        return uuid.UUID(value)
    except (ValueError, TypeError):
        return None


def _parse_date(value: object) -> date | None:
    if not isinstance(value, str) or not value.strip():
        return None
    try:
        return date.fromisoformat(value.strip())
    except ValueError:
        return None


class MeetingService:
    def __init__(self, db: Session):
        self._repo = MeetingRepository(db)

    def create(self, title: object, meeting_date: object) -> MeetingView:
        clean_title = title.strip() if isinstance(title, str) else ""
        parsed_date = _parse_date(meeting_date)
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
        parsed_id = _parse_uuid(meeting_id)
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
