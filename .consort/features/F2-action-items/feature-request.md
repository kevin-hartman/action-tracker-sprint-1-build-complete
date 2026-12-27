# Add action items to a meeting, each with one owner and a due date

## Why

Recording what came out of a meeting, and who owns it, is the core job (jobs 1
and 2). The ownership rule is non-negotiable: every new action has exactly one
owner and a due date.

## What I want to see

- From the meeting page I can add an action item. I pick its owner from a
  dropdown of the people on record (not free text) and enter a due date. Past
  dates are allowed so I can log items after the fact.
- A new item starts as open and shows up in the meeting's list.
- If the owner or due date is missing or invalid, the item is not saved, and I
  see a message next to the field that caused it.
- The API rejects a new item with no owner, an owner who isn't on record, no
  due date or an invalid due date, or an invalid status, even when the request
  doesn't come through the UI.
- A failed save never leaves an item without an owner. I see a clear error and
  nothing is half-saved.
- A test proves that each new action has exactly one owner.
