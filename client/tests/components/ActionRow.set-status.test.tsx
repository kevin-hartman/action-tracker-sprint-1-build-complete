import { describe, it, expect } from "vitest";
import { screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { seedAction, renderRow, apiStatus } from "./status-support";

describe("ActionRow set status", () => {
  it("choosing open on a done row saves via the real PATCH and badge reads open @T27", async () => {
    const a = await seedAction("done");
    renderRow(a);
    expect(screen.getByTestId("action-status")).toHaveTextContent("done");
    await userEvent.selectOptions(screen.getByTestId("status-select"), "open");
    await waitFor(() => expect(screen.getByTestId("action-status")).toHaveTextContent("open"));
    const meetingId = (a as unknown as { meeting_id: string }).meeting_id;
    await waitFor(async () => expect(await apiStatus(meetingId, a.id)).toBe("open"));
  });
});
