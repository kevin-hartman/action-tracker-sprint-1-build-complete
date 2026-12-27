import { test, expect } from "./consort-fixtures";
import { openNewMeeting, people, isActionPost } from "./add-action-support";

async function submit(page: import("@playwright/test").Page) {
  const title = `act-${crypto.randomUUID()}`;
  const [p] = await people(page);
  await openNewMeeting(page);
  await page.getByTestId("action-title-input").fill(title);
  await page.getByTestId("action-owner-select").selectOption({ label: p.name });
  await page.getByTestId("action-due-input").fill("2020-01-15");
  const [resp] = await Promise.all([page.waitForResponse(isActionPost), page.getByTestId("add-action-submit").click()]);
  expect(resp.status()).toBe(201);
  await expect(page.getByTestId("toast-success")).toBeVisible();
  return { title, name: p.name };
}

test("submitted item shows as an open row with owner and due date @T67", async ({ page }) => {
  const { title, name } = await submit(page);
  const row = page.getByTestId("action-row").filter({ hasText: title });
  await expect(row).toHaveCount(1);
  await expect(row).toContainText(name);
  await expect(row).toContainText("2020-01-15");
  await expect(row).toContainText(/open/i);
});

test("submitted item persists across reload @T68", async ({ page }) => {
  const { title } = await submit(page);
  await page.reload();
  await expect(page.getByTestId("action-row").filter({ hasText: title })).toHaveCount(1);
});
