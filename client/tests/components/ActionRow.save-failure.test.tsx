import { describe, it, expect } from "vitest";
import { screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { renderRow } from "./status-support";

function unknownRow() {
  renderRow({
    id: crypto.randomUUID(),
    title: `act-${crypto.randomUUID()}`,
    owner_name: "Ada",
    due_date: "2026-04-01",
    status: "open",
  });
}

describe("ActionRow save failure", () => {
  it("a non-2xx PATCH shows toast-error with role=alert @T36", async () => {
    unknownRow();
    await userEvent.selectOptions(screen.getByTestId("status-select"), "done");
    const toast = await screen.findByTestId("toast-error");
    expect(toast).toHaveAttribute("role", "alert");
    expect(toast.textContent?.trim().length).toBeGreaterThan(0);
  });

  it("a failed PATCH reverts select and badge to open @T37", async () => {
    unknownRow();
    await userEvent.selectOptions(screen.getByTestId("status-select"), "done");
    await screen.findByTestId("toast-error");
    await waitFor(() => expect(screen.getByTestId("status-select")).toHaveValue("open"));
    expect(screen.getByTestId("action-status")).toHaveTextContent("open");
  });
});
