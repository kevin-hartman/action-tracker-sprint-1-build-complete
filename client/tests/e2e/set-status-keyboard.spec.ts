import { test, expect } from "./consort-fixtures";
import { addAction, rowOf, isPatch, openNewMeeting } from "./set-status-support";

test("keyboard-only status change to in progress persists @T31", async ({ page }) => {
  const title = `act-${crypto.randomUUID()}`;
  await openNewMeeting(page);
  await addAction(page, title);
  const sel = page.getByRole("combobox", { name: `Status for ${title}`, exact: true });
  await sel.focus();
  await expect(sel).toBeFocused();
  const [resp] = await Promise.all([page.waitForResponse(isPatch), page.keyboard.press("ArrowDown")]);
  expect(resp.status()).toBe(200);
  await expect(rowOf(page, title).getByTestId("action-status")).toHaveText("in progress");
  await page.reload();
  await expect(rowOf(page, title).getByTestId("action-status")).toHaveText("in progress");
});
