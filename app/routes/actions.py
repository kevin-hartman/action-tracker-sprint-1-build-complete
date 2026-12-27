"""Actions JSON API (EP1-set-action-status). Validates input shape and delegates to the service."""

from dataclasses import asdict

from fastapi import APIRouter, Depends
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.routes.meetings import _validation_response
from app.services.action_status_service import (
    ActionNotFoundError,
    ActionStatusService,
    SaveFailedError,
    ValidationError,
    get_session,
)

router = APIRouter(prefix="/api/actions", tags=["actions"])


class SetStatusRequest(BaseModel):
    status: object = None


def _service(db: Session = Depends(get_session)) -> ActionStatusService:
    return ActionStatusService(db)


@router.patch("/{action_id}")
def set_action_status(action_id: str, body: SetStatusRequest, service: ActionStatusService = Depends(_service)):
    try:
        return asdict(service.set_status(action_id, body.status))
    except ValidationError as exc:
        return _validation_response(exc)
    except ActionNotFoundError as exc:
        return JSONResponse(status_code=404, content={"error": exc.message})
    except SaveFailedError as exc:
        return JSONResponse(status_code=503, content={"error": exc.message})
