# Feature proposals — Sprint 1

Scope: the next usable increment only (roadmap Sprint 1). Nothing has been delivered yet. F5–F7 (Sprint 2) are deferred to the next `/plan`, once the PO has reviewed this sprint. Ids are the ones declared in `intake/answers.md`. UI track is ON, so every candidate below is a browser increment with an E2E story. App chrome (title bar, layout) lives in the IA/design guide, not in any story.

## F1-meetings

- **Ask:** Create a meeting (title and date only), list meetings, and open one to see its actions.
- **Rationale:** Serves job 4 (see who owns what after each meeting) and is the frame every other feature sits in. It reads the imported history, including meetings that hold both owned and unassigned actions, and actions whose owner has left. Those show as **Unassigned** or as the stored owner, with no due date shown where none exists. NFRs it serves: input validation, a clear error message on a failed save, and an instant feel.
- **E2E (UI) stories:** yes. Create a meeting through a form and see it in the list, and open a meeting to see its actions with owner, due date and status as text labels.
- **Open question for PO:** How should an imported action whose owner has left be shown on the meeting page: as Unassigned, or as an "unknown person" label? The overview only says that rows with no owner show as Unassigned, and F7 later makes these rows Unassigned.
- **Priority:** 1 (foundation).

## F2-action-items

- **Ask:** Add action items to a meeting, each with exactly one owner picked from a dropdown of the people on record (not free text) and a required, valid due date (past dates allowed).
- **Rationale:** Serves jobs 1 and 2 and the ownership rule. It is the key security NFR: the API must reject a new item with no owner, no due date or an invalid status. Resilience NFR: a failed save never leaves an item without an owner. It needs the required test for "each new action has exactly one owner". New items start as open.
- **E2E (UI) stories:** yes. Add an item from the meeting page and see it listed, and see inline rejection when the owner or due date is missing or invalid. There is also an API-level rejection AC for requests that bypass the UI.
- **Priority:** 2 (depends on F1).

## F3-status

- **Ask:** Change an item's status between open, in progress and done, in any direction, at any time.
- **Rationale:** Serves job 3. Status must always be one of the three valid values (security NFR), and it is shown by its text label, not by colour alone (accessibility brief). It must also work on imported rows with no owner or no due date, without changing those fields.
- **E2E (UI) stories:** yes. Change status from the meeting page, including moving it back (done → open), using the keyboard only.
- **Priority:** 3 (depends on F2 for new items; it also works on imported history, so it could start right after F1).

## F4-edit

- **Ask:** Edit an item and reassign its owner.
- **Rationale:** Serves job 5. The edit form uses the same owner dropdown as F2.
- **E2E (UI) stories:** yes. Edit an item's fields and reassign its owner from the meeting page, and see the change after reload.
- **Open question for PO:** When someone edits an imported item that has no owner or no due date, must they now supply both? The ownership rule covers *new* actions, and the history should "stay as they are until a feature deliberately changes them". Proposed: editing does not force an owner or due date onto an imported row, but an owner or due date the user does enter must be valid.
- **Priority:** 4 (depends on F2).

## Deferred to the next plan (not proposed for this sprint)

- F5-priority, F6-overdue and F7-owner-cleanup are roadmap Sprint 2. They come back at the next `/plan` and will take in the PO's review of Sprint 1.
