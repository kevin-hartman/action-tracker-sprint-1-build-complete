import { test, expect } from "./consort-fixtures";
import { openNewMeeting, people, isActionPost } from "./add-action-support";

async function submitNoDue(page: import("@playwright/test").Page) {
  const title = `act-${crypto.randomUUID()}`;
  const [p] = await people(page);
  await openNewMeeting(page);
  await page.getByTestId("action-title-input").fill(title);
  await page.getByTestId("action-owner-select").selectOption({ label: p.name });
  await page.getByTestId("action-due-input").fill("");
  const [resp] = await Promise.all([page.waitForResponse(isActionPost), page.getByTestId("add-action-submit").click()]);
  expect(resp.status()).toBe(422);
  return title;
}

test("cleared due date shows action-due-error and no row @T75", async ({ page }) => {
  const title = await submitNoDue(page);
  await expect(page.getByTestId("action-due-error")).toBeVisible();
  await expect(page.getByTestId("action-due-input")).toHaveAttribute("aria-describedby", "action-due-error");
  await expect(page.getByTestId("action-row").filter({ hasText: title })).toHaveCount(0);
});

test("bad due date item is not listed after reload @T76", async ({ page }) => {
  const title = await submitNoDue(page);
  await expect(page.getByTestId("action-due-error")).toBeVisible();
  await page.reload();
  await expect(page.getByTestId("meeting-heading")).toBeVisible();
  await expect(page.getByTestId("action-row").filter({ hasText: title })).toHaveCount(0);
});
