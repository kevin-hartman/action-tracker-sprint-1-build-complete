# Intake Answers

## Domain and name

- **Product name:** action-tracker
- **What it is + who uses it (1–2 sentences):** action-tracker is a small meeting action tracker. Team members record the action items that come out of a meeting, and each action has an owner, a due date and a status: open, in progress or done. Team leads and members use it to see who owns what after each meeting. It is a local demo app with fictional data and no login.

## Product overview

- **Core jobs the users need to accomplish:**
  1. Record the action items from a meeting.
  2. Assign each new item exactly one owner and a due date.
  3. Change an item's status between open, in progress and done, in any direction.
  4. See who owns what after each meeting.
  5. Edit an item, including reassigning it to a different owner.
- **First usable version vs. what comes later:** Sprint 1: create and list meetings and open one, add action items (each new item with exactly one owner and a due date), change status, see a per-meeting list, and edit an item and reassign its owner. Sprint 2: priority, an overdue filter, and owner cleanup with a real link from an action's owner to people.
- **Expected growth over the next few iterations:** Stays small: a few dozen meetings, a few hundred items, a handful of people, one user at a time on a local machine. No growth planned beyond that.
- **Explicit non-goals / out of scope:** Deleting items and a per-person view across meetings. These are out for good, not planned for later.
- **The ownership rule:** Every NEW action is created with exactly one owner and a due date, and the API rejects one without. The imported history is imperfect on purpose: some older actions have no owner (they show as Unassigned) and some have no due date. Those rows stay as they are until a feature deliberately changes them.
- **Imported history (fictional, shaped like a real team's history):** The database carries a history of meetings, people and action items from the start, and every database branch carries it, because the features are tested against that data and not against hand-made fixtures. It must include:
  - older actions with no owner and no due date;
  - open actions with no due date;
  - meetings with both owned and unassigned actions;
  - actions still owned by people who have since left: the action's owner id points at a person record that no longer exists;
  - open actions owned by people who have left, due on each of the next 30 days counted from when the history is loaded (so on any day in that window, some are due today or tomorrow).
- **Feature roadmap (use exactly these ids):**

  ### F1-meetings
  Create a meeting (title and date only), list meetings, open one to see its actions. Sprint 1.

  ### F2-action-items
  Add action items to a meeting: exactly one owner picked from a dropdown of the people in the data, and a required, valid due date (past dates allowed). Sprint 1.

  ### F3-status
  Change an item's status between open, in progress and done, in any direction. Sprint 1.

  ### F4-edit
  Edit an item and reassign its owner. Sprint 1.

  ### F5-priority
  Every action gets a priority: low, medium or high, required, defaulting to medium. Backfill: an action is high if it is open, has an owner on record (even one who has left), and is due today or tomorrow. Rule in the database: an action cannot be high without an owner. API and UI: show priority and let the user change it; reject high on an unassigned action with a clear message, and do not offer high for unassigned actions in the UI. Tests: an old action with no owner and no due date shows as medium; the backfill marks exactly the expected rows as high; high on an unassigned action is rejected, through the API and directly in the database. Needs a database migration. Sprint 2.

  ### F6-overdue
  An Overdue checkbox on the meeting page: when checked, show only actions due before today that are not done. An action with no due date is never overdue. No schema change; it uses the existing due date and status. Tests: an open action with no due date does not appear under Overdue; a genuinely overdue open action does; a done action does not. Sprint 2.

  ### F7-owner-cleanup
  One migration, in this order: clear the owner on any action whose owner no longer exists in people; add an index on the owner column; add a validated foreign key from the owner column to people. Actions with no owner stay valid. A Filter by owner control on the meeting page: All owners, each person, and Unassigned. Tests: filtering a meeting to Unassigned shows only actions with no owner; actions whose owner has left show as Unassigned after the migration; the index exists, and the foreign key rejects an owner who does not exist. Needs a database migration. Sprint 2.

- **What you want to see after each sprint (delivery expectations):** A working app I can open in the browser and click through, with the fictional history already loaded, plus passing tests. The rule "each new action has exactly one owner" must be covered by a test. At the end of each sprint, a short summary of what changed and which gates I approved.

## Non-functional requirements

- **Performance (latency / throughput targets):** Pages and actions feel instant, under about half a second, for a single local user with a few hundred items. No throughput or load target.
- **Scalability (data + concurrency growth):** No requirement beyond a few dozen meetings, a few hundred items and one local user at a time. It does not need to handle 10 times that size.
- **Security (authn/authz, data sensitivity, audit):** No authentication or authorization, no sensitive data, no audit trail. Required: input validation. Every new action item must have exactly one owner, a due date and a valid status (open, in progress or done), and the API must reject anything else. Database credentials stay out of the code, in .env, as the scaffold already does.
- **Data (schema starting point):** Until a feature changes it, the owner column on action items has no index and no foreign key: the imported history holds owner ids of people who have left. The imported history is loaded by a database migration, so it lands in production and staging and every branch forked from them.
- **Observability (what must be logged / measurable):** The server logs each request and any errors to the console, and exposes a simple health-check endpoint. No metrics, no tracing, no structured logging.
- **Operability (deploy, config, runbook expectations):** Runs locally with one command (./scripts/run-dev.sh). Config only in .env. The fictional history loads automatically. A short README explains how to run it.
- **Resilience (failure modes that must degrade gracefully):** If the database is unreachable or a save fails, the UI shows a clear error message and nothing is lost or half-saved. A failed save must never leave a new action item without an owner. No retries, no offline mode.
- **Anything the architect should explicitly NOT pursue:** No microservices, message queues, caching layer, or any extra services beyond the app and the Lakebase database. Keep the stack simple: Python backend and React client as scaffolded. The choice of database access library (ORM or plain SQL) is left to the architect.

## Design brief (UI track only)

- **Reference site 1 — URL + what to take from it:** Linear (https://linear.app): the whole look, including layout, dense lists, colors, typography, spacing and status indicators. Status is still always shown with its text label.
- **Reference site 2 — URL + what to take from it:** None.
- **Reference site 3 — URL + what to take from it:** None.
- **Brand constraints (colors, logo, typography, app icon):** None. No brand colors, logo or fonts. The UX Designer derives the look from Linear. The app title is plain text, no logo.
- **Interaction / accessibility constraints:** Desktop browser only, no mobile. Everything works with the keyboard. Text and status labels meet WCAG AA contrast. Status is shown by its text label, not by color alone.

## Clarifications (sprint-1 backlog gate)

- **Status direction:** Any direction. Any status can be set at any time, including moving back.
- **Owner:** Picked from a dropdown of the people in the data, not free text. An imported action with no owner shows as Unassigned.
- **Meeting fields:** Title and date only.
- **Due date:** Required on a new item and must be a valid date. Past dates are allowed, so items can be logged after the fact. Imported history can have none.
