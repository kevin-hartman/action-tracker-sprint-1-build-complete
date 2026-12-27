import { describe, it, expect } from "vitest";
import { render, screen, within } from "@testing-library/react";
import { ActionTable } from "../../src/components/ActionTable";

interface A {
  id: string;
  title: string;
  owner_name: string | null;
  due_date: string | null;
  status: string;
}

const base = (o: Partial<A> = {}): A => ({
  id: crypto.randomUUID(),
  title: `act-${crypto.randomUUID()}`,
  owner_name: "Ada",
  due_date: "2026-04-01",
  status: "open",
  ...o,
});

describe("ActionTable", () => {
  it("renders one action-row per action with title, owner, due and status @T54", () => {
    const a = base({ status: "in progress" });
    const b = base({ owner_name: "Grace", due_date: "2026-05-02", status: "done" });
    render(<ActionTable actions={[a, b]} />);
    const rows = screen.getAllByTestId("action-row");
    expect(rows).toHaveLength(2);
    expect(within(rows[0]).getByTestId("action-title")).toHaveTextContent(a.title);
    expect(within(rows[0]).getByTestId("action-owner")).toHaveTextContent("Ada");
    expect(within(rows[0]).getByTestId("action-due")).toHaveTextContent("2026-04-01");
    expect(within(rows[0]).getByTestId("action-status")).toHaveTextContent("in progress");
    expect(within(rows[1]).getByTestId("action-owner")).toHaveTextContent("Grace");
    expect(within(rows[1]).getByTestId("action-status")).toHaveTextContent("done");
  });

  it("renders Unassigned in muted action-owner for a null owner @T59", () => {
    render(<ActionTable actions={[base({ owner_name: null })]} />);
    const cell = screen.getByTestId("action-owner");
    expect(cell).toHaveTextContent("Unassigned");
    expect(cell.className + (cell.firstElementChild?.className ?? "")).toContain("muted-value");
  });

  it("renders No due date in muted action-due for a null due date, never blank @T62", () => {
    render(<ActionTable actions={[base({ due_date: null })]} />);
    const cell = screen.getByTestId("action-due");
    expect(cell).toHaveTextContent("No due date");
    expect(cell.className + (cell.firstElementChild?.className ?? "")).toContain("muted-value");
  });

  it("renders Unassigned for a departed owner while the table and other rows still render @T67", () => {
    const keep = base({ owner_name: "Ada" });
    render(<ActionTable actions={[base({ owner_name: null }), keep]} />);
    expect(screen.getByTestId("action-table")).toBeInTheDocument();
    const rows = screen.getAllByTestId("action-row");
    expect(rows).toHaveLength(2);
    expect(within(rows[0]).getByTestId("action-owner")).toHaveTextContent("Unassigned");
    expect(within(rows[1]).getByTestId("action-title")).toHaveTextContent(keep.title);
  });
});
