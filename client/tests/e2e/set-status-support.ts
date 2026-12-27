import { expect } from "./consort-fixtures";
import type { Page } from "@playwright/test";
import { openNewMeeting, people, isActionPost } from "./add-action-support";

export async function addAction(page: Page, title: string) {
  const [p] = await people(page);
  await page.getByTestId("action-title-input").fill(title);
  await page.getByTestId("action-owner-select").selectOption({ label: p.name });
  await page.getByTestId("action-due-input").fill("2026-06-30");
  const [resp] = await Promise.all([page.waitForResponse(isActionPost), page.getByTestId("add-action-submit").click()]);
  expect(resp.status()).toBe(201);
  await expect(page.getByTestId("toast-success")).toBeVisible();
}

export const rowOf = (page: Page, title: string) => page.getByTestId("action-row").filter({ hasText: title });

export const isPatch = (r: import("@playwright/test").Response) =>
  /^\/api\/actions\/[^/]+$/.test(new URL(r.url()).pathname) && r.request().method() === "PATCH";

export async function setStatus(page: Page, title: string, label: string) {
  const [resp] = await Promise.all([
    page.waitForResponse(isPatch),
    page.getByRole("combobox", { name: `Status for ${title}`, exact: true }).selectOption({ label }),
  ]);
  expect(resp.status()).toBe(200);
}

export { openNewMeeting };
