import { useEffect, useState, type FormEvent } from "react";
import type { CreatedAction } from "../api/meetings";
import { useCreateAction } from "../hooks/useCreateAction";
import { usePeople } from "../hooks/usePeople";

export interface AddActionFormProps {
  meetingId: string;
  onAdded: (action: CreatedAction) => void;
  /** Bumped when another action on the page gives feedback, so this form's toast steps aside. */
  dismissSignal?: number;
}

function FieldError({ id, message }: { id: string; message?: string }) {
  if (!message) return null;
  return (
    <span id={id} className="field__error" data-testid={id}>
      {message}
    </span>
  );
}

const describedBy = (id: string, message?: string) => (message ? id : undefined);
const invalid = (message?: string) => (message ? "true" : undefined);

export function AddActionForm({ meetingId, onAdded, dismissSignal = 0 }: AddActionFormProps) {
  const [title, setTitle] = useState("");
  const [ownerId, setOwnerId] = useState("");
  const [dueDate, setDueDate] = useState("");
  const { people, error: peopleError } = usePeople();
  const create = useCreateAction(meetingId);
  const { dismiss } = create;
  useEffect(() => {
    if (dismissSignal) dismiss();
  }, [dismissSignal, dismiss]);
  const { title: titleError, owner_id: ownerError, due_date: dueError } = create.fieldErrors;

  async function onSubmit(e: FormEvent) {
    e.preventDefault();
    const action = await create.submit({ title, owner_id: ownerId, due_date: dueDate });
    if (action) {
      setTitle("");
      setOwnerId("");
      setDueDate("");
      onAdded(action);
    }
  }

  return (
    <form className="card" data-testid="add-action-form" noValidate onSubmit={onSubmit} aria-label="Add action item">
      {create.saveError && (
        <div className="error-banner" data-testid="form-error" role="alert">
          {create.saveError}
        </div>
      )}
      {peopleError && (
        <div className="error-banner" data-testid="people-error" role="alert">
          Could not load owners: {peopleError}
        </div>
      )}
      <div className="field">
        <label className="field__label" htmlFor="action-title">Action</label>
        <input
          id="action-title"
          className="field__input"
          data-testid="action-title-input"
          type="text"
          aria-required="true"
          aria-invalid={invalid(titleError)}
          aria-describedby={describedBy("action-title-error", titleError)}
          value={title}
          onChange={(e) => setTitle(e.target.value)}
        />
        <FieldError id="action-title-error" message={titleError} />
      </div>
      <div className="field">
        <label className="field__label" htmlFor="action-owner">Owner</label>
        <select
          id="action-owner"
          className="owner-select"
          data-testid="action-owner-select"
          aria-required="true"
          aria-invalid={invalid(ownerError)}
          aria-describedby={describedBy("action-owner-error", ownerError)}
          value={ownerId}
          onChange={(e) => setOwnerId(e.target.value)}
        >
          <option value="">Choose owner</option>
          {people.map((p) => (
            <option key={p.id} value={p.id}>
              {p.name}
            </option>
          ))}
        </select>
        <FieldError id="action-owner-error" message={ownerError} />
      </div>
      <div className="field">
        <label className="field__label" htmlFor="action-due">Due date</label>
        <input
          id="action-due"
          className="field__input"
          data-testid="action-due-input"
          type="date"
          aria-required="true"
          aria-invalid={invalid(dueError)}
          aria-describedby={describedBy("action-due-error", dueError)}
          value={dueDate}
          onChange={(e) => setDueDate(e.target.value)}
        />
        <FieldError id="action-due-error" message={dueError} />
      </div>
      <button className="btn btn--primary" data-testid="add-action-submit" type="submit" disabled={create.saving}>
        {create.saving ? "Adding..." : "Add action item"}
      </button>
      <div aria-live="polite">
        {create.created && (
          <div className="toast toast--success" data-testid="toast-success" role="status">
            Action item added.
          </div>
        )}
        {create.saveError && (
          <div className="toast toast--error" data-testid="toast-error" role="status">
            {create.saveError}
          </div>
        )}
      </div>
    </form>
  );
}
