# AC6-failed-save-atomic

- **Given** a meeting exists and a create request passes validation
- **When** the save fails after validation (the owner is removed before the save completes, the commit fails, or the database is unreachable)
- **Then** a clear error is returned and no action item exists for the request, in particular none without an owner
