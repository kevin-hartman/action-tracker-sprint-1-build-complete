# AC4-bad-due-date-error-next-to-field

- **Given** the organizer is on a meeting's page with the add-action-item form
- **When** they submit with a title and an owner selected but the due date missing or invalid
- **Then** a message naming the due date field is shown next to the due date input, no item is added to the meeting's list, and no item is saved (none appears after reload)
