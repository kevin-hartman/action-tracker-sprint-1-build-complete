"""People persistence — the only layer that touches the ORM session for people."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Person


class PeopleRepository:
    def __init__(self, db: Session):
        self._db = db

    def list_current(self) -> list[Person]:
        """People who have not left, alphabetically."""
        stmt = select(Person).where(Person.left_at.is_(None)).order_by(Person.name)
        return list(self._db.scalars(stmt))
