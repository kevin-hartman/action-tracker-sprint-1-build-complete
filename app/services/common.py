"""Shared service-layer errors and input parsers (one home for both services)."""

import uuid
from dataclasses import dataclass
from datetime import date

SAVE_FAILED_MESSAGE = "Could not save the meeting. Please try again."
LIST_FAILED_MESSAGE = "Could not load meetings. Please try again."
OPEN_FAILED_MESSAGE = "Could not open the meeting. Please try again."
NOT_FOUND_MESSAGE = "Meeting not found."


class ValidationError(Exception):
    def __init__(self, errors: dict[str, str]):
        super().__init__("; ".join(errors.values()))
        self.errors = errors


class _MessageError(Exception):
    default_message = ""

    def __init__(self, message: str | None = None):
        self.message = message or self.default_message
        super().__init__(self.message)


class SaveFailedError(_MessageError):
    default_message = SAVE_FAILED_MESSAGE


class ListFailedError(_MessageError):
    default_message = LIST_FAILED_MESSAGE


class MeetingNotFoundError(_MessageError):
    default_message = NOT_FOUND_MESSAGE


class OpenFailedError(_MessageError):
    default_message = OPEN_FAILED_MESSAGE


def parse_uuid(value: object) -> uuid.UUID | None:
    try:
        return uuid.UUID(value)
    except (ValueError, TypeError, AttributeError):
        return None


def parse_date(value: object) -> date | None:
    if not isinstance(value, str) or not value.strip():
        return None
    try:
        return date.fromisoformat(value.strip())
    except ValueError:
        return None


@dataclass(frozen=True)
class ActionView:
    id: str
    meeting_id: str
    title: str
    owner_id: str | None
    owner_name: str | None
    due_date: str | None
    status: str

    @classmethod
    def of(cls, action, owner_name: str | None) -> "ActionView":
        return cls(
            id=str(action.id),
            meeting_id=str(action.meeting_id),
            title=action.title,
            owner_id=str(action.owner_id) if action.owner_id else None,
            owner_name=owner_name,
            due_date=action.due_date.isoformat() if action.due_date else None,
            status=action.status,
        )
