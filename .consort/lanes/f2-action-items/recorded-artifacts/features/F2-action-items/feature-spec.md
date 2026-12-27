# Add action items to a meeting

## Summary
Organizers record action items against a meeting. Every new item has exactly one owner from the people on record and a due date (past allowed), and starts open.

## Data semantics
An action item always has exactly one owner on record; an item without an owner never exists, even after a failed save.

## Stories
- S1-create-action-item: create an item via the API with validated owner/due date/status, atomically.
- S2-add-item-from-meeting-page: meeting-page form with owner dropdown, field-level errors, item shown in list.

## Out of scope
- Free-text owners; multiple owners per item.

## Open questions
- Should a due date be date-only or date+time? Recommended: date-only.
- Is a status other than open allowed on create? Recommended: only open is accepted on create; other valid statuses rejected as well? Recommended default: accept omitted status (defaults open), reject invalid values.
- S2: Should the owner dropdown list departed (no longer current) people? Recommended: no, only current people on record, matching S1's owner validation.
- S2: Should the form keep entered values after a field error or failed save? Recommended: yes, keep them so the organizer can correct and resubmit.
