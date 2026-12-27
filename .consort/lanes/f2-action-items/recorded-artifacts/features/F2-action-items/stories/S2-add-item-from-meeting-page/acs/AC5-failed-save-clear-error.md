# AC5-failed-save-clear-error

- **Given** the organizer is on a meeting's page with a fully valid add-action-item form, and the save fails on the server (e.g. the database is unreachable)
- **When** they submit the form
- **Then** a clear error message is shown on the page, no item is added to the meeting's list, and nothing is half-saved (no item, owned or unowned, exists for the attempt once the backend is back)
