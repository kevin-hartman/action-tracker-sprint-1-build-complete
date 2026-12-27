# F3-status — Architecture

Layering inherited from F1-meetings: `app/routes/` (boundary, React SPA via JSON) → `app/services/` → `app/repositories/` → `app/models/` → `app/database.py`. Service-backed: a new write operation (status UPDATE) over the inherited `action_items` table; no migration.

S1 (all ACs `API`): new `app/routes/actions.py` `PATCH /api/actions/{action_id}` (EP1-set-action-status) → `ActionService.set_status` (single-sourced allowed set `open`/`in progress`/`done`, any direction) → `app/repositories/action_repository.py` `update_status` (UPDATE status only, one transaction). Inherited DB CHECK `ck_action_items_status` is the backstop.

## Architectural Concerns Mapping

| Concern | Owner layer | Module | Notes |
|---|---|---|---|
| Input validation (status values) | Service (called from boundary) | app/services/action_service.py | One allowed-values set; 422 errors.status names values (R1) |
| Error mapping (422/404/503) | Boundary | app/routes/actions.py | Uses existing validation-response helper pattern |
| Transactions | Service/Repository via request session | app/repositories/session.py | One UPDATE per request; rollback on failure (R11, PI1) |
| Data access | Repository | app/repositories/action_repository.py | Only layer touching ORM |
| DB integrity | DB | inherited ck_action_items_status | Backstop for invalid values |
| AuthN/AuthZ/audit | N/A | — | Out of bounds per nfrs.md |
| Logging/health | Infrastructure | app/main.py | Inherited (R9) |
| Config | Infrastructure | .env / app/database.py | Inherited (R8) |

## Pattern proposals

- Single-responsibility `set_status` on ActionService; repository `update_status(id, status)` that writes only the status column (open/closed: never touches owner/due).
- Allowed-status constant shared by create (F2) and update, so validation lives in one place (R5).

## Risks

- F4 edit may add another write path on the same resource; keep status validation in ActionService to avoid divergence.
- Partial-update semantics: the route must ignore non-status fields, or AC3 could regress via a full-object update.

## Decisions

- OD1: dedicated `PATCH /api/actions/{id}` `{status}` — recommended, resolved.
- OD2: read-back through inherited `GET /api/meetings/{id}` + PATCH 200 body — recommended, resolved; no new GET endpoint.
- No DB change: the existing CHECK already constrains status; no new access pattern (PK lookup).

## Test strategy

Real integration tests (pytest-bdd, `tests/step_defs/`, `tests/conftest.py`) against the paired Lakebase branch with imported history, Alembic at head, FK-aware targeted cleanup; no mocks/in-memory DB. AC1, AC2, AC3 and PI1-status-update-atomic verified through this suite; fitness tests for NFR1, NFR2, NFR6, NFR11.

S2-set-status-ui (all E2E, React SPA, no server change): AC1–AC3 verified by Playwright against the live app + paired branch, each test seeding its own action through the UI (native `status-select`, keyboard path for AC2, `action-status` text badge for AC3). AC4 (save failure) is e2e-exempt — a real save failure cannot be induced on the shared deployment without mocking the PATCH (forbidden); it is covered by client component tests (revert + `toast-error`) plus S1's real-branch failed-commit API test (NFR11). No new access pattern or persistence invariant.

## Sign-off

Proceed — architect-reviewer.
