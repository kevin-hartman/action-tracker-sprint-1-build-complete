# F4-edit DB design
No schema change: S1-edit-item-details edits the inherited `action_items` table (created by F-prior migration 20261227052914). No migration for this feature.

- PI1-edit-update-atomic: realized by a single UPDATE by primary key `id` in one repository transaction (rollback on 422/commit failure); nullable `owner_id`/`due_date` store NULL for imported rows; inherited `ck_action_items_status` CHECK rejects invalid status and the transaction rolls back. `meeting_id` not in the SET list.
- Access patterns: none declared; edit lookup uses the PK.
