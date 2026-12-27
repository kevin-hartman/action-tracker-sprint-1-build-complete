"""Meetings JSON API (create, list, open). Validates input shape and delegates to the service."""

from dataclasses import asdict

from fastapi import APIRouter, Depends
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.services.meeting_service import (
    ListFailedError,
    MeetingNotFoundError,
    MeetingService,
    OpenFailedError,
    SaveFailedError,
    ValidationError,
    get_session,
)

router = APIRouter(prefix="/api/meetings", tags=["meetings"])


class CreateMeetingRequest(BaseModel):
    title: str | None = None
    date: str | None = None


def _service(db: Session = Depends(get_session)) -> MeetingService:
    return MeetingService(db)


@router.post("", status_code=201)
def create_meeting(body: CreateMeetingRequest, service: MeetingService = Depends(_service)):
    try:
        return asdict(service.create(body.title, body.date))
    except ValidationError as exc:
        field, message = next(iter(exc.errors.items()))
        return JSONResponse(
            status_code=422,
            content={"detail": {"field": field, "message": message}, "errors": exc.errors},
        )
    except SaveFailedError as exc:
        return JSONResponse(status_code=500, content={"error": exc.message})


@router.get("")
def list_meetings(service: MeetingService = Depends(_service)):
    try:
        return [asdict(m) for m in service.list()]
    except ListFailedError as exc:
        return JSONResponse(status_code=503, content={"error": exc.message})


@router.get("/{meeting_id}")
def open_meeting(meeting_id: str, service: MeetingService = Depends(_service)):
    try:
        return asdict(service.open(meeting_id))
    except MeetingNotFoundError as exc:
        return JSONResponse(status_code=404, content={"error": exc.message})
    except OpenFailedError as exc:
        return JSONResponse(status_code=503, content={"error": exc.message})
