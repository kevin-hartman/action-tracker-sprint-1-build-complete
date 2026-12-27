"""People JSON API (current people, the owner choices). Delegates to the service."""

from dataclasses import asdict

from fastapi import APIRouter, Depends
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session

from app.services.people_service import ListFailedError, PeopleService, get_session

router = APIRouter(prefix="/api/people", tags=["people"])


def _service(db: Session = Depends(get_session)) -> PeopleService:
    return PeopleService(db)


@router.get("")
def list_people(service: PeopleService = Depends(_service)):
    try:
        return [asdict(p) for p in service.list_current()]
    except ListFailedError as exc:
        return JSONResponse(status_code=503, content={"error": exc.message})
