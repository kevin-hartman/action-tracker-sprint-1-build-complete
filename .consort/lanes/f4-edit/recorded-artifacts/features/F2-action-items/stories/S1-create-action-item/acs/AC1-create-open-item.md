# AC1-create-open-item

- **Given** a meeting exists and a person is on record
- **When** a create request is sent for that meeting with a non-blank title, that person as owner, a valid due date, and no status
- **Then** the item is created and returned with that title, that single owner (id and name), that due date and status 'open', and exactly one stored item exists for the request, owned by that person
