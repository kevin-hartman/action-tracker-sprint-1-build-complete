# AC3-imported-item-edit-without-owner-or-due-date

**Given** an imported action item that has no owner and no due date
**When** the participant edits only its description and saves, leaving owner and due date blank
**Then** the edit is accepted, the new description is shown after reload, and the owner and due date stay empty
