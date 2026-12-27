import { describe, it, expect } from "vitest";
import { screen } from "@testing-library/react";
import { getMeeting } from "../../src/api/meetings";
import { seed, putEdit } from "./edit-support";
import { renderRow } from "./status-support";

describe("ActionRow after an edit", () => {
  it("shows Unassigned and No due date muted for a re-read action with null owner and due @T16", async () => {
    const { action } = await seed();
    const res = await putEdit(action.id, { title: action.title, status: "open", owner_id: null, due_date: null });
    expect(res.status).toBe(200);
    const meeting = await getMeeting(action.meeting_id);
    const fresh = meeting.actions.find((a) => a.id === action.id)!;
    renderRow(fresh);
    const owner = screen.getByTestId("action-owner");
    const due = screen.getByTestId("action-due");
    expect(owner).toHaveTextContent("Unassigned");
    expect(due).toHaveTextContent("No due date");
    expect(owner.querySelector(".muted-value")).not.toBeNull();
    expect(due.querySelector(".muted-value")).not.toBeNull();
  });
});
