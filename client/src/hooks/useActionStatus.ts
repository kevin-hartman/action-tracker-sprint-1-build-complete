import { useState } from "react";
import { ApiError } from "../api/client";
import { setActionStatus } from "../api/meetings";

export type StatusFeedback = { kind: "success" | "error"; message: string } | null;

export interface ActionStatusState {
  status: string;
  saving: boolean;
  feedback: StatusFeedback;
  change: (next: string) => Promise<boolean>;
  /** Adopt a status saved elsewhere (a full edit) and confirm it to the user. */
  adopt: (saved: string, message: string) => void;
}

const SAVE_FAILED = "Could not save the status. Please try again.";
const NOT_FOUND = "This action item no longer exists, so the status was not saved.";

// Optimistically shows the chosen status, saves it via PATCH, and reverts on failure.
export function useActionStatus(actionId: string, initial: string): ActionStatusState {
  const [status, setStatus] = useState(initial);
  const [saving, setSaving] = useState(false);
  const [feedback, setFeedback] = useState<StatusFeedback>(null);

  async function change(next: string): Promise<boolean> {
    if (next === status) return false;
    const previous = status;
    setStatus(next);
    setSaving(true);
    setFeedback(null);
    try {
      const saved = await setActionStatus(actionId, next);
      setStatus(saved.status);
      setFeedback({ kind: "success", message: `Status set to ${saved.status}.` });
      return true;
    } catch (err) {
      setStatus(previous);
      setFeedback({ kind: "error", message: err instanceof ApiError && err.status === 404 ? NOT_FOUND : SAVE_FAILED });
      return false;
    } finally {
      setSaving(false);
    }
  }

  function adopt(saved: string, message: string) {
    setStatus(saved);
    setFeedback({ kind: "success", message });
  }

  return { status, saving, feedback, change, adopt };
}
