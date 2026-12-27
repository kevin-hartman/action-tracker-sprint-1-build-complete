import { test, expect } from "./consort-fixtures";
import { openMeetingWithAction, openEditor, rowOf } from "./edit-action-support";

test("impossible due date shows edit-due-error and the row is unchanged after reload @T58", async ({ page }) => {
  const title = await openMeetingWithAction(page);
  const row = rowOf(page, title);
  const originalDue = (await row.getByTestId("action-due").textContent()) ?? "";
  await openEditor(page, title);
  const due = page.getByTestId("edit-due-input");
  await due.click();
  await page.keyboard.type("02302026");
  await page.getByTestId("edit-action-save").click();
  await expect(page.getByTestId("edit-due-error")).toBeVisible();
  await expect(due).toHaveAttribute("aria-describedby", "edit-due-error");
  await page.reload();
  await expect(rowOf(page, title).getByTestId("action-title")).toHaveText(title);
  await expect(rowOf(page, title).getByTestId("action-due")).toHaveText(originalDue);
});
