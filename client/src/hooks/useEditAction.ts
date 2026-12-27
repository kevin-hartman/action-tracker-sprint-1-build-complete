import { useState } from "react";
import { ApiError } from "../api/client";
import { editAction, type ActionEdit, type ActionItem } from "../api/meetings";

export type EditField = "title" | "owner_id" | "due_date";
export type EditFieldErrors = Partial<Record<EditField, string>>;

export interface EditActionState {
  saving: boolean;
  fieldErrors: EditFieldErrors;
  saveError: string | null;
  saved: boolean;
  submit: (input: ActionEdit) => Promise<ActionItem | null>;
}

const SAVE_FAILED = "Couldn't save changes — nothing was changed.";
const NOT_FOUND = "This action item no longer exists, so the changes were not saved.";
const FIELDS: EditField[] = ["title", "owner_id", "due_date"];

function pickFieldErrors(errors: Record<string, string>): EditFieldErrors {
  return Object.fromEntries(FIELDS.filter((f) => errors[f]).map((f) => [f, errors[f]]));
}

// Saves a full edit via PUT; validation is server-decided, the form renders whatever it returns.
export function useEditAction(actionId: string): EditActionState {
  const [saving, setSaving] = useState(false);
  const [fieldErrors, setFieldErrors] = useState<EditFieldErrors>({});
  const [saveError, setSaveError] = useState<string | null>(null);
  const [saved, setSaved] = useState(false);

  async function submit(input: ActionEdit): Promise<ActionItem | null> {
    setSaving(true);
    setFieldErrors({});
    setSaveError(null);
    setSaved(false);
    try {
      const action = await editAction(actionId, input);
      setSaved(true);
      return action;
    } catch (err) {
      const fields = err instanceof ApiError && err.status === 422 ? pickFieldErrors(err.errors) : {};
      if (Object.keys(fields).length > 0) setFieldErrors(fields);
      else setSaveError(err instanceof ApiError && err.status === 404 ? NOT_FOUND : SAVE_FAILED);
      return null;
    } finally {
      setSaving(false);
    }
  }

  return { saving, fieldErrors, saveError, saved, submit };
}
