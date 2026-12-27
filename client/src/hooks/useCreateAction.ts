import { useCallback, useState } from "react";
import { ApiError } from "../api/client";
import { createAction, type CreatedAction, type NewAction } from "../api/meetings";

export type ActionField = "title" | "owner_id" | "due_date";
export type ActionFieldErrors = Partial<Record<ActionField, string>>;

export interface CreateActionState {
  saving: boolean;
  fieldErrors: ActionFieldErrors;
  saveError: string | null;
  created: CreatedAction | null;
  submit: (input: NewAction) => Promise<CreatedAction | null>;
  dismiss: () => void;
}

const SAVE_FAILED = "Could not add the action item. Please try again.";
const MEETING_GONE = "This meeting no longer exists, so the action item was not added.";
const FIELDS: ActionField[] = ["title", "owner_id", "due_date"];

function pickFieldErrors(errors: Record<string, string>): ActionFieldErrors {
  return Object.fromEntries(FIELDS.filter((f) => errors[f]).map((f) => [f, errors[f]]));
}

// Holds the create-action request state. Validation is server-decided (NFR12): the form
// submits as-is and renders whatever field errors the server returns.
export function useCreateAction(meetingId: string): CreateActionState {
  const [saving, setSaving] = useState(false);
  const [fieldErrors, setFieldErrors] = useState<ActionFieldErrors>({});
  const [saveError, setSaveError] = useState<string | null>(null);
  const [created, setCreated] = useState<CreatedAction | null>(null);

  async function submit(input: NewAction): Promise<CreatedAction | null> {
    setSaving(true);
    setFieldErrors({});
    setSaveError(null);
    setCreated(null);
    try {
      const action = await createAction(meetingId, input);
      setCreated(action);
      return action;
    } catch (err) {
      const fields = err instanceof ApiError && err.status === 422 ? pickFieldErrors(err.errors) : {};
      if (Object.keys(fields).length > 0) setFieldErrors(fields);
      else setSaveError(err instanceof ApiError && err.status === 404 ? MEETING_GONE : SAVE_FAILED);
      return null;
    } finally {
      setSaving(false);
    }
  }

  const dismiss = useCallback(() => setCreated(null), []);

  return { saving, fieldErrors, saveError, created, submit, dismiss };
}
