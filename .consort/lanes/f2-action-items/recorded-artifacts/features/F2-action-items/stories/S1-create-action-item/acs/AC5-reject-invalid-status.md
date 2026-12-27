# AC5-reject-invalid-status

- **Given** a meeting exists and a person is on record
- **When** a create request is sent with a status value that is not a valid action status, and otherwise valid fields
- **Then** the request is rejected with an error naming the status field, and no action item is saved
