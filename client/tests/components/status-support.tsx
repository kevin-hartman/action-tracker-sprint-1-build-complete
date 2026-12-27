import { render } from "@testing-library/react";
import { ActionRow } from "../../src/components/ActionRow";
import { createAction, createMeeting, type ActionItem } from "../../src/api/meetings";

export async function seedAction(status = "open"): Promise<ActionItem> {
  const m = await createMeeting({ title: `mtg-${crypto.randomUUID()}`, date: "2026-03-15" });
  const people = (await (await fetch("/api/people")).json()) as { id: string }[];
  const a = await createAction(m.id, {
    title: `act-${crypto.randomUUID()}`,
    owner_id: people[0].id,
    due_date: "2026-06-30",
  });
  if (status !== "open") await patchStatus(a.id, status);
  return { ...a, status };
}

export function patchStatus(id: string, status: string) {
  return fetch(`/api/actions/${id}`, {
    method: "PATCH",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ status }),
  });
}

export async function apiStatus(meetingId: string, id: string): Promise<string | undefined> {
  const m = (await (await fetch(`/api/meetings/${meetingId}`)).json()) as { actions: ActionItem[] };
  return m.actions.find((a) => a.id === id)?.status;
}

export function renderRow(action: ActionItem) {
  return render(
    <table>
      <tbody>
        <ActionRow action={action} />
      </tbody>
    </table>,
  );
}
