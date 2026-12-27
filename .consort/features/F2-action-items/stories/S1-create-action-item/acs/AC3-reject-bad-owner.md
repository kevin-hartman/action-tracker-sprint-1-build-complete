# AC3-reject-bad-owner

- **Given** a meeting exists
- **When** a create request is sent with the owner missing, or with an owner who is not a current person on record, and otherwise valid fields
- **Then** the request is rejected with an error naming the owner field, and no action item is saved
