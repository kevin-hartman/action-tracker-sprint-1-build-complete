import { test, expect } from "./consort-fixtures";
import { openMeetingWithAction, openEditor, rowOf, isPut, people } from "./edit-action-support";

async function editAndSave(page: import("@playwright/test").Page, title: string) {
  const newTitle = `edited-${crypto.randomUUID()}`;
  const list = await people(page);
  const other = list[list.length - 1];
  await openEditor(page, title);
  await page.getByTestId("edit-title-input").fill(newTitle);
  await page.getByTestId("edit-owner-select").selectOption({ label: other.name });
  await page.getByTestId("edit-due-input").fill("2026-12-01");
  await page.getByTestId("edit-status-select").selectOption("in progress");
  const [resp] = await Promise.all([page.waitForResponse(isPut), page.getByTestId("edit-action-save").click()]);
  expect(resp.status()).toBe(200);
  await expect(page.getByTestId("toast-success")).toBeVisible();
  return { newTitle, ownerName: other.name };
}

async function expectChanged(page: import("@playwright/test").Page, t: { newTitle: string; ownerName: string }) {
  const row = rowOf(page, t.newTitle);
  await expect(row.getByTestId("action-title")).toHaveText(t.newTitle);
  await expect(row.getByTestId("action-owner")).toHaveText(t.ownerName);
  await expect(row.getByTestId("action-due")).toHaveText("2026-12-01");
  await expect(row.getByTestId("action-status")).toHaveText("in progress");
}

test("saving an edit shows the changed details immediately @T17", async ({ page }) => {
  const title = await openMeetingWithAction(page);
  await expectChanged(page, await editAndSave(page, title));
});

test("saved edit persists after reload @T18", async ({ page }) => {
  const title = await openMeetingWithAction(page);
  const t = await editAndSave(page, title);
  await page.reload();
  await expectChanged(page, t);
});
