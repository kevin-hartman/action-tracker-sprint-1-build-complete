import { test, expect } from "./consort-fixtures";
import { openMeetingWithAction, openEditor, rowOf, isPut, people } from "./edit-action-support";

test("a failed server save shows errors and leaves every field unchanged after reload @T65", async ({ page }) => {
  const title = await openMeetingWithAction(page);
  const row = rowOf(page, title);
  const orig = {
    owner: (await row.getByTestId("action-owner").textContent()) ?? "",
    due: (await row.getByTestId("action-due").textContent()) ?? "",
    status: (await row.getByTestId("action-status").textContent()) ?? "",
  };
  const list = await people(page);
  const other = list.find((p) => p.name !== orig.owner) ?? list[list.length - 1];
  await openEditor(page, title);
  // A NUL byte is rejected by Postgres at UPDATE time, so the REAL server save fails.
  const bad = `edited-${crypto.randomUUID()}\u0000`;
  await page.getByTestId("edit-title-input").fill(bad);
  await page.getByTestId("edit-owner-select").selectOption({ label: other.name });
  const [resp] = await Promise.all([page.waitForResponse(isPut), page.getByTestId("edit-action-save").click()]);
  expect(resp.status()).toBeGreaterThanOrEqual(500);
  await expect(page.getByTestId("form-error")).toBeVisible();
  await expect(page.getByTestId("toast-error")).toBeVisible();
  await expect(page.getByTestId("edit-title-input")).toHaveValue(bad);
  await expect(page.getByTestId("edit-owner-select").locator("option:checked")).toHaveText(other.name);
  await page.reload();
  const after = rowOf(page, title);
  await expect(after.getByTestId("action-title")).toHaveText(title);
  await expect(after.getByTestId("action-owner")).toHaveText(orig.owner);
  await expect(after.getByTestId("action-due")).toHaveText(orig.due);
  await expect(after.getByTestId("action-status")).toHaveText(orig.status);
});
