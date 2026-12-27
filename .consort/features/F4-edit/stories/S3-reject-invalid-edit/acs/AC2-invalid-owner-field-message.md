# AC2-invalid-owner-field-message

**Given** an action item open in the edit form, where the selected new owner has departed or been removed since the form loaded
**When** the participant saves
**Then** the edit is rejected, a message appears next to the owner field, the form stays open with the participant's input, and after reload the item still shows its original owner
