import { test, expect } from "./consort-fixtures";

const isPost = (r: import("@playwright/test").Response) =>
  new URL(r.url()).pathname === "/api/meetings" && r.request().method() === "POST";

test("blank title shows meeting-title-error @T14", async ({ page }) => {
  await page.goto("/");
  await page.getByTestId("meeting-date-input").fill("2026-03-15");
  const [resp] = await Promise.all([page.waitForResponse(isPost), page.getByTestId("create-meeting-submit").click()]);
  expect(resp.status()).toBe(422);
  await expect(page.getByTestId("meeting-title-error")).toContainText(/title/i);
});

test("blank title adds no meeting-row @T15", async ({ page }) => {
  await page.goto("/");
  const rows = page.getByTestId("meeting-row");
  const before = await rows.count();
  await page.getByTestId("meeting-date-input").fill("2026-03-15");
  const [resp] = await Promise.all([page.waitForResponse(isPost), page.getByTestId("create-meeting-submit").click()]);
  expect(resp.status()).toBe(422);
  await expect(page.getByTestId("meeting-title-error")).toBeVisible();
  await expect(rows).toHaveCount(before);
});

test("missing date shows meeting-date-error @T20", async ({ page }) => {
  await page.goto("/");
  await page.getByTestId("meeting-title-input").fill(`mtg-${crypto.randomUUID()}`);
  const [resp] = await Promise.all([page.waitForResponse(isPost), page.getByTestId("create-meeting-submit").click()]);
  expect(resp.status()).toBe(422);
  await expect(page.getByTestId("meeting-date-error")).toContainText(/date/i);
});

test("missing date adds no meeting-row for the title @T21", async ({ page }) => {
  const title = `mtg-${crypto.randomUUID()}`;
  await page.goto("/");
  await page.getByTestId("meeting-title-input").fill(title);
  const [resp] = await Promise.all([page.waitForResponse(isPost), page.getByTestId("create-meeting-submit").click()]);
  expect(resp.status()).toBe(422);
  await expect(page.getByTestId("meeting-date-error")).toBeVisible();
  await expect(page.getByTestId("meeting-row").filter({ hasText: title })).toHaveCount(0);
});
