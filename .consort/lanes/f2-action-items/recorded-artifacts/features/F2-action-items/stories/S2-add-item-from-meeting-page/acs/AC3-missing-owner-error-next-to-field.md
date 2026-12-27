# AC3-missing-owner-error-next-to-field

- **Given** the organizer is on a meeting's page with the add-action-item form
- **When** they submit with a title and valid due date but no owner selected
- **Then** a message naming the owner field is shown next to the owner dropdown, no item is added to the meeting's list, and no item is saved (none appears after reload)
