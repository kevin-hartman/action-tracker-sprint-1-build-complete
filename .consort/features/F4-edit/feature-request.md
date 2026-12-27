# Edit an action item and reassign its owner

## Why

Plans change after a meeting. People hand work over, and details need
correcting (job 5).

## What I want to see

- From the meeting page I can edit an item's details and reassign it to a
  different owner, using the same owner dropdown as when adding an item.
- My changes are still there after I reload the page.
- An owner or due date I enter has to be valid. If it isn't, the edit is
  rejected with a message next to the field.
- If a save fails, I see a clear error and nothing is half-saved.

## Open question

When I edit an imported item that has no owner or no due date, do I have to
supply both? The proposal is that editing doesn't force an owner or due date
onto an imported row, but anything I do enter must be valid. I'll confirm this
at the spec gate.
