# F4-edit – Architecture

Layout inherited from F1-meetings: boundary `app/routes/` (React SPA, JSON only) -> service `app/services/` -> repository `app/repositories/` -> models `app/models/` -> infrastructure `app/database.py`. service_backed: true; no migration (inherited `action_items`).

S1 adds `PUT /api/actions/{action_id}` (EP1-edit-action) in `app/routes/actions.py` -> `ActionService.edit` (`app/services/action_service.py`, reusing F2's validators + F3's status set) -> `action_repository.update`. Client: `client/src/api` edit call, `useEditAction` hook, inline `EditActionForm` component in `MeetingPage`.

## Architectural Concerns Mapping

| Concern | Owner layer | Module |
|---|---|---|
| Input validation (title/owner/due/status) | Service (single source), boundary maps to 422 | app/services/action_service.py |
| Transactions / atomic save | Service commits via repository session | app/services, app/repositories/session.py |
| Persistence | Repository only | app/repositories/action_repository.py |
| Error -> HTTP mapping | Boundary | app/routes/actions.py |
| Logging / health | Cross-cutting, inherited | app/main.py |
| Config | Env (.env) | app/database.py |
| Auth/audit | Out of bounds (V1) | – |
| UI rendering / field errors | Client components | client/src/components |

## Pattern proposals

- SRP: `ActionService.edit` owns edit rules; route only parses + maps errors.
- OCP: reuse existing validators rather than duplicating them per endpoint.
- Separate PUT edit endpoint keeps F3's PATCH contract closed to modification.

## Risks

- OD3: departed owners are absent from the current-people dropdown; pre-filling could silently clear a historical owner_id on save (R2). Deferred to S2-reassign-owner.
- Full-replace PUT means the client must send every field; the form is pre-filled so this holds.

## Decisions

- OD1: edit does not force owner/due onto imported rows (recommend accept).
- OD2: new PUT endpoint, F3 PATCH untouched (recommend accept).
- OD3: resolved by S2-reassign-owner — a departed owner is kept as an extra pre-selected option and an unchanged departed owner_id is accepted on save (history preserved, R2); reassigning TO a departed/unknown person is 422 (S3). Recommendation: accept.
- S2-reassign-owner: reuses PUT /api/actions/{id} (EP1) and the inherited people API; AC1/AC2 E2E (edit-owner-select, Playwright on the paired branch), AC3 API (pytest-bdd on an imported null-owner row). No new endpoint, table, invariant or access pattern; NFR12 guards owner-only change.

## Test strategy

Real integration tests on the paired Lakebase branch with imported history (no mocks): pytest-bdd for AC3 (API) and PI1/NFR fitness; Playwright e2e against the live API for AC1 and AC2.

## Sign-off

Proceed – architect-reviewer.
