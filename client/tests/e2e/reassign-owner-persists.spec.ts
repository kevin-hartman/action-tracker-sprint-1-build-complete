import { test, expect } from "./consort-fixtures";
import { openMeetingWithAction, openEditor, rowOf, people, isPut } from "./edit-action-support";

async function reassign(page: import("@playwright/test").Page) {
  const title = await openMeetingWithAction(page);
  const all = await people(page);
  const other = all[1];
  await openEditor(page, title);
  await page.getByTestId("edit-owner-select").selectOption({ label: other.name });
  const [resp] = await Promise.all([page.waitForResponse(isPut), page.getByTestId("edit-action-save").click()]);
  expect(resp.status()).toBe(200);
  return { title, other };
}

test("reassigning shows toast-success and the new owner immediately @T38", async ({ page }) => {
  const { title, other } = await reassign(page);
  await expect(page.getByTestId("toast-success")).toBeVisible();
  await expect(rowOf(page, title).getByTestId("action-owner")).toHaveText(other.name);
});

test("the reassigned owner survives a reload @T39", async ({ page }) => {
  const { title, other } = await reassign(page);
  await expect(page.getByTestId("toast-success")).toBeVisible();
  await page.reload();
  await expect(rowOf(page, title).getByTestId("action-owner")).toHaveText(other.name);
});
