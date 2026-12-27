# AC3-failed-save-shows-error-nothing-half-saved

**Given** an action item open in the edit form, with its title and owner both changed to valid values
**When** the save fails on the server (for example, a storage error part-way through)
**Then** a clear error message is shown, and after reload every field of the item is unchanged: none of the edits are partly applied
