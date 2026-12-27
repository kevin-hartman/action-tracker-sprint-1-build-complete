import { describe, it, expect, vi, afterEach } from "vitest";
import { render, screen, waitFor, fireEvent } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { EditActionForm } from "../../src/components/EditActionForm";
import { seed } from "./edit-support";
import type { ActionItem } from "../../src/api/meetings";

afterEach(() => vi.restoreAllMocks());

async function storedAction(a: { id: string; meeting_id: string }): Promise<ActionItem> {
  const m = (await (await fetch(`/api/meetings/${a.meeting_id}`)).json()) as { actions: ActionItem[] };
  return m.actions.find((x) => x.id === a.id)!;
}

async function badDue() {
  const { action } = await seed();
  const before = await storedAction(action);
  render(<EditActionForm action={action} onSaved={vi.fn()} onCancel={vi.fn()} />);
  const due = (await screen.findByTestId("edit-due-input")) as HTMLInputElement;
  Object.defineProperty(due, "validity", { value: { badInput: true, valid: false }, configurable: true });
  fireEvent.change(due, { target: { value: "" } });
  await userEvent.click(screen.getByTestId("edit-action-save"));
  return { action, before, due };
}

async function staleOwner() {
  const { action } = await seed();
  const gone = { ...action, owner_id: crypto.randomUUID(), owner_name: "Gone Person" };
  render(<EditActionForm action={gone} onSaved={vi.fn()} onCancel={vi.fn()} />);
  const owner = (await screen.findByTestId("edit-owner-select")) as HTMLSelectElement;
  await waitFor(() => expect(owner.options.length).toBeGreaterThan(2));
  await userEvent.click(screen.getByTestId("edit-action-save"));
  return { action, owner };
}

describe("reject invalid edit", () => {
  it("unparseable due date shows edit-due-error without sending a save @T56", async () => {
    const { action, before, due } = await badDue();
    const err = await screen.findByTestId("edit-due-error");
    expect(err).toHaveTextContent("Due date is not a valid date");
    expect(due.getAttribute("aria-describedby")).toBe("edit-due-error");
    expect(await storedAction(action)).toEqual(before);
  });

  it("form stays open, save re-enabled, stored action unchanged after invalid due @T57", async () => {
    const { action } = await seed();
    const before = await storedAction(action);
    render(<EditActionForm action={action} onSaved={vi.fn()} onCancel={vi.fn()} />);
    const due = (await screen.findByTestId("edit-due-input")) as HTMLInputElement;
    Object.defineProperty(due, "validity", { value: { badInput: true, valid: false }, configurable: true });
    await userEvent.click(screen.getByTestId("edit-action-save"));
    await screen.findByTestId("edit-due-error");
    expect(screen.getByTestId("edit-action-form")).toBeInTheDocument();
    expect(screen.getByTestId("edit-action-save")).toBeEnabled();
    expect(await storedAction(action)).toEqual(before);
  });

  it("stale owner id renders edit-owner-error from the real PUT @T60", async () => {
    const { owner } = await staleOwner();
    const err = await screen.findByTestId("edit-owner-error");
    expect(err).toHaveTextContent("That person is no longer available — choose another owner");
    expect(owner.getAttribute("aria-describedby")).toBe("edit-owner-error");
  });

  it("owner rejection keeps every participant input in place @T61", async () => {
    const { action } = await seed();
    const gone = { ...action, owner_id: crypto.randomUUID(), owner_name: "Gone Person" };
    render(<EditActionForm action={gone} onSaved={vi.fn()} onCancel={vi.fn()} />);
    const owner = (await screen.findByTestId("edit-owner-select")) as HTMLSelectElement;
    await waitFor(() => expect(owner.options.length).toBeGreaterThan(2));
    await userEvent.selectOptions(screen.getByTestId("edit-status-select"), "in progress");
    await userEvent.click(screen.getByTestId("edit-action-save"));
    await screen.findByTestId("edit-owner-error");
    expect((screen.getByTestId("edit-title-input") as HTMLInputElement).value).toBe(action.title);
    expect(owner.value).toBe(gone.owner_id);
    expect((screen.getByTestId("edit-due-input") as HTMLInputElement).value).toBe(action.due_date);
    expect((screen.getByTestId("edit-status-select") as HTMLSelectElement).value).toBe("in progress");
  });

  it("a real server-side save failure shows form-error and retains inputs @T64", async () => {
    const { action } = await seed();
    render(<EditActionForm action={action} onSaved={vi.fn()} onCancel={vi.fn()} />);
    const title = (await screen.findByTestId("edit-title-input")) as HTMLInputElement;
    // A NUL byte is rejected by Postgres at UPDATE time -> the real server fails the save (5xx).
    const bad = `bad-${crypto.randomUUID()}\u0000`;
    fireEvent.change(title, { target: { value: bad } });
    await userEvent.click(screen.getByTestId("edit-action-save"));
    const banner = await screen.findByTestId("form-error");
    expect(banner).toHaveAttribute("role", "alert");
    expect(banner).toHaveTextContent("Couldn't save changes — nothing was changed");
    expect(title.value).toBe(bad);
    expect(screen.getByTestId("edit-action-save")).toBeEnabled();
  });
});
