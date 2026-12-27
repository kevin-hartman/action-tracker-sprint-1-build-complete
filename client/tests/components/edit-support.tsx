import { createAction, createMeeting, type ActionItem } from "../../src/api/meetings";
import { listPeople, type Person } from "../../src/api/people";

export interface SeededEditable extends ActionItem {
  meeting_id: string;
  owner_id: string | null;
}

export async function seed(): Promise<{ action: SeededEditable; people: Person[] }> {
  const people = await listPeople();
  const m = await createMeeting({ title: `mtg-${crypto.randomUUID()}`, date: "2026-03-15" });
  const action = await createAction(m.id, {
    title: `act-${crypto.randomUUID()}`,
    owner_id: people[0].id,
    due_date: "2026-06-30",
  });
  return { action, people };
}

export const putEdit = (id: string, body: unknown) =>
  fetch(`/api/actions/${id}`, {
    method: "PUT",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
