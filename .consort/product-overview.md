# action-tracker — who owns what after each meeting

## What action-tracker is

action-tracker is a small meeting action tracker. Team members record the action
items that come out of a meeting; each action has an owner, a due date and a
status (open, in progress or done). It is a local demo app with fictional data
and no login.

## Who uses it

- **Team members** — record the actions from a meeting, keep their status
  current, and edit or reassign them.
- **Team leads** — open a meeting and see at a glance who owns what.

## The jobs action-tracker exists to do

1. Record the action items from a meeting.
2. Assign each new item exactly one owner and a due date.
3. Change an item's status between open, in progress and done, in any direction.
4. See who owns what after each meeting.
5. Edit an item, including reassigning it to a different owner.

## The ownership rule

Every **new** action is created with exactly one owner and a due date; an action
without either is rejected. The imported history is imperfect on purpose: some
older actions have no owner (shown as **Unassigned**) and some have no due date.
Those rows stay as they are until a feature deliberately changes them.

## Imported history

The app ships with a fictional history of meetings, people and action items,
shaped like a real team's history, present from the start and carried by every
database branch. Features are tested against this data, not hand-made fixtures.
It includes:

- older actions with no owner and no due date;
- open actions with no due date;
- meetings holding both owned and unassigned actions;
- actions still owned by people who have since left (the owner points at a
  person who no longer exists);
- open actions owned by people who have left, due on each of the next 30 days
  counted from when the history is loaded, so on any day in that window some are
  due today or tomorrow.

## Feature roadmap (standing product intent)

Sprint numbers are fixed by this roadmap; use exactly these ids.

### Sprint 1

1. **F1-meetings** — Create a meeting (title and date only), list meetings, and
   open one to see its actions.
2. **F2-action-items** — Add action items to a meeting: exactly one owner picked
   from a dropdown of the people on record (not free text), and a required,
   valid due date (past dates allowed, so items can be logged after the fact).
3. **F3-status** — Change an item's status between open, in progress and done,
   in any direction, at any time.
4. **F4-edit** — Edit an item and reassign its owner.

### Sprint 2

5. **F5-priority** — Every action gets a required priority (low, medium or
   high), defaulting to medium.
   - Backfill: an action is high if it is open, has an owner on record (even one
     who has left), and is due today or tomorrow; everything else is medium.
   - Rule held by the data itself: an action cannot be high without an owner.
   - Show priority and let the user change it; high on an unassigned action is
     rejected with a clear message, and high is not offered for unassigned
     actions.
   - Proof: an old action with no owner and no due date shows as medium; the
     backfill marks exactly the expected rows high; high on an unassigned action
     is rejected both through the app's interface and directly in the data.
   - Needs a schema change.
6. **F6-overdue** — An **Overdue** checkbox on the meeting page: when checked,
   show only actions due before today that are not done. An action with no due
   date is never overdue. No schema change.
   - Proof: an open action with no due date does not appear under Overdue; a
     genuinely overdue open action does; a done action does not.
7. **F7-owner-cleanup** — One change, in this order: clear the owner on any
   action whose owner no longer exists; index the owner; enforce that an owner
   must be a real person. Actions with no owner stay valid. A **Filter by owner**
   control on the meeting page: All owners, each person, and Unassigned.
   - Proof: filtering a meeting to Unassigned shows only actions with no owner;
     actions whose owner had left show as Unassigned after the change; the index
     exists; an owner who does not exist is rejected.
   - Needs a schema change.

## How the product grows

It stays small: a few dozen meetings, a few hundred items, a handful of people,
one user at a time on a local machine. No growth is planned beyond that. Each
sprint lands as working software the Product Owner reviews, and that review
folds into the next plan.

## What you see after each sprint

- A working app I can open in the browser and click through, with the fictional
  history already loaded.
- Passing tests, including a test that covers "each new action has exactly one
  owner".
- A short summary of what changed and which gates I approved.

## Explicitly out of scope (for good, not deferred)

- Deleting action items.
- A per-person view across meetings.
- Login, accounts, or multi-user use.
