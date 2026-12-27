import { expect } from "./consort-fixtures";
import type { Page } from "@playwright/test";
import { addAction, rowOf } from "./set-status-support";
import { openNewMeeting, people } from "./add-action-support";

export { rowOf };

export async function openMeetingWithAction(page: Page) {
  const title = `act-${crypto.randomUUID()}`;
  await openNewMeeting(page);
  await addAction(page, title);
  return title;
}

export async function openEditor(page: Page, title: string) {
  await rowOf(page, title).getByTestId("edit-action-button").click();
  await expect(page.getByTestId("edit-action-form")).toBeVisible();
}

export const isPut = (r: import("@playwright/test").Response) =>
  /^\/api\/actions\/[^/]+$/.test(new URL(r.url()).pathname) && r.request().method() === "PUT";

export { people };
