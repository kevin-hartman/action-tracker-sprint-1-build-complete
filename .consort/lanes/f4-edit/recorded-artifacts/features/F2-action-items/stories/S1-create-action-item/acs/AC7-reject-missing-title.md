# AC7-reject-missing-title

- **Given** a meeting exists and a person is on record
- **When** a create request is sent with the title missing, empty, or whitespace-only, and a valid owner and due date
- **Then** the request is rejected with an error naming the title field, and no action item is saved
