import { describe, it, expect } from "vitest";
import { render, screen } from "@testing-library/react";
import { ActionRow } from "../../src/components/ActionRow";

function renderStatus(status: string) {
  render(
    <table>
      <tbody>
        <ActionRow
          action={{ id: crypto.randomUUID(), title: `act-${crypto.randomUUID()}`, owner_name: "Ada", due_date: "2026-04-01", status }}
        />
      </tbody>
    </table>,
  );
  return screen.getByTestId("action-status");
}

describe("ActionRow status label", () => {
  it("open shows text open with badge--open @T32", () => {
    const cell = renderStatus("open");
    expect(cell).toHaveTextContent("open");
    expect(cell.querySelector(".badge--open")).not.toBeNull();
  });
  it("in progress shows text in progress with badge--in-progress @T33", () => {
    const cell = renderStatus("in progress");
    expect(cell).toHaveTextContent("in progress");
    expect(cell.querySelector(".badge--in-progress")).not.toBeNull();
  });
  it("done shows text done with badge--done @T34", () => {
    const cell = renderStatus("done");
    expect(cell).toHaveTextContent("done");
    expect(cell.querySelector(".badge--done")).not.toBeNull();
  });
});
