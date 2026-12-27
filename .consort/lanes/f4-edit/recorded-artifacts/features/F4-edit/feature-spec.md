# Edit an action item and reassign its owner

## Summary
From the meeting page a participant can edit an action item's details and reassign its owner. Edits persist across reloads. Invalid input is rejected, and nothing is half-saved.

## Stories
- S1-edit-item-details: edit an item's details from the meeting page; the changes persist after reload.
- S2-reassign-owner: reassign an item to a different owner using the shared owner dropdown.
- S3-reject-invalid-edit: reject an invalid owner or due date with a message next to the field; a failed save shows a clear error and changes nothing.

## Data semantics
An imported item may have no owner and no due date. Editing it does not require either field. Any value the user does enter must be valid.

## Out of scope
- Creating or deleting items (edit and reassign only).

## Open questions
- Must an edit of an imported item with no owner or due date supply both? Recommended: no. Editing does not force these fields onto the row, but anything entered must be valid (S1 AC3). The PO confirms at the spec gate.
