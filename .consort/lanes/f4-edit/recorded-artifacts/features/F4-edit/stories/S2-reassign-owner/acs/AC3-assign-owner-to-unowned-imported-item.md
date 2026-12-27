# AC3-assign-owner-to-unowned-imported-item

**Given** an imported action item with no owner, and an item whose existing owner has since departed
**When** the participant saves an edit on each: on the unowned item they pick a current person, a departed person, or an unknown person id as owner; on the departed-owner item they leave the owner unchanged, or switch it to a different departed person or an unknown id
**Then** picking a current person on the unowned item is accepted, and that owner shows after reload. Saving the departed-owner item with its owner_id unchanged is accepted, and the departed owner is preserved. Any assignment TO a departed or unknown person, on either item, is rejected with 422 and a validation error naming owner_id, and the item's stored owner is left unchanged.
