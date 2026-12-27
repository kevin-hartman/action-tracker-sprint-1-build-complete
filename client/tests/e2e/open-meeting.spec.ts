import { test, expect } from "./consort-fixtures";
import type { Page } from "@playwright/test";

const DATE = "2026-03-15";

async function createAndOpen(page: Page) {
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
  await page
    .getByTestId("meeting-row")
    .filter({ hasText: title })
    .getByTestId("meeting-link")
    .click();
  await expect(page).toHaveURL(/\/meetings\/[^/]+$/);
  return title;
}

test("selecting a created meeting routes to /meetings/:id showing its heading @T55", async ({ page }) => {
  const title = await createAndOpen(page);
  await expect(page.getByTestId("meeting-heading")).toHaveText(title);
});

test("opened meeting shows its date as text @T69", async ({ page }) => {
  await createAndOpen(page);
  await expect(page.getByTestId("meeting-date")).toContainText(DATE);
});

test("opened meeting without actions shows actions-empty and no action-table @T70", async ({ page }) => {
  await createAndOpen(page);
  await expect(page.getByTestId("actions-empty")).toContainText("No actions in this meeting yet");
  await expect(page.getByTestId("action-table")).toHaveCount(0);
});

test("opened empty meeting shows its heading above actions-empty @T71", async ({ page }) => {
  const title = await createAndOpen(page);
  const heading = page.getByTestId("meeting-heading");
  const empty = page.getByTestId("actions-empty");
  await expect(heading).toHaveText(title);
  await expect(empty).toBeVisible();
  const [h, e] = [await heading.boundingBox(), await empty.boundingBox()];
  expect(h!.y).toBeLessThan(e!.y);
});
