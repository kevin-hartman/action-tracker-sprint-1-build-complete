import { test, expect } from "./consort-fixtures";
import { addAction, rowOf, setStatus, openNewMeeting } from "./set-status-support";

test("status change to done then open persists across reload @T28", async ({ page }) => {
  const title = `act-${crypto.randomUUID()}`;
  await openNewMeeting(page);
  await addAction(page, title);
  await setStatus(page, title, "done");
  await expect(rowOf(page, title).getByTestId("action-status")).toHaveText("done");
  await setStatus(page, title, "open");
  await expect(page.getByTestId("toast-success")).toBeVisible();
  await expect(rowOf(page, title).getByTestId("action-status")).toHaveText("open");
  await page.reload();
  await expect(rowOf(page, title).getByTestId("action-status")).toHaveText("open");
});
