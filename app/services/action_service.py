"""Action-item business rules: validate every field, then save atomically (NFR1, NFR2)."""

import logging
import uuid
from dataclasses import dataclass
from datetime import date

from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.repositories.meeting_repository import MeetingRepository
from app.services.common import MeetingNotFoundError, SaveFailedError, ValidationError, parse_date, parse_uuid

__all__ = ["ActionService", "CreatedActionView"]

logger = logging.getLogger(__name__)

ACTION_SAVE_FAILED_MESSAGE = "Could not save the action item. Please try again."
OWNER_GONE_MESSAGE = "The owner is no longer available. Choose another owner and try again."
NEW_ACTION_STATUS = "open"


class _OwnerGoneError(Exception):
    pass


@dataclass(frozen=True)
class CreatedActionView:
    id: str
    meeting_id: str
    title: str
    owner_id: str
    owner_name: str
    due_date: str
    status: str


@dataclass(frozen=True)
class _ValidAction:
    title: str
    owner_id: uuid.UUID
    owner_name: str
    due_date: date
    status: str


class ActionService:
    def __init__(self, db: Session):
        self._repo = MeetingRepository(db)

    def create(self, meeting_id: str, title: object, owner_id: object, due_date: object, status: object) -> CreatedActionView:
        parsed_meeting = parse_uuid(meeting_id)
        if parsed_meeting is None:
            raise MeetingNotFoundError()
        exists, owner = self._repo.meeting_and_current_owner(parsed_meeting, _owner_uuid(owner_id))
        if not exists:
            raise MeetingNotFoundError()
        valid = _validate(title, owner, due_date, status)
        try:
            action_id = self._repo.add_action(parsed_meeting, valid.title, valid.owner_id, valid.due_date, valid.status)
            if action_id is None:
                raise _OwnerGoneError()
            self._repo.commit()
        except _OwnerGoneError as exc:
            self._fail(meeting_id, "owner removed before save")
            raise SaveFailedError(OWNER_GONE_MESSAGE) from exc
        except SQLAlchemyError as exc:
            self._fail(meeting_id, exc)
            raise SaveFailedError(ACTION_SAVE_FAILED_MESSAGE) from exc
        return CreatedActionView(
            id=str(action_id),
            meeting_id=str(parsed_meeting),
            title=valid.title,
            owner_id=str(valid.owner_id),
            owner_name=valid.owner_name,
            due_date=valid.due_date.isoformat(),
            status=valid.status,
        )

    def _fail(self, meeting_id: str, reason: object) -> None:
        self._repo.rollback()
        logger.error("Failed to create action item on meeting %s: %s", meeting_id, reason)


def _owner_uuid(owner_id: object) -> uuid.UUID | None:
    return parse_uuid(owner_id) if isinstance(owner_id, str) else None


def _validate(title: object, owner: tuple[uuid.UUID, str] | None, due_date: object, status: object) -> _ValidAction:
    errors: dict[str, str] = {}
    clean_title = title.strip() if isinstance(title, str) else ""
    if not clean_title:
        errors["title"] = "Title is required."
    if owner is None:
        errors["owner_id"] = "Choose a current person as the owner."
    parsed_due = _parse_strict_iso_date(due_date)
    if parsed_due is None:
        errors["due_date"] = "A valid due date (YYYY-MM-DD) is required."
    clean_status = NEW_ACTION_STATUS if status is None else status
    if clean_status != NEW_ACTION_STATUS:
        errors["status"] = "A new action item must be open."
    if errors:
        raise ValidationError(errors)
    return _ValidAction(clean_title, owner[0], owner[1], parsed_due, clean_status)


def _parse_strict_iso_date(value: object) -> date | None:
    """Only a calendar-valid YYYY-MM-DD string is accepted."""
    if not isinstance(value, str) or len(value.strip()) != 10:
        return None
    return parse_date(value)
