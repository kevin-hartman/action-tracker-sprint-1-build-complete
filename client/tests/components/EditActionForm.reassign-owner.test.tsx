import { describe, it, expect, vi } from "vitest";
import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { EditActionForm } from "../../src/components/EditActionForm";
import { seed } from "./edit-support";
import { seedAction, renderRow } from "./status-support";
import { listPeople } from "../../src/api/people";

async function ownerSelect(expected: number) {
  const owner = (await screen.findByTestId("edit-owner-select")) as HTMLSelectElement;
  await waitFor(() => expect(owner.options.length).toBe(expected));
  return owner;
}

describe("edit-owner-select", () => {
  it("pre-selects the current owner with current people plus Unassigned, no departed @T31", async () => {
    const { action, people } = await seed();
    render(<EditActionForm action={action} onSaved={vi.fn()} onCancel={vi.fn()} />);
    const owner = await ownerSelect(people.length + 1);
    expect(owner.value).toBe(action.owner_id);
    const opts = Array.from(owner.options);
    expect(opts[0].value).toBe("");
    expect(opts[0].textContent).toMatch(/unassigned/i);
    expect(opts.slice(1).map((o) => o.textContent).sort()).toEqual(people.map((p) => p.name).sort());
    expect(opts.some((o) => /departed/i.test(o.textContent ?? ""))).toBe(false);
  });

  it("pre-selects Unassigned for an imported null-owner item @T32", async () => {
    const { action, people } = await seed();
    const imported = { ...action, owner_id: null, owner_name: null };
    render(<EditActionForm action={imported} onSaved={vi.fn()} onCancel={vi.fn()} />);
    const owner = await ownerSelect(people.length + 1);
    expect(owner.value).toBe("");
    expect(owner.options[owner.selectedIndex].textContent).toMatch(/unassigned/i);
  });

  it("offers a departed owner as a pre-selected extra option labeled (departed) @T33", async () => {
    const { action, people } = await seed();
    const goneId = crypto.randomUUID();
    const gone = { ...action, owner_id: goneId, owner_name: "Gone Person" };
    render(<EditActionForm action={gone} onSaved={vi.fn()} onCancel={vi.fn()} />);
    const owner = await ownerSelect(people.length + 2);
    expect(owner.value).toBe(goneId);
    expect(owner.options[owner.selectedIndex].textContent?.trim()).toBe("Gone Person (departed)");
    expect(Array.from(owner.options).filter((o) => /departed/i.test(o.textContent ?? ""))).toHaveLength(1);
  });

  it("saving a different current owner renders action-owner with the new name @T37", async () => {
    const action = await seedAction();
    const people = await listPeople();
    const other = people.find((p) => p.id !== action.owner_id)!;
    renderRow(action);
    await userEvent.click(screen.getByTestId("edit-action-button"));
    const owner = await ownerSelect(people.length + 1);
    await userEvent.selectOptions(owner, other.id);
    await userEvent.click(screen.getByTestId("edit-action-save"));
    await waitFor(() => expect(screen.getByTestId("action-owner")).toHaveTextContent(other.name));
  });
});
