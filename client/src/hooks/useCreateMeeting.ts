import { useState } from "react";
import { ApiError } from "../api/client";
import { createMeeting, type Meeting, type NewMeeting } from "../api/meetings";

export type FieldErrors = Partial<Record<"title" | "date", string>>;

export interface CreateMeetingState {
  saving: boolean;
  fieldErrors: FieldErrors;
  saveError: string | null;
  created: Meeting | null;
  submit: (input: NewMeeting) => Promise<Meeting | null>;
}

const SAVE_FAILED = "Could not save the meeting. Please try again.";

// Holds the create-meeting request state; the api/ layer does the fetch.
export function useCreateMeeting(initialSaveError: string | null = null): CreateMeetingState {
  const [saving, setSaving] = useState(false);
  const [fieldErrors, setFieldErrors] = useState<FieldErrors>({});
  const [saveError, setSaveError] = useState<string | null>(initialSaveError);
  const [created, setCreated] = useState<Meeting | null>(null);

  async function submit(input: NewMeeting): Promise<Meeting | null> {
    setSaving(true);
    setFieldErrors({});
    setSaveError(null);
    setCreated(null);
    try {
      const meeting = await createMeeting(input);
      setCreated(meeting);
      return meeting;
    } catch (err) {
      if (err instanceof ApiError && err.status === 422 && (err.field === "title" || err.field === "date")) {
        setFieldErrors({ [err.field]: err.message });
      } else {
        setSaveError(err instanceof ApiError && err.status < 500 ? err.message : SAVE_FAILED);
      }
      return null;
    } finally {
      setSaving(false);
    }
  }

  return { saving, fieldErrors, saveError, created, submit };
}
