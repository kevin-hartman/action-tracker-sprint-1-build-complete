import { describe, it, expect, vi, afterEach } from "vitest";
import { render, screen, within } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { MeetingsPage } from "../../src/pages/MeetingsPage";
import { createMeeting } from "../../src/api/meetings";

const DATE = "2026-03-15";

async function seeded() {
  const title = `mtg-${crypto.randomUUID()}`;
  await createMeeting({ title, date: DATE });
  render(
    <MemoryRouter>
      <MeetingsPage />
    </MemoryRouter>,
  );
  const row = (await screen.findAllByTestId("meeting-row")).find((r) => r.textContent?.includes(title));
  return { title, row: row! };
}

const failedLoad = vi.hoisted(() => ({ on: false }));

vi.mock("../../src/hooks/useMeetings", async (orig) => {
  const real = await orig<typeof import("../../src/hooks/useMeetings")>();
  return {
    ...real,
    useMeetings: () =>
      failedLoad.on
        ? { state: { status: "error", message: "Failed to fetch" }, add: () => {} }
        : real.useMeetings(),
  };
});

function renderUnreachable() {
  failedLoad.on = true;
  render(
    <MemoryRouter>
      <MeetingsPage />
    </MemoryRouter>,
  );
}

afterEach(() => {
  failedLoad.on = false;
});

describe("MeetingsPage", () => {
  it("shows a meeting-row with a meeting-link containing the title @T33", async () => {
    const { title, row } = await seeded();
    expect(within(row).getByTestId("meeting-link")).toHaveTextContent(title);
  });

  it("shows the date on the meeting-row @T34", async () => {
    const { row } = await seeded();
    expect(row).toHaveTextContent(DATE);
  });

  it("renders error-banner with role=alert when the API is unreachable @T39", async () => {
    renderUnreachable();
    const banner = await screen.findByTestId("error-banner");
    expect(banner).toHaveAttribute("role", "alert");
  });

  it("renders no meeting-list and no meeting-row when the API is unreachable @T40", async () => {
    renderUnreachable();
    await screen.findByTestId("error-banner");
    expect(screen.queryByTestId("meeting-list")).toBeNull();
    expect(screen.queryByTestId("meeting-row")).toBeNull();
  });
});
