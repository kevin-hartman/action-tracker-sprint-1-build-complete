import { test, expect } from "./consort-fixtures";

const DATE = "2026-03-15";

async function create(page: import("@playwright/test").Page, title: string) {
  await page.goto("/");
  await page.getByTestId("meeting-title-input").fill(title);
  await page.getByTestId("meeting-date-input").fill(DATE);
  const [resp] = await Promise.all([
    page.waitForResponse((r) => new URL(r.url()).pathname === "/api/meetings" && r.request().method() === "POST"),
    page.getByTestId("create-meeting-submit").click(),
  ]);
  expect(resp.status()).toBe(201);
}

test("create-meeting-form submit shows toast-success @T7", async ({ page }) => {
  await create(page, `mtg-${crypto.randomUUID()}`);
  await expect(page.getByTestId("toast-success")).toBeVisible();
});

test("created meeting is listed and persists after reload @T8", async ({ page }) => {
  const title = `mtg-${crypto.randomUUID()}`;
  await create(page, title);
  await expect(page.getByTestId("toast-success")).toBeVisible();
  const row = () => page.getByTestId("meeting-row").filter({ hasText: title });
  await expect(row()).toContainText(DATE);
  await page.reload();
  await expect(row()).toHaveCount(1);
  await expect(row()).toContainText(DATE);
});
