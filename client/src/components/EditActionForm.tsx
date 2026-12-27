import { useRef, useState, type FormEvent } from "react";
import { ACTION_STATUSES, type ActionItem } from "../api/meetings";
import { useEditAction } from "../hooks/useEditAction";
import { usePeople } from "../hooks/usePeople";
import { FieldError, describedBy, invalid } from "./FieldError";
import type { Person } from "../api/people";

/** The item's existing owner when they are no longer a current person: kept selectable, labeled (departed). */
function departedOwnerOption(action: ActionItem, people: Person[]): { id: string; label: string } | null {
  if (!action.owner_id || people.some((p) => p.id === action.owner_id)) return null;
  return { id: action.owner_id, label: `${action.owner_name ?? "Former owner"} (departed)` };
}

const DUE_UNPARSEABLE = "Due date is not a valid date.";

export interface EditActionFormProps {
  action: ActionItem;
  onSaved: (action: ActionItem) => void;
  onCancel: () => void;
}

export function EditActionForm({ action, onSaved, onCancel }: EditActionFormProps) {
  const [title, setTitle] = useState(action.title);
  const [ownerId, setOwnerId] = useState(action.owner_id ?? "");
  const [dueDate, setDueDate] = useState(action.due_date ?? "");
  const [status, setStatus] = useState(action.status);
  const { people, error: peopleError, loaded: peopleLoaded } = usePeople();
  const departedOwner = peopleLoaded ? departedOwnerOption(action, people) : null;
  const edit = useEditAction(action.id);
  const dueRef = useRef<HTMLInputElement>(null);
  const [dueInputError, setDueInputError] = useState<string | undefined>();
  const { title: titleError, owner_id: ownerError } = edit.fieldErrors;
  const dueError = dueInputError ?? edit.fieldErrors.due_date;

  async function onSubmit(e: FormEvent) {
    e.preventDefault();
    if (dueRef.current?.validity.badInput) {
      setDueInputError(DUE_UNPARSEABLE);
      return;
    }
    setDueInputError(undefined);
    const saved = await edit.submit({ title, owner_id: ownerId || null, due_date: dueDate || null, status });
    if (saved) onSaved(saved);
  }

  return (
    <form className="card" data-testid="edit-action-form" noValidate onSubmit={onSubmit} aria-label={`Edit ${action.title}`}>
      {edit.saveError && (
        <div className="error-banner" data-testid="form-error" role="alert">
          {edit.saveError}
        </div>
      )}
      {peopleError && (
        <div className="error-banner" data-testid="people-error" role="alert">
          Could not load owners: {peopleError}
        </div>
      )}
      <div className="field">
        <label className="field__label" htmlFor={`edit-title-${action.id}`}>Description</label>
        <input
          id={`edit-title-${action.id}`}
          className="field__input"
          data-testid="edit-title-input"
          type="text"
          aria-required="true"
          aria-invalid={invalid(titleError)}
          aria-describedby={describedBy("edit-title-error", titleError)}
          value={title}
          onChange={(e) => setTitle(e.target.value)}
        />
        <FieldError id="edit-title-error" message={titleError} />
      </div>
      <div className="field">
        <label className="field__label" htmlFor={`edit-owner-${action.id}`}>Owner</label>
        <select
          id={`edit-owner-${action.id}`}
          className="owner-select"
          data-testid="edit-owner-select"
          aria-invalid={invalid(ownerError)}
          aria-describedby={describedBy("edit-owner-error", ownerError)}
          value={ownerId}
          onChange={(e) => setOwnerId(e.target.value)}
        >
          <option value="">Unassigned</option>
          {departedOwner && <option value={departedOwner.id}>{departedOwner.label}</option>}
          {people.map((p) => (
            <option key={p.id} value={p.id}>
              {p.name}
            </option>
          ))}
        </select>
        <FieldError id="edit-owner-error" message={ownerError} />
      </div>
      <div className="field">
        <label className="field__label" htmlFor={`edit-due-${action.id}`}>Due date</label>
        <input
          id={`edit-due-${action.id}`}
          className="field__input"
          data-testid="edit-due-input"
          type="date"
          ref={dueRef}
          aria-invalid={invalid(dueError)}
          aria-describedby={describedBy("edit-due-error", dueError)}
          value={dueDate}
          onChange={(e) => setDueDate(e.target.value)}
        />
        <FieldError id="edit-due-error" message={dueError} />
      </div>
      <div className="field">
        <label className="field__label" htmlFor={`edit-status-${action.id}`}>Status</label>
        <select
          id={`edit-status-${action.id}`}
          className="status-select"
          data-testid="edit-status-select"
          value={status}
          onChange={(e) => setStatus(e.target.value)}
        >
          {ACTION_STATUSES.map((s) => (
            <option key={s} value={s}>
              {s}
            </option>
          ))}
        </select>
      </div>
      <button className="btn btn--primary" data-testid="edit-action-save" type="submit" disabled={edit.saving}>
        {edit.saving ? "Saving..." : "Save"}
      </button>{" "}
      <button className="btn btn--secondary" data-testid="edit-action-cancel" type="button" onClick={onCancel}>
        Cancel
      </button>
      <div aria-live="polite">
        {edit.saved && (
          <div className="toast toast--success" data-testid="toast-success" role="status">
            Changes saved.
          </div>
        )}
        {edit.saveError && (
          <div className="toast toast--error" data-testid="toast-error" role="status">
            {edit.saveError}
          </div>
        )}
      </div>
    </form>
  );
}
