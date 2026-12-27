# action-tracker Information Architecture

## Screens
1. **Meetings list** (`/`, F1) – all meetings, newest first, plus Create meeting form (title, date).
   Seams: `meeting-list`, `meeting-row`, `meeting-link`, `meetings-empty`, `create-meeting-form`, `meeting-title-input`, `meeting-date-input`, `meeting-title-error`, `meeting-date-error`, `create-meeting-submit`, `form-error`, `toast-success`, `toast-error`, `error-banner`.
2. **Meeting detail** (`/meetings/:id`, F1–F7) – meeting title/date, actions table (title, owner, due, status[, priority]), Add action form.
   Seams: `meeting-heading`, `action-table`, `action-row`, `action-title`, `action-owner`, `action-due`, `action-status`, `status-select`, `actions-empty`, `add-action-form`, `action-title-input`, `action-owner-select`, `action-due-input`, `action-title-error`, `action-owner-error`, `action-due-error`, `add-action-submit`, `edit-action-button`, `back-to-meetings`, `toast-success`, `toast-error`, `error-banner`. Sprint 2: `action-priority`, `priority-select`, `priority-error`, `overdue-filter`, `owner-filter`.
3. **Edit action** (inline panel on meeting detail, F4) – edit title, owner (reassign), due date, status.
   Seams: `edit-action-form`, `edit-title-input`, `edit-owner-select`, `edit-due-input`, `edit-status-select`, `edit-action-save`, `edit-action-cancel`, `edit-title-error`, `edit-owner-error`, `edit-due-error`.

## Navigation
- Navbar: plain-text title "action-tracker" + link **Meetings** (`nav-meetings`) → `/` (route `<Route path="/">` → `MeetingsPage`).
- Meeting row link → `/meetings/:id` (`<Route path="/meetings/:id">` → `MeetingPage`); "← Meetings" (`back-to-meetings`) returns.
- Edit action is opened from `edit-action-button` in a row; no separate route.
- No delete controls; no per-person view.

## User flows
1. **Create meeting** (F1): `/` → fill title + date → submit → success toast, row appears; invalid → field error named; DB down → error, nothing listed.
2. **Open meeting** (F1): `/` → click row → detail with actions or "No actions in this meeting".
3. **Add action** (F2): detail → title, owner from dropdown, due date (past allowed) → submit → toast + row; missing owner/date → field errors.
4. **Change status** (F3): detail → row status-select → open / in progress / done in any direction → toast; failure reverts + error toast.
5. **Edit / reassign** (F4): detail → Edit → change owner/fields → Save → toast; Cancel discards.
6. **Legacy rows**: no owner shows "Unassigned", no due date shows "No due date".
7. Sprint 2: set priority (F5, high not offered for unassigned); Overdue checkbox (F6); Filter by owner: All / person / Unassigned (F7).
