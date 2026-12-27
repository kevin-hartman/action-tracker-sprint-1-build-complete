# action-tracker — Non-functional requirements

## Required

- **R1 — New-action validation (security / data integrity).** The API validates
  every write. A new action item must have exactly one owner (an existing person),
  a valid due date (past dates allowed) and a valid status (open, in progress or
  done); anything else is rejected with a clear, field-named message. A meeting
  requires a title and a valid date. This rule is covered by a test.
- **R2 — Imported history preserved and loaded by migration (data).** The
  fictional history (meetings, people, action items, including unowned, undated
  and departed-owner rows, and the rolling next-30-days due dates) is loaded by a
  database migration so it lands in production, staging and every branch forked
  from them. Imperfect historical rows stay as they are until a feature
  deliberately changes them; no migration silently loses or rewrites them.
- **R3 — Owner column starts unconstrained (data).** Until F7 changes it, the
  owner column on action items has no index and no foreign key, so historical
  owner ids of departed people remain valid. Rules a feature adds (F5's "no high
  without an owner", F7's index + foreign key) are enforced in the database as
  well as the API.
- **R4 — Tests against the real data (testing).** Features are tested against the
  imported history on a real database branch, not against hand-made fixtures or a
  mock database.
- **R5 — Layering (architecture).** Python backend and React client as
  scaffolded. The backend keeps HTTP routing, business rules and data access in
  separate layers; validation rules live in one place and are not duplicated
  ad hoc in route handlers. The client talks to the backend only through its
  JSON API.
- **R6 — Performance.** Pages and actions feel instant — under about half a
  second — for a single local user with a few hundred items. No throughput or
  load target.
- **R7 — Scalability.** Sized for a few dozen meetings, a few hundred items, a
  handful of people and one local user at a time. No requirement to handle 10x
  that.
- **R8 — Secrets out of code (security).** Database credentials and all config
  live only in `.env`, as the scaffold already does; nothing secret is committed.
- **R9 — Observability.** The server logs each request and any error to the
  console, and exposes a simple health-check endpoint.
- **R10 — Operability.** Runs locally with one command (`./scripts/run-dev.sh`);
  config only in `.env`; the fictional history loads automatically; a short
  README explains how to run it.
- **R11 — Resilience: atomic saves, clear errors.** If the database is unreachable
  or a save fails, the UI shows a clear error message and nothing is lost or
  half-saved. Each save is atomic; a failed save never leaves a new action item
  without an owner.

## Preferences

- The choice of database access library (ORM or plain SQL) is the architect's.
- Keep the stack minimal: the app and the Lakebase database, nothing more.
- Validation messages name the offending field, shown next to it in the UI.

## Out of bounds

- No authentication, authorization or audit trail; no sensitive data.
- No microservices, message queues, caching layer, or any service beyond the app
  and the Lakebase database.
- No metrics, tracing or structured logging.
- No retries and no offline mode.
- No scaling or concurrency work beyond one local user.
- No deleting action items and no per-person view across meetings.
- Do not rename the database or change the scaffold's connection defaults; the
  app uses the database the paired branch provisions.
