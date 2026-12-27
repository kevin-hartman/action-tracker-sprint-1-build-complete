# F1-meetings — Architecture

Layering (project convention, first feature): React SPA (`client/`: api -> hooks -> components -> pages) calls the FastAPI JSON boundary `app/routes/` -> `app/services/` (validation + transaction) -> `app/repositories/` (sole session user; `session.py` is the session door) -> `app/models/` package (`meeting.py`). `app/database.py` is infrastructure only. Boundary `renders_via: react`.

S1-create-meeting: AC1–AC3 are `E2E` (form submit -> real POST /api/meetings -> client renders server outcome / field error). AC4 is `E2E` (client-visible `form-error` + `toast-error`, inputs retained) with `e2e_exempt`: DB failure cannot be induced against the shared deployed app without mocking, so the client rendering is covered by component tests and the atomic-save + error-envelope rule by API-level backend tests (T22-T25).

## Architectural Concerns Mapping

| Concern | Owner layer | Module | Notes |
|---|---|---|---|
| Input validation (title, date) | Service (single validator) | `app/services/meeting_validation.py` | R1/R5: one place, not in routes; DB CHECK/NOT NULL as backstop |
| HTTP mapping / error envelope | Boundary | `app/routes/meetings.py` | 422 `{errors:{field:msg}}`, 5xx `{error}` |
| Transactions | Service | `app/services/meeting_service.py` | commit/rollback per save (R11) |
| Persistence | Repository | `app/repositories/meeting_repository.py` | only layer touching Session |
| Config / secrets | Infrastructure | `.env` + `app/database.py` | R8 |
| Logging / health | Boundary (app setup) | `app/main.py` | console logging, `/api/health` (R9) |
| AuthN/AuthZ/audit | N/A | — | Out of bounds |
| Client field errors | Client components | `client/src/components/CreateMeetingForm.tsx` | renders server `errors` next to fields |

## Pattern proposals

- `MeetingService.create(title, date)` validates via the shared validator, then calls `MeetingRepository.add` inside one transaction; raises `ValidationError` (-> 422) or `SaveFailedError` (-> 503).
- Domain model per aggregate in `app/models/` (`meeting.py`); repository depends on models only.
- Client: `api/meetings.ts` (fetch + envelope parse), `hooks/useCreateMeeting.ts`, `components/CreateMeetingForm.tsx`, `pages/MeetingsPage.tsx`.

## Risks

- AC4 DB-failure testing needs a backend seam (e.g. a failing commit on the real-branch session) — must not become a mocked DB.
- History-load migration ownership (OD2) must be settled before S2 so imported rows are not lost by later migrations.
- `date` parsing: reject impossible dates (2026-02-30) server-side; the native date input alone is not trusted.

## Decisions

- OD1 departed-owner display: recommend "Unassigned" (matches IA legacy-row rule); PO decides at spec gate.
- OD2 history load: recommend S2 creates the meetings history load; S3 creates people/action_items + their history.
- Title blank = whitespace-only rejected (API + DB CHECK).

## Test strategy

Real integration tests against the paired Lakebase branch (pytest-bdd, Alembic upgrade head first, FK-aware targeted DELETE cleanup); no mocks/in-memory DB. AC4 server half (T22-T25) + PI1–PI5 + NFR1/NFR11 via backend pytest-bdd/fitness tests, AC4 client rendering via component tests (e2e-exempt); AC1–AC3 via Playwright e2e against the live API plus component tests.

## Sign-off

Recommendation: proceed. — architect-reviewer

## S2-list-meetings addendum

- **Layers:** AC1 + AC2 are `E2E` (MeetingsPage -> GET `EP2-list-meetings` bare list -> routes -> meeting service `list_meetings` -> meeting repository -> `app/models/meeting.py`). AC2 is e2e-exempt (DB-unreachable cannot be induced in the shared deployed app): component test for `error-banner` + API test for EP2's 503 `{error}`.
- **Decisions:** OD2 resolved — S2 owns an Alembic data migration loading the imported meetings history (NFR2/R2); S3 owns people/action_items. AP1-meetings-by-date (sort by meeting_date desc, id desc) handed to the DBA; recommend no index at a few dozen rows.
- **NFRs:** NFR12 (R11, list failure -> clear error, no partial list); NFR6 extended to GET.
- **Risks:** the history data migration must be idempotent-safe across forked branches and never rewritten later (R2).
- **Test strategy:** AC1 verified by Playwright against the deployed app on the paired branch + pytest-bdd GET test after `upgrade head`; AC2 by API test + component test. No mocked DB.
- **Sign-off:** proceed — architect-reviewer.

## S3-open-meeting addendum

- **Layers:** all ACs `E2E` (MeetingDetailPage `/meetings/:id` -> client/api GET `EP3-get-meeting` -> `app/routes/meetings.py` -> meeting service `get_meeting` -> meeting repository + action repository (LEFT JOIN people) -> `app/models/meeting.py`, `action_item.py`, `person.py`). New models: `app/models/person.py`, `app/models/action_item.py`; new repo `app/repositories/action_repository.py`.
- **Owner resolution (OD1 resolved):** the service maps a null owner_id or an owner_id with no people row (departed) to `owner_name: null`; the client renders null as "Unassigned" and null due_date as "No due date" (presentation in `client/src/components/ActionTable.tsx`).
- **Schema:** S3 creates `people` + `action_items` (PI6–PI10); `owner_id` nullable, no FK, no index (NFR3/R3); `due_date` nullable. A follow-on data migration loads the people/action history (NFR14/R2). AP2-actions-by-meeting handed to the DBA.
- **e2e-exempt:** AC1–AC4 (no create path for action_items in F1 — covered by component tests on supplied rows + pytest-bdd GET EP3 tests against migrated history); AC6 (DB-unreachable not inducible). AC5 is a real Playwright e2e: create a meeting via EP1, open it, assert `actions-empty`.
- **Risks:** history ids must stay stable across forked branches; a departed person must be absent from `people` (not soft-flagged) for the resolution rule to hold — revisit if F7 adds a departed flag.
- **Test strategy:** pytest-bdd on the paired branch after `upgrade head` (EP3 shapes, Unassigned/No due date data, 404, 503), PI6–PI10 constraint tests, NFR3 schema fitness; no mocked DB.
- **Sign-off:** proceed — architect-reviewer.
