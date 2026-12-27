# F3-status DB design
No new migration: S1-set-status-api only updates `action_items.status`, which F2 already created (inherited table, FK, `ck_action_items_status` CHECK).
- PI1-status-update-atomic: the repository runs a single transactional `UPDATE action_items SET status=:s WHERE id=:id`, so only `status` changes. The inherited CHECK rejects invalid values at the DB layer, and any rejection or failed commit rolls back. owner_id/due_date/title/meeting_id (NULLs included) stay untouched.
- Access patterns: none declared. The update by id is served by the primary key.
