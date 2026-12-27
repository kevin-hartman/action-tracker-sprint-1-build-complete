import { test, expect } from "./consort-fixtures";
import { openMeetingWithAction, openEditor, people } from "./edit-action-support";

test("edit button opens the form in place of the row, title pre-filled @T5", async ({ page }) => {
  const title = await openMeetingWithAction(page);
  await openEditor(page, title);
  await expect(page.getByTestId("edit-title-input")).toHaveValue(title);
});

test("edit form pre-selects the saved owner, due date and status @T6", async ({ page }) => {
  const title = await openMeetingWithAction(page);
  const [p] = await people(page);
  await openEditor(page, title);
  const owner = page.getByTestId("edit-owner-select");
  await expect(owner.locator("option:checked")).toHaveText(p.name);
  await expect(page.getByTestId("edit-due-input")).toHaveValue("2026-06-30");
  await expect(page.getByTestId("edit-status-select")).toHaveValue("open");
});
