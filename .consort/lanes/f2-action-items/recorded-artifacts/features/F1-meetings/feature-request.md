# Create, list and open meetings

## Why

Every action belongs to a meeting, so this is the frame the rest of the sprint
sits in. It is also how a team lead sees who owns what after each meeting
(job 4). It has to work on the imported history as it is: meetings that hold
both owned and unassigned actions, actions with no due date, and actions whose
owner has since left.

## What I want to see

- I can create a meeting with just a title and a date. If either is missing or
  invalid, the save is rejected with a clear message that names the field.
- I can see a list of meetings, with the imported history already there.
- I can open a meeting and see its actions, each with its owner, due date and
  status shown as text. An action with no owner shows as **Unassigned**, and one
  with no due date says so instead of leaving the cell blank.
- If a save fails or the database can't be reached, I see a clear error and
  nothing is half-saved.
- With a few hundred items, pages feel instant.

## Open question

When an imported action is owned by someone who has left, should the meeting
page show it as Unassigned or as an "unknown person"? I'll answer this at the
spec gate.
