# AC4-reject-bad-due-date

- **Given** a meeting exists and a person is on record
- **When** a create request is sent with the due date missing, not in YYYY-MM-DD form, or an impossible calendar date (e.g. 2026-02-30), and otherwise valid fields
- **Then** the request is rejected with an error naming the due_date field, and no action item is saved
