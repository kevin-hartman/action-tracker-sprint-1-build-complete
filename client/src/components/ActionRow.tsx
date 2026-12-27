import { useState, type KeyboardEvent } from "react";
import { ACTION_STATUSES, type ActionItem } from "../api/meetings";
import { useActionStatus } from "../hooks/useActionStatus";
import { EditActionForm } from "./EditActionForm";

const EDIT_COLUMNS = 5;

const slug = (status: string, sep: string) => status.replace(/[\s_]+/g, sep);

function Muted({ children }: { children: string }) {
  return <span className="muted-value">{children}</span>;
}

// Arrow keys step through the statuses on the closed select the same way on every
// platform (macOS would otherwise open the popup instead of changing the value).
function stepped(current: string, key: string): string | null {
  const delta = key === "ArrowDown" ? 1 : key === "ArrowUp" ? -1 : 0;
  if (!delta) return null;
  const i = ACTION_STATUSES.indexOf(current as (typeof ACTION_STATUSES)[number]);
  return ACTION_STATUSES[i + delta] ?? null;
}

export interface ActionRowProps {
  action: ActionItem;
  onStatusSaved?: () => void;
}

export function ActionRow({ action: initial, onStatusSaved }: ActionRowProps) {
  const [action, setAction] = useState(initial);
  const [editing, setEditing] = useState(false);
  const state = useActionStatus(action.id, action.status);

  function onEdited(saved: ActionItem) {
    setAction(saved);
    state.adopt(saved.status, "Changes saved.");
    setEditing(false);
    if (onStatusSaved) onStatusSaved();
  }

  async function choose(next: string) {
    if ((await state.change(next)) && onStatusSaved) onStatusSaved();
  }

  function onKeyDown(e: KeyboardEvent<HTMLSelectElement>) {
    if (e.key !== "ArrowDown" && e.key !== "ArrowUp") return;
    e.preventDefault();
    const next = stepped(state.status, e.key);
    if (next) void choose(next);
  }

  if (editing) {
    return (
      <tr data-testid="action-row">
        <td colSpan={EDIT_COLUMNS}>
          <EditActionForm action={action} onSaved={onEdited} onCancel={() => setEditing(false)} />
        </td>
      </tr>
    );
  }

  return (
    <tr data-testid="action-row">
      <td data-testid="action-title">{action.title}</td>
      <td data-testid="action-owner">{action.owner_name ?? <Muted>Unassigned</Muted>}</td>
      <td className="action-table__date" data-testid="action-due">
        {action.due_date ?? <Muted>No due date</Muted>}
      </td>
      <td>
        <span data-testid="action-status">
          <span className={`badge badge--${slug(state.status, "-")}`}>{state.status}</span>
        </span>{" "}
        <select
          className="status-select"
          data-testid="status-select"
          data-status={slug(state.status, "_")}
          aria-label={`Status for ${action.title}`}
          value={state.status}
          onChange={(e) => void choose(e.target.value)}
          onKeyDown={onKeyDown}
        >
          {ACTION_STATUSES.map((s) => (
            <option key={s} value={s}>
              {s}
            </option>
          ))}
        </select>
        <div aria-live="polite">
          {state.feedback?.kind === "success" && (
            <div className="toast toast--success" data-testid="toast-success" role="status">
              {state.feedback.message}
            </div>
          )}
          {state.feedback?.kind === "error" && (
            <div className="toast toast--error" data-testid="toast-error" role="alert">
              {state.feedback.message}
            </div>
          )}
        </div>
      </td>
      <td>
        <button
          className="btn btn--ghost"
          data-testid="edit-action-button"
          type="button"
          aria-label={`Edit ${action.title}`}
          onClick={() => setEditing(true)}
        >
          Edit
        </button>
      </td>
    </tr>
  );
}
