import { test, expect } from "./consort-fixtures";
import { addAction, rowOf, setStatus, openNewMeeting } from "./set-status-support";

test("each status shows its visible text label @T35", async ({ page }) => {
  const id = crypto.randomUUID();
  const t = { open: `act-o-${id}`, prog: `act-p-${id}`, done: `act-d-${id}` };
  await openNewMeeting(page);
  for (const title of Object.values(t)) await addAction(page, title);
  await setStatus(page, t.prog, "in progress");
  await setStatus(page, t.done, "done");
  await expect(rowOf(page, t.open).getByTestId("action-status")).toHaveText("open");
  await expect(rowOf(page, t.prog).getByTestId("action-status")).toHaveText("in progress");
  await expect(rowOf(page, t.done).getByTestId("action-status")).toHaveText("done");
});
