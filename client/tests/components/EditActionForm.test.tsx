import { describe, it, expect, vi } from "vitest";
import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { EditActionForm } from "../../src/components/EditActionForm";
import { seed, putEdit, type SeededEditable } from "./edit-support";

async function setup(over: Partial<SeededEditable> = {}) {
  const { action, people } = await seed();
  const current = { ...action, ...over };
  const onSaved = vi.fn();
  render(<EditActionForm action={current} onSaved={onSaved} onCancel={vi.fn()} />);
  const owner = (await screen.findByTestId("edit-owner-select")) as HTMLSelectElement;
  await waitFor(() => expect(owner.options.length).toBe(people.length + 1));
  return { action: current, people, owner, onSaved };
}

describe("EditActionForm", () => {
  it("pre-fills edit-title-input with the current title @T1", async () => {
    const { action } = await setup();
    expect(screen.getByTestId("edit-title-input")).toHaveValue(action.title);
  });

  it("pre-selects the current owner, lists current people plus Unassigned @T2", async () => {
    const { action, people, owner } = await setup();
    expect(owner.value).toBe(action.owner_id);
    const opts = Array.from(owner.options);
    expect(opts[0].value).toBe("");
    expect(opts[0].textContent).toMatch(/unassigned/i);
    expect(opts.slice(1).map((o) => o.textContent).sort()).toEqual(people.map((p) => p.name).sort());
  });

  it("pre-fills due date and status offering open, in progress, done @T3", async () => {
    const { action } = await setup();
    expect(screen.getByTestId("edit-due-input")).toHaveValue(action.due_date);
    const status = screen.getByTestId("edit-status-select") as HTMLSelectElement;
    expect(status.value).toBe(action.status);
    expect(Array.from(status.options).map((o) => o.value)).toEqual(["open", "in progress", "done"]);
  });

  it("pre-selects Unassigned and leaves due empty for a null owner and null due date @T4", async () => {
    const { action } = await seed();
    const res = await putEdit(action.id, { title: action.title, status: "open", owner_id: null, due_date: null });
    expect(res.status).toBe(200);
    const onSaved = vi.fn();
    render(
      <EditActionForm action={{ ...action, owner_id: null, owner_name: null, due_date: null }} onSaved={onSaved} onCancel={vi.fn()} />,
    );
    const owner = (await screen.findByTestId("edit-owner-select")) as HTMLSelectElement;
    expect(owner.value).toBe("");
    expect(screen.getByTestId("edit-due-input")).toHaveValue("");
  });

  it("hands the server-returned updated title to its callback and shows toast-success @T15", async () => {
    const { action, onSaved } = await setup();
    const title = `edited-${crypto.randomUUID()}`;
    const input = screen.getByTestId("edit-title-input");
    const user = userEvent.setup();
    await user.clear(input);
    await user.type(input, title);
    await user.click(screen.getByTestId("edit-action-save"));
    await waitFor(() => expect(onSaved).toHaveBeenCalledTimes(1));
    expect(onSaved.mock.calls[0][0]).toMatchObject({ id: action.id, title });
    expect(await screen.findByTestId("toast-success")).toBeInTheDocument();
  });
});
