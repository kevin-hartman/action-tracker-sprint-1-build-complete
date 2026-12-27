# F1-meetings — Create, list and open meetings

## Summary
Meetings are the frame every action belongs to. Users can create a meeting (title + date), browse the meeting list including imported history, and open a meeting to see its actions with owner, due date and status as text.

## Stories
- S1-create-meeting — create a meeting with a title and date; invalid input or failed saves are rejected clearly with nothing half-saved.
- S2-list-meetings — list meetings, including imported history.
- S3-open-meeting — open a meeting and see its actions (Unassigned / no due date shown as text).

### S1-create-meeting
ACs: AC1 valid create succeeds (E2E round trip); AC2 missing title rejected naming the field; AC3 missing/invalid date rejected naming the field; AC4 save/DB failure shows a clear error and persists nothing.

### S2-list-meetings
ACs: AC1 the list shows every meeting (including imported history) with title and date; AC2 an unreachable database shows a clear error rather than an empty list.

### S3-open-meeting
ACs: AC1 meeting page lists actions with owner, due date, status as text; AC2 null owner shows Unassigned; AC3 null due date shows No due date; AC4 departed owner shows Unassigned (recommended); AC5 meeting with no actions shows an empty-state message; AC6 unreachable database shows a clear error.

## Data semantics
- An action with no owner, or whose owner has left, displays as Unassigned (pending PO confirmation for departed owners).
- An action with no due date displays the text No due date.

## Out of scope
- Editing or deleting meetings; creating/editing actions; authentication.

## Open questions
- Should an imported action whose owner has left show as Unassigned or as an "unknown person"? (PO will answer at the spec gate; recommended: Unassigned.)
- S1: are duplicate meetings (same title + date) allowed? Recommended: yes — no uniqueness implied by the request.
- S2: what order should the list use? Recommended: most recent date first. Pagination/search are not requested for V1 (a few hundred meetings).
