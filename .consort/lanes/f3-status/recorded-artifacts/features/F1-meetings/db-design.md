# F1-meetings DB design

Table `meetings` (mirrors `app/models/meeting.py`): id uuid PK, title text NOT NULL, meeting_date date NOT NULL, created_at timestamptz NOT NULL default now().

## Migration plan
- S1-create-meeting: SC1-create-meetings (create_table), reversible (downgrade drops, upgrade recreates).
- S2-list-meetings: no schema changes (read-only).
- S3-open-meeting: SC2-create-people-action-items (create_table people + action_items) and SC3-add-action-items-meeting-index, in one reversible migration (downgrade drops action_items, then people).

## Invariant realization
- PI1: `title` NOT NULL.
- PI2: CHECK `ck_meetings_title_not_blank` (length(trim(title)) > 0).
- PI3: `meeting_date` DATE NOT NULL.
- PI4: single-INSERT transaction in the repository; rollback on failure leaves no row (no physical construct beyond the transaction).
- PI5: SC1 Alembic migration with symmetric downgrade/upgrade.
- PI6: `people.name` NOT NULL.
- PI7: `action_items.meeting_id` NOT NULL + FK -> meetings.id (ON DELETE CASCADE).
- PI8: `action_items.title` NOT NULL; owner_id/due_date nullable on purpose.
- PI9: `status` NOT NULL default 'open' + CHECK `ck_action_items_status`.
- PI10: SC2 migration with symmetric downgrade/upgrade of both tables.

## Departed owners (AC4)
`people.left_at` is set when a person leaves, and the read shows such owners as Unassigned. `owner_id` FK ON DELETE SET NULL also covers hard deletes.

## Access patterns
- AP1-meetings-by-date: deliberate no-index decision. The table holds a few dozen rows, so a sequential scan plus sort on (meeting_date desc, id desc) is trivial; no add_index change.
- AP2-actions-by-meeting: index `ix_action_items_meeting_id` (SC3). It's cheap, and it indexes the FK column for the per-meeting filter and cascade deletes. The people join uses the people PK.
