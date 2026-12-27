import { test, expect } from "./consort-fixtures";
import { openMeetingWithAction, openEditor, rowOf, isPut } from "./edit-action-support";

test("owner who departed after the form loaded is rejected inline and not saved @T62", async ({ page }) => {
  const title = await openMeetingWithAction(page);
  const originalOwner = (await rowOf(page, title).getByTestId("action-owner").textContent()) ?? "";
  const ghost = { id: crypto.randomUUID(), name: `Ghost ${crypto.randomUUID()}` };
  // The form loads a people list that still includes someone the real server no longer knows as current.
  await page.route(
    (url) => new URL(url).pathname === "/api/people",
    async (route) => {
      const res = await route.fetch();
      const list = (await res.json()) as unknown[];
      await route.fulfill({ response: res, json: [...list, ghost] });
    },
  );
  await openEditor(page, title);
  await page.getByTestId("edit-owner-select").selectOption({ label: ghost.name });
  const [resp] = await Promise.all([page.waitForResponse(isPut), page.getByTestId("edit-action-save").click()]);
  expect(resp.status()).toBe(422);
  await expect(page.getByTestId("edit-owner-error")).toBeVisible();
  await expect(page.getByTestId("edit-owner-select")).toHaveAttribute("aria-describedby", "edit-owner-error");
  await expect(page.getByTestId("edit-action-form")).toBeVisible();
  await expect(page.getByTestId("edit-owner-select")).toHaveValue(ghost.id);
  await expect(page.getByTestId("edit-title-input")).toHaveValue(title);
  await page.unrouteAll({ behavior: "ignoreErrors" });
  await page.reload();
  await expect(rowOf(page, title).getByTestId("action-owner")).toHaveText(originalOwner);
});
