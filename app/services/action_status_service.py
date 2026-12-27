"""Set an action item's status: validate against the one allowed set, then UPDATE status only (NFR1, NFR11)."""

import logging

from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.repositories.action_repository import ActionRepository
from app.repositories.session import get_session
from app.services.common import ActionView, SaveFailedError, ValidationError, _MessageError, parse_uuid

__all__ = [
    "ALLOWED_STATUSES",
    "ActionNotFoundError",
    "ActionStatusService",
    "ActionStatusView",
    "SaveFailedError",
    "ValidationError",
    "get_session",
]

logger = logging.getLogger(__name__)

ALLOWED_STATUSES = ("open", "in progress", "done")
INVALID_STATUS_MESSAGE = "Status must be one of: " + ", ".join(ALLOWED_STATUSES) + "."
STATUS_SAVE_FAILED_MESSAGE = "Could not save the status. Please try again."


class ActionNotFoundError(_MessageError):
    default_message = "Action item not found."


ActionStatusView = ActionView


class ActionStatusService:
    def __init__(self, db: Session):
        self._repo = ActionRepository(db)

    def set_status(self, action_id: str, status: object) -> ActionStatusView:
        if status not in ALLOWED_STATUSES:
            raise ValidationError({"status": INVALID_STATUS_MESSAGE})
        parsed_id = parse_uuid(action_id)
        if parsed_id is None:
            raise ActionNotFoundError()
        try:
            action = self._repo.update_status(parsed_id, status)
            if action is None:
                self._repo.rollback()
                raise ActionNotFoundError()
            owner_name = self._repo.current_owner_name(action.owner_id)
            view = action_view(action, owner_name)
            self._repo.commit()
        except SQLAlchemyError as exc:
            self._repo.rollback()
            logger.error("Failed to set status on action %s: %s", action_id, exc)
            raise SaveFailedError(STATUS_SAVE_FAILED_MESSAGE) from exc
        return view


def action_view(action, owner_name: str | None) -> ActionStatusView:
    return ActionView.of(action, owner_name)
