import { test, expect } from "./consort-fixtures";
import { openNewMeeting, isActionPost } from "./add-action-support";

async function submitNoOwner(page: import("@playwright/test").Page) {
  const title = `act-${crypto.randomUUID()}`;
  await openNewMeeting(page);
  await page.getByTestId("action-title-input").fill(title);
  await page.getByTestId("action-due-input").fill("2026-06-30");
  const [resp] = await Promise.all([page.waitForResponse(isActionPost), page.getByTestId("add-action-submit").click()]);
  expect(resp.status()).toBe(422);
  return title;
}

test("missing owner shows action-owner-error and no row @T71", async ({ page }) => {
  const title = await submitNoOwner(page);
  await expect(page.getByTestId("action-owner-error")).toBeVisible();
  await expect(page.getByTestId("action-owner-select")).toHaveAttribute("aria-describedby", "action-owner-error");
  await expect(page.getByTestId("action-row").filter({ hasText: title })).toHaveCount(0);
});

test("missing owner item is not listed after reload @T72", async ({ page }) => {
  const title = await submitNoOwner(page);
  await expect(page.getByTestId("action-owner-error")).toBeVisible();
  await page.reload();
  await expect(page.getByTestId("meeting-heading")).toBeVisible();
  await expect(page.getByTestId("action-row").filter({ hasText: title })).toHaveCount(0);
});
