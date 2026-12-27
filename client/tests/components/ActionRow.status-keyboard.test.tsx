import { describe, it, expect } from "vitest";
import { screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { seedAction, renderRow } from "./status-support";

describe("ActionRow status keyboard", () => {
  it("status-select is a native select named 'Status for <title>', Tab-reachable, with three options @T29", async () => {
    const a = await seedAction("open");
    renderRow(a);
    const sel = screen.getByRole("combobox", { name: `Status for ${a.title}` });
    expect(sel.tagName).toBe("SELECT");
    expect(sel).toHaveAttribute("data-testid", "status-select");
    expect(sel).not.toHaveAttribute("tabindex", "-1");
    expect(within(sel).getAllByRole("option").map((o) => o.textContent)).toEqual(["open", "in progress", "done"]);
    await userEvent.tab();
    expect(sel).toHaveFocus();
  });

  it("selecting in progress by keyboard alone saves and badge reads in progress @T30", async () => {
    const a = await seedAction("open");
    renderRow(a);
    await userEvent.tab();
    const sel = screen.getByTestId("status-select");
    expect(sel).toHaveFocus();
    await userEvent.keyboard("{ArrowDown}");
    await waitFor(() => expect(screen.getByTestId("action-status")).toHaveTextContent("in progress"));
  });
});
