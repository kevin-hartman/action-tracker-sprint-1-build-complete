import { describe, it, expect } from "vitest";
import { render, screen } from "@testing-library/react";
import { MemoryRouter, Route, Routes } from "react-router-dom";
import { MeetingDetailPage } from "../../src/pages/MeetingDetailPage";
import { createMeeting } from "../../src/api/meetings";

const DATE = "2026-03-15";

function renderAt(id: string) {
  render(
    <MemoryRouter initialEntries={[`/meetings/${id}`]}>
      <Routes>
        <Route path="/meetings/:id" element={<MeetingDetailPage />} />
      </Routes>
    </MemoryRouter>,
  );
}

describe("MeetingDetailPage", () => {
  it("shows meeting-heading title and meeting-date from the real API @T53", async () => {
    const title = `mtg-${crypto.randomUUID()}`;
    const m = await createMeeting({ title, date: DATE });
    renderAt(m.id);
    expect(await screen.findByTestId("meeting-heading")).toHaveTextContent(title);
    expect(screen.getByTestId("meeting-date")).toHaveTextContent(DATE);
  });

  it("shows actions-empty and no action-table for a meeting without actions @T68", async () => {
    const title = `mtg-${crypto.randomUUID()}`;
    const m = await createMeeting({ title, date: DATE });
    renderAt(m.id);
    expect(await screen.findByTestId("meeting-heading")).toHaveTextContent(title);
    expect(screen.getByTestId("meeting-date")).toHaveTextContent(DATE);
    expect(screen.getByTestId("actions-empty")).toBeInTheDocument();
    expect(screen.queryByTestId("action-table")).toBeNull();
  });

  it("shows a role=alert error-banner instead of heading and table on an API error @T74", async () => {
    renderAt(crypto.randomUUID());
    const banner = await screen.findByTestId("error-banner");
    expect(banner).toHaveAttribute("role", "alert");
    expect(screen.queryByTestId("meeting-heading")).toBeNull();
    expect(screen.queryByTestId("action-table")).toBeNull();
  });
});
