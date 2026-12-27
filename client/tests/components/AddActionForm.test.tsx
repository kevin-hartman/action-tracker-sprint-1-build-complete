import { describe, it, expect, vi } from "vitest";
import { render, screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { AddActionForm } from "../../src/components/AddActionForm";
import { listPeople } from "../../src/api/people";
import { createMeeting } from "../../src/api/meetings";

const uniq = () => `act-${crypto.randomUUID()}`;

async function setup(meetingId?: string) {
  const people = await listPeople();
  const id = meetingId ?? (await createMeeting({ title: `mtg-${crypto.randomUUID()}`, date: "2026-03-15" })).id;
  const onAdded = vi.fn();
  render(<AddActionForm meetingId={id} onAdded={onAdded} />);
  const select = (await screen.findByTestId("action-owner-select")) as HTMLSelectElement;
  await waitFor(() => expect(select.options.length).toBe(people.length + 1));
  return { people, onAdded, select, user: userEvent.setup() };
}

describe("AddActionForm", () => {
  it("offers a native owner select of current people plus placeholder and a date input @T61", async () => {
    const { people, select } = await setup();
    expect(select.tagName).toBe("SELECT");
    const opts = Array.from(select.options);
    expect(opts[0].value).toBe("");
    expect(opts[0].textContent).toMatch(/choose owner/i);
    expect(opts.slice(1).map((o) => o.textContent).sort()).toEqual(people.map((p) => p.name).sort());
    expect(screen.getByTestId("action-due-input")).toHaveAttribute("type", "date");
    expect(screen.queryByTestId("action-owner-input")).toBeNull();
  });

  it("does not offer anyone absent from the real people list (departed excluded) @T62", async () => {
    const { people, select } = await setup();
    const allowed = new Set(people.map((p) => p.name));
    for (const o of Array.from(select.options).slice(1)) expect(allowed.has(o.textContent ?? "")).toBe(true);
  });

  it("hands the created open item to its callback and shows toast-success @T66", async () => {
    const { people, onAdded, select, user } = await setup();
    const title = uniq();
    await user.type(screen.getByTestId("action-title-input"), title);
    await user.selectOptions(select, people[0].id);
    await user.type(screen.getByTestId("action-due-input"), "2020-01-15");
    await user.click(screen.getByTestId("add-action-submit"));
    await waitFor(() => expect(onAdded).toHaveBeenCalledTimes(1));
    expect(onAdded.mock.calls[0][0]).toMatchObject({
      title,
      owner_name: people[0].name,
      due_date: "2020-01-15",
      status: "open",
    });
    expect(await screen.findByTestId("toast-success")).toBeInTheDocument();
  });

  it("renders action-owner-error next to the select for the placeholder owner @T70", async () => {
    const { onAdded, select, user } = await setup();
    await user.type(screen.getByTestId("action-title-input"), uniq());
    await user.type(screen.getByTestId("action-due-input"), "2026-06-30");
    await user.click(screen.getByTestId("add-action-submit"));
    const err = await screen.findByTestId("action-owner-error");
    expect(err.textContent?.trim()).not.toBe("");
    expect(select.getAttribute("aria-describedby")).toBe(err.id);
    expect(onAdded).not.toHaveBeenCalled();
  });

  it("renders action-due-error next to the date input when the due date is cleared @T74", async () => {
    const { people, onAdded, select, user } = await setup();
    await user.type(screen.getByTestId("action-title-input"), uniq());
    await user.selectOptions(select, people[0].id);
    const due = screen.getByTestId("action-due-input");
    await user.clear(due);
    await user.click(screen.getByTestId("add-action-submit"));
    const err = await screen.findByTestId("action-due-error");
    expect(err.textContent?.trim()).not.toBe("");
    expect(due.getAttribute("aria-describedby")).toBe(err.id);
    expect(onAdded).not.toHaveBeenCalled();
  });

  it("shows form-error and toast-error, keeps inputs, adds nothing for a missing meeting @T77", async () => {
    const { people, onAdded, select, user } = await setup(crypto.randomUUID());
    const title = uniq();
    await user.type(screen.getByTestId("action-title-input"), title);
    await user.selectOptions(select, people[0].id);
    await user.type(screen.getByTestId("action-due-input"), "2026-06-30");
    await user.click(screen.getByTestId("add-action-submit"));
    expect(await screen.findByTestId("form-error")).toHaveAttribute("role", "alert");
    expect(screen.getByTestId("toast-error")).toBeInTheDocument();
    expect(screen.getByTestId("action-title-input")).toHaveValue(title);
    expect(screen.getByTestId("action-due-input")).toHaveValue("2026-06-30");
    expect(onAdded).not.toHaveBeenCalled();
    expect(within(screen.getByTestId("add-action-form")).queryByTestId("toast-success")).toBeNull();
  });
});
