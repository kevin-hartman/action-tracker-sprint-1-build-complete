import { describe, it, expect, vi } from "vitest";
import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { CreateMeetingForm } from "../../src/components/CreateMeetingForm";

const uniq = () => `mtg-${crypto.randomUUID()}`;

async function fill(title: string, date: string) {
  const user = userEvent.setup();
  if (title) await user.type(screen.getByTestId("meeting-title-input"), title);
  if (date) await user.type(screen.getByTestId("meeting-date-input"), date);
  return user;
}

describe("CreateMeetingForm", () => {
  it("shows toast-success after a valid submit against the real API @T5", async () => {
    render(<CreateMeetingForm onCreated={vi.fn()} />);
    const user = await fill(uniq(), "2026-03-15");
    await user.click(screen.getByTestId("create-meeting-submit"));
    expect(await screen.findByTestId("toast-success")).toBeInTheDocument();
  });

  it("reports the created meeting to its parent @T6", async () => {
    const onCreated = vi.fn();
    const title = uniq();
    render(<CreateMeetingForm onCreated={onCreated} />);
    const user = await fill(title, "2026-03-15");
    await user.click(screen.getByTestId("create-meeting-submit"));
    await waitFor(() => expect(onCreated).toHaveBeenCalledTimes(1));
    expect(onCreated.mock.calls[0][0]).toMatchObject({ title, date: "2026-03-15" });
  });

  it("renders meeting-title-error from the real 422 for an empty title @T12", async () => {
    render(<CreateMeetingForm onCreated={vi.fn()} />);
    const user = await fill("", "2026-03-15");
    await user.click(screen.getByTestId("create-meeting-submit"));
    expect(await screen.findByTestId("meeting-title-error")).toHaveTextContent(/title/i);
  });

  it("renders meeting-title-error and no success toast for a whitespace title @T13", async () => {
    render(<CreateMeetingForm onCreated={vi.fn()} />);
    const user = await fill("   ", "2026-03-15");
    await user.click(screen.getByTestId("create-meeting-submit"));
    expect(await screen.findByTestId("meeting-title-error")).toBeInTheDocument();
    expect(screen.queryByTestId("toast-success")).toBeNull();
  });

  it("renders meeting-date-error from the real 422 for a missing date @T18", async () => {
    render(<CreateMeetingForm onCreated={vi.fn()} />);
    const user = await fill(uniq(), "");
    await user.click(screen.getByTestId("create-meeting-submit"));
    expect(await screen.findByTestId("meeting-date-error")).toHaveTextContent(/date/i);
  });

  it("renders meeting-date-error and no success toast for a non-date value @T19", async () => {
    render(<CreateMeetingForm onCreated={vi.fn()} />);
    const user = await fill(uniq(), "");
    const input = screen.getByTestId("meeting-date-input") as HTMLInputElement;
    await user.type(input, "not-a-date");
    await user.click(screen.getByTestId("create-meeting-submit"));
    expect(await screen.findByTestId("meeting-date-error")).toBeInTheDocument();
    expect(screen.queryByTestId("toast-success")).toBeNull();
  });

  it("shows form-error and toast-error and retains inputs on save failure @T26", () => {
    const title = uniq();
    render(
      <CreateMeetingForm
        onCreated={vi.fn()}
        defaultTitle={title}
        defaultDate="2026-03-15"
        saveError="Could not save the meeting. Please try again."
      />,
    );
    expect(screen.getByTestId("form-error")).toHaveAttribute("role", "alert");
    expect(screen.getByTestId("toast-error")).toBeInTheDocument();
    expect(screen.getByTestId("meeting-title-input")).toHaveValue(title);
    expect(screen.getByTestId("meeting-date-input")).toHaveValue("2026-03-15");
  });
});
