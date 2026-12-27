import { expect } from "./consort-fixtures";
import type { Page } from "@playwright/test";

export interface Person { id: string; name: string }

export async function openNewMeeting(page: Page) {
  const title = `mtg-${crypto.randomUUID()}`;
  await page.goto("/");
  await page.getByTestId("meeting-title-input").fill(title);
  await page.getByTestId("meeting-date-input").fill("2026-03-15");
  const [resp] = await Promise.all([
    page.waitForResponse((r) => new URL(r.url()).pathname === "/api/meetings" && r.request().method() === "POST"),
    page.getByTestId("create-meeting-submit").click(),
  ]);
  expect(resp.status()).toBe(201);
  await page.getByTestId("meeting-row").filter({ hasText: title }).getByTestId("meeting-link").click();
  await expect(page).toHaveURL(/\/meetings\/[^/]+$/);
}

export async function people(page: Page): Promise<Person[]> {
  const r = await page.request.get("/api/people");
  expect(r.ok()).toBe(true);
  return (await r.json()) as Person[];
}

export const isActionPost = (r: import("@playwright/test").Response) =>
  /^\/api\/meetings\/[^/]+\/actions$/.test(new URL(r.url()).pathname) && r.request().method() === "POST";
