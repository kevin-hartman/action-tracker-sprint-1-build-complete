import { test, expect } from "./consort-fixtures";
import { openMeetingWithAction, openEditor, people } from "./edit-action-support";

test("edit-owner-select is pre-selected to the item's current owner @T34", async ({ page }) => {
  const title = await openMeetingWithAction(page);
  const [p] = await people(page);
  await openEditor(page, title);
  await expect(page.getByTestId("edit-owner-select").locator("option:checked")).toHaveText(p.name);
});

test("edit-owner-select offers the same people as action-owner-select @T35", async ({ page }) => {
  const title = await openMeetingWithAction(page);
  const add = (await page.getByTestId("action-owner-select").locator("option").allTextContents())
    .map((t) => t.trim())
    .filter((t) => !/choose owner/i.test(t))
    .sort();
  await openEditor(page, title);
  const edit = (await page.getByTestId("edit-owner-select").locator("option").allTextContents())
    .map((t) => t.trim())
    .filter((t) => !/^unassigned$/i.test(t))
    .sort();
  expect(edit).toEqual(add);
});
