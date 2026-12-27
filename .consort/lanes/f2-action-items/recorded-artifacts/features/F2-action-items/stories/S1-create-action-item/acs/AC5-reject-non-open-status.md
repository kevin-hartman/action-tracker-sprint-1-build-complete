# AC5-reject-non-open-status

- **Given** a meeting exists and a person is on record
- **When** a create request is sent directly to the API with any status other than 'open' — including the otherwise valid statuses 'in progress' and 'done', and an unknown value such as 'closed'
- **Then** the request is rejected with a validation error naming the status field and no item is saved; only 'open' (or an omitted status, which defaults to open) is accepted on create

Example rejected values for tests: 'in progress', 'done', 'closed'.
