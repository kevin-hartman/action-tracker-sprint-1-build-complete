# F2-action-items — DB design

Tables: `people` and `action_items` are inherited unchanged from F1-meetings (`app/models/person.py`, `app/models/action_item.py`); `action_items.owner_id` FK -> `people.id`, `meeting_id` FK -> `meetings.id`, `ck_action_items_status`.

## S1-create-action-item migration plan
No schema changes: the existing schema already supports the create path. `owner_id` stays nullable (F1 rows can be unassigned), so tightening it would break F1. The "exactly one owner" rule is enforced in the service layer and by PI1.

## Invariant realization
- PI1-action-create-atomic: one repository transaction does `SELECT ... FROM people WHERE id=:owner AND left_at IS NULL FOR SHARE` and then the `action_items` INSERT with a non-null owner_id. The FK `owner_id -> people.id` rejects a vanished owner. Any failure rolls back, so no row is persisted. This is verified against the real branch.

## Access patterns
None declared.

## S2-add-item-from-meeting-page

- **Schema changes:** none. S2 writes to the inherited `people` + `action_items` tables (created by prior migrations `20261227052914_create_people_action_items`); no new migration.
- **PI1-action-create-atomic:** realized transactionally, not by DDL: the repository runs `SELECT ... FROM people WHERE id = :owner AND left_at IS NULL FOR SHARE` and the `action_items` INSERT in one transaction; the `owner_id -> people.id` FK backs it physically. Any failure rolls back, so no partial/NULL-owner row persists.
- **AP1-current-people-by-name:** deliberate no-index decision. `people` is a small reference table; a seq scan + sort on `WHERE left_at IS NULL ORDER BY name` is cheaper than maintaining an index. Revisit (partial index `ON people(name) WHERE left_at IS NULL`) if the table grows large.
