"""Action-item business rules: validate every field, then save atomically (NFR1, NFR2)."""

import logging
import uuid
from dataclasses import dataclass
from datetime import date

from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.repositories.action_repository import ActionRepository
from app.repositories.meeting_repository import MeetingRepository
from app.services.action_status_service import (
    ALLOWED_STATUSES,
    INVALID_STATUS_MESSAGE,
    ActionNotFoundError,
    ActionStatusView,
    action_view,
)
from app.services.common import MeetingNotFoundError, SaveFailedError, ValidationError, parse_date, parse_uuid

__all__ = ["ActionService", "CreatedActionView"]

logger = logging.getLogger(__name__)

ACTION_SAVE_FAILED_MESSAGE = "Could not save the action item. Please try again."
EDIT_SAVE_FAILED_MESSAGE = "Could not save your changes. Please try again."
TITLE_REQUIRED_MESSAGE = "Title is required."
OWNER_NOT_CURRENT_MESSAGE = "Choose a current person as the owner."
DUE_DATE_INVALID_MESSAGE = "A valid due date (YYYY-MM-DD) is required."
OWNER_DEPARTED_MESSAGE = "That person is no longer available — choose another owner."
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
        self._actions = ActionRepository(db)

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

    def edit(self, action_id: str, title: object, owner_id: object, due_date: object, status: object) -> ActionStatusView:
        """Validate every field, then UPDATE title/owner/due/status in one transaction (NFR1, NFR11)."""
        errors = _edit_field_errors(title, owner_id, due_date, status)
        if errors:
            raise ValidationError(errors)
        parsed_id = parse_uuid(action_id)
        if parsed_id is None:
            raise ActionNotFoundError()
        owner = parse_uuid(owner_id) if owner_id is not None else None
        try:
            self._require_assignable_owner(parsed_id, owner)
            action = self._actions.update(parsed_id, title.strip(), owner, _parse_strict_iso_date(due_date), status)
            if action is None:
                self._actions.rollback()
                raise ActionNotFoundError()
            view = action_view(action, self._actions.current_owner_name(action.owner_id))
            self._actions.commit()
        except SQLAlchemyError as exc:
            self._actions.rollback()
            logger.error("Failed to edit action %s: %s", action_id, exc)
            raise SaveFailedError(EDIT_SAVE_FAILED_MESSAGE) from exc
        return view

    def _require_assignable_owner(self, action_id: uuid.UUID, owner: uuid.UUID | None) -> None:
        """A new owner must be a current person; keeping the item's existing (even departed) owner is allowed."""
        if owner is None or self._actions.current_owner_name(owner) is not None:
            return
        if self._actions.owner_id_of(action_id) != owner:
            raise ValidationError({"owner_id": OWNER_DEPARTED_MESSAGE})

    def _fail(self, meeting_id: str, reason: object) -> None:
        self._repo.rollback()
        logger.error("Failed to create action item on meeting %s: %s", meeting_id, reason)


def _owner_uuid(owner_id: object) -> uuid.UUID | None:
    return parse_uuid(owner_id) if isinstance(owner_id, str) else None


def _edit_field_errors(title: object, owner_id: object, due_date: object, status: object) -> dict[str, str]:
    errors: dict[str, str] = {}
    if not (isinstance(title, str) and title.strip()):
        errors["title"] = TITLE_REQUIRED_MESSAGE
    if owner_id is not None and _owner_uuid(owner_id) is None:
        errors["owner_id"] = OWNER_NOT_CURRENT_MESSAGE
    if due_date is not None and _parse_strict_iso_date(due_date) is None:
        errors["due_date"] = DUE_DATE_INVALID_MESSAGE
    if status not in ALLOWED_STATUSES:
        errors["status"] = INVALID_STATUS_MESSAGE
    return errors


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
