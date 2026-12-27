import { test, expect } from "./consort-fixtures";

const DATE = "2026-03-15";

test("seeded meeting appears in meeting-list with title and date @T35", async ({ page, baseURL }) => {
  const title = `mtg-${crypto.randomUUID()}`;
  const seed = await page.request.post(`${baseURL}/api/meetings`, { data: { title, date: DATE } });
  expect(seed.status()).toBe(201);
  await page.goto("/");
  const row = page.getByTestId("meeting-list").getByTestId("meeting-row").filter({ hasText: title });
  await expect(row).toHaveCount(1);
  await expect(row).toContainText(title);
  await expect(row).toContainText(DATE);
});

test("meeting created via form is listed with date after reload @T36", async ({ page }) => {
  const title = `mtg-${crypto.randomUUID()}`;
  await page.goto("/");
  await page.getByTestId("meeting-title-input").fill(title);
  await page.getByTestId("meeting-date-input").fill(DATE);
  const [resp] = await Promise.all([
    page.waitForResponse((r) => new URL(r.url()).pathname === "/api/meetings" && r.request().method() === "POST"),
    page.getByTestId("create-meeting-submit").click(),
  ]);
  expect(resp.status()).toBe(201);
  await expect(page.getByTestId("toast-success")).toBeVisible();
  await page.reload();
  const row = page.getByTestId("meeting-list").getByTestId("meeting-row").filter({ hasText: title });
  await expect(row).toHaveCount(1);
  await expect(row).toContainText(DATE);
});
