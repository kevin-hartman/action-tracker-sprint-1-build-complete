"""Action-item persistence — the only layer that touches the ORM session for action status writes."""

import uuid

from sqlalchemy import select, update
from sqlalchemy.orm import Session

from app.models import ActionItem, Person


class ActionRepository:
    def __init__(self, db: Session):
        self._db = db

    def update_status(self, action_id: uuid.UUID, status: str) -> ActionItem | None:
        """UPDATE only the status column; returns the updated action, or None if it does not exist."""
        stmt = (
            update(ActionItem)
            .where(ActionItem.id == action_id)
            .values(status=status)
            .returning(ActionItem)
            .execution_options(synchronize_session=False)
        )
        return self._db.scalars(stmt).one_or_none()

    def current_owner_name(self, owner_id: uuid.UUID | None) -> str | None:
        if owner_id is None:
            return None
        return self._db.scalar(select(Person.name).where(Person.id == owner_id, Person.left_at.is_(None)))

    def commit(self) -> None:
        self._db.commit()

    def rollback(self) -> None:
        self._db.rollback()
