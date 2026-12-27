"""People business rules: only current people can own an action item."""

import logging
from dataclasses import dataclass

from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.repositories.people_repository import PeopleRepository
from app.repositories.session import get_session
from app.services.common import ListFailedError

__all__ = ["PeopleService", "PersonView", "ListFailedError", "get_session"]

logger = logging.getLogger(__name__)

PEOPLE_LIST_FAILED_MESSAGE = "Could not load people. Please try again."


@dataclass(frozen=True)
class PersonView:
    id: str
    name: str


class PeopleService:
    def __init__(self, db: Session):
        self._repo = PeopleRepository(db)

    def list_current(self) -> list[PersonView]:
        try:
            people = self._repo.list_current()
        except SQLAlchemyError as exc:
            logger.error("Failed to list people: %s", exc)
            raise ListFailedError(PEOPLE_LIST_FAILED_MESSAGE) from exc
        return [PersonView(id=str(p.id), name=p.name) for p in people]
