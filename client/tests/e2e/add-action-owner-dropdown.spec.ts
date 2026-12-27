import { test, expect } from "./consort-fixtures";
import { openNewMeeting, people } from "./add-action-support";

test("owner select is native, placeholder plus current people, no free text @T63", async ({ page }) => {
  await openNewMeeting(page);
  const select = page.getByTestId("action-owner-select");
  await expect(select).toBeVisible();
  expect(await select.evaluate((e) => e.tagName)).toBe("SELECT");
  const names = (await people(page)).map((p) => p.name).sort();
  await expect(select.locator("option")).toHaveCount(names.length + 1);
  const opts = (await select.locator("option").allTextContents()).map((t) => t.trim());
  expect(opts[0]).toMatch(/choose owner/i);
  expect(opts.slice(1).sort()).toEqual(names);
  await expect(page.getByTestId("action-owner-input")).toHaveCount(0);
});

test("due input is type date and no option is outside the people API @T64", async ({ page }) => {
  await openNewMeeting(page);
  await expect(page.getByTestId("action-due-input")).toHaveAttribute("type", "date");
  const allowed = new Set((await people(page)).map((p) => p.name));
  const select = page.getByTestId("action-owner-select");
  await expect(select).toBeVisible();
  const opts = (await select.locator("option").allTextContents()).map((t) => t.trim()).slice(1);
  for (const o of opts) expect(allowed.has(o)).toBe(true);
});
