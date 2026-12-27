# F3-status

## Summary
Change an action item's status in any direction.

## Stories
- S1-set-status-api
- S2-set-status-ui

## Out of scope
Anything beyond status changes.

## Open questions
None.

## S1-set-status-api
API sets status to open / in progress / done in any direction (AC1), rejects other values with a clear message leaving the saved status unchanged (AC2), and never alters owner/due date, including on imported items lacking them (AC3).

## S2-set-status-ui
Meeting page status control: change saves in any direction (AC1), fully keyboard-operable (AC2), text labels not color alone (AC3), failed save shows an error and keeps the saved status displayed (AC4).
