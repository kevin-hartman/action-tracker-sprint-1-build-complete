import { getJson, postJson } from "./client";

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
  title: string;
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
