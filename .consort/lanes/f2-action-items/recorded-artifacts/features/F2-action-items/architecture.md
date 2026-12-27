# F2-action-items — Architecture

Inherits F1's layout: `app/routes/` (boundary, React SPA via JSON) -> `app/services/` -> `app/repositories/` -> `app/models/` -> `app/database.py`. No new tables or migrations: F2 writes the inherited `action_items` table and reads `people`.

## Architectural Concerns Mapping

| Concern | Owner layer | Module |
|---|---|---|
| HTTP routing, JSON (de)serialization, status codes | boundary | `app/routes/action_items.py` (POST /api/meetings/{meeting_id}/actions) |
| Input validation (owner, due_date, status, title) | service | `app/services/action_item_service.py` (single validator; R1/R5) |
| Transaction boundary (owner re-check + INSERT) | service | `ActionItemService.create` opens/commits one session transaction |
| Data access (people lookup FOR SHARE, action insert) | repository | `app/repositories/action_item_repository.py`, `person_repository.py` |
| Entities | models | `app/models/action_item.py`, `app/models/person.py` (existing) |
| Error handling / clear messages | service raises typed errors; boundary maps to 422/404/409/5xx `{errors}`/`{error}` | services + routes |
| Logging | infrastructure (inherited console request/error logging) | app setup |
| Auth / audit | N/A — out of bounds (no auth, no audit trail) | — |
| Config | infrastructure (.env) | `app/database.py` |

## Pattern proposals

- `ActionItemService` (SRP: create rules) beside `MeetingService`; reuses `ValidationError(errors)` and the save-failure error type pattern from `meeting_service.py`.
- `PersonRepository.get_current_for_share(id)` — locked lookup of a current (left_at IS NULL) person; `ActionItemRepository.add(...)` — insert only. Repositories never commit; the service owns commit/rollback.
- Response view `ActionView`-style DTO with owner_name, consistent with EP3 in F1.

## Risks

- owner_id has no FK (R3), so the DB cannot reject a vanished owner; atomicity relies on the service's in-transaction FOR SHARE re-check (PI1). A DB-level rule is deferred (OD4) to avoid blocking F4 edits of legacy unowned rows.
- Test for AC6 must inject the mid-save failure (remove the person between validation and the locked re-check, or force the INSERT/commit to fail) against the real branch, not a mock DB.

## Decisions

- OD1: owner "on record" = people row with left_at IS NULL. Recommend accept.
- OD2: status optional, defaults open; only 'open' accepted on create; else 422 errors.status. Recommend accept.
- OD3: due_date is date-only ISO. Recommend accept.
- OD4 (deferred): DB-level owner constraint for new items — revisit with F7.

## Test strategy

Real integration tests (pytest-bdd + httpx TestClient) against the paired Lakebase branch with Alembic at head and the imported history present; FK-aware targeted DELETE cleanup of created action_items. AC1–AC6 all verified through the API suite; PI1 by a real-branch atomicity test tied to AC6. No mocked/stubbed/in-memory DB.

## Sign-off

Recommendation: **proceed**. — architect-reviewer

## S2-add-item-from-meeting-page addendum

- All five ACs are `E2E` (React `AddActionForm` on `/meetings/:id`, layered `api/` -> `hooks/` -> `components/`), over the real EP1 (S1) and a new read-only **EP2 `GET /api/people`** (current people, `left_at IS NULL`, ordered by name): `app/routes/people.py` -> `app/services/people_service.py` -> `app/repositories/people_repository.py`. No migration; AP1 (`people(left_at,name)`) is handed to the DBA, and a no-index decision is acceptable.
- Field errors come from EP1's 422 `errors` keys (`owner_id` -> `action-owner-error`, `due_date` -> `action-due-error`). The client does not re-implement the rules (NFR12).
- AC5 (server save failure) is `--e2e-exempt` because a DB outage can't be induced against the shared deployed app without mocking. It's covered by a component test, and the no-half-save guarantee comes from S1 AC6 / PI1.
- **Decision (OD5, for PO at Gate 2):** add EP2. Recommended because AC1 can't be satisfied without it.
- **Risk:** EP2 and S1's owner validator must share the same "current person" predicate. Keep it in the people repository so both use one query.
- **Sign-off (S2):** proceed — architect-reviewer.
