"""S1-set-status-api: invalid status is rejected before any repository write."""

import uuid
from unittest.mock import MagicMock, patch

import pytest

from app.services.action_status_service import ActionStatusService
from app.services.common import ValidationError

REPO = "app.repositories.action_repository.ActionRepository"


@pytest.mark.testid("T18")
def test_invalid_status_never_reaches_repository_write():
    with patch(f"{REPO}.update_status") as upd:
        with pytest.raises(ValidationError):
            ActionStatusService(MagicMock()).set_status(str(uuid.uuid4()), "blocked")
        upd.assert_not_called()
