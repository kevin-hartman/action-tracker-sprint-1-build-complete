import { getJson, patchJson, postJson, putJson } from "./client";

export interface Meeting {
  id: string;
  title: string;
  date: string;
}

export interface NewMeeting {
  title: string;
  date: string;
}

export function createMeeting(input: NewMeeting): Promise<Meeting> {
  return postJson<Meeting>("/api/meetings", input);
}

export function listMeetings(): Promise<Meeting[]> {
  return getJson<Meeting[]>("/api/meetings");
}

export interface ActionItem {
  id: string;
  meeting_id?: string;
  title: string;
  owner_id?: string | null;
  owner_name: string | null;
  due_date: string | null;
  status: string;
}

export interface MeetingDetail extends Meeting {
  actions: ActionItem[];
}

export function getMeeting(id: string): Promise<MeetingDetail> {
  return getJson<MeetingDetail>(`/api/meetings/${encodeURIComponent(id)}`);
}

export interface NewAction {
  title: string;
  owner_id: string;
  due_date: string;
}

export interface CreatedAction extends ActionItem {
  meeting_id: string;
  owner_id: string;
}

export function createAction(meetingId: string, input: NewAction): Promise<CreatedAction> {
  return postJson<CreatedAction>(`/api/meetings/${encodeURIComponent(meetingId)}/actions`, input);
}

export const ACTION_STATUSES = ["open", "in progress", "done"] as const;

export function setActionStatus(actionId: string, status: string): Promise<CreatedAction> {
  return patchJson<CreatedAction>(`/api/actions/${encodeURIComponent(actionId)}`, { status });
}

export interface ActionEdit {
  title: string;
  owner_id: string | null;
  due_date: string | null;
  status: string;
}

export function editAction(actionId: string, input: ActionEdit): Promise<ActionItem> {
  return putJson<ActionItem>(`/api/actions/${encodeURIComponent(actionId)}`, input);
}
