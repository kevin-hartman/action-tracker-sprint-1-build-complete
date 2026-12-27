import { useState, type FormEvent } from "react";
import type { Meeting } from "../api/meetings";
import { useCreateMeeting } from "../hooks/useCreateMeeting";

export interface CreateMeetingFormProps {
  onCreated: (meeting: Meeting) => void;
  defaultTitle?: string;
  defaultDate?: string;
  /** Initial save-failure message (renders the failure state directly). */
  saveError?: string;
}

export function CreateMeetingForm({ onCreated, defaultTitle = "", defaultDate = "", saveError }: CreateMeetingFormProps) {
  const [title, setTitle] = useState(defaultTitle);
  const [date, setDate] = useState(defaultDate);
  const create = useCreateMeeting(saveError ?? null);
  const { title: titleError, date: dateError } = create.fieldErrors;

  async function onSubmit(e: FormEvent) {
    e.preventDefault();
    const meeting = await create.submit({ title, date });
    if (meeting) {
      setTitle("");
      setDate("");
      onCreated(meeting);
    }
  }

  return (
    <form className="card" data-testid="create-meeting-form" noValidate onSubmit={onSubmit} aria-label="Create meeting">
      {create.saveError && (
        <div className="error-banner" data-testid="form-error" role="alert">
          {create.saveError}
        </div>
      )}
      <div className="field">
        <label className="field__label" htmlFor="meeting-title">Title</label>
        <input
          id="meeting-title"
          className="field__input"
          data-testid="meeting-title-input"
          type="text"
          aria-required="true"
          aria-invalid={titleError ? "true" : undefined}
          aria-describedby={titleError ? "meeting-title-error" : undefined}
          value={title}
          onChange={(e) => setTitle(e.target.value)}
        />
        {titleError && (
          <span id="meeting-title-error" className="field__error" data-testid="meeting-title-error">
            {titleError}
          </span>
        )}
      </div>
      <div className="field">
        <label className="field__label" htmlFor="meeting-date">Date</label>
        <input
          id="meeting-date"
          className="field__input"
          data-testid="meeting-date-input"
          type="date"
          aria-required="true"
          aria-invalid={dateError ? "true" : undefined}
          aria-describedby={dateError ? "meeting-date-error" : undefined}
          value={date}
          onChange={(e) => setDate(e.target.value)}
        />
        {dateError && (
          <span id="meeting-date-error" className="field__error" data-testid="meeting-date-error">
            {dateError}
          </span>
        )}
      </div>
      <button className="btn btn--primary" data-testid="create-meeting-submit" type="submit" disabled={create.saving}>
        {create.saving ? "Saving..." : "Create meeting"}
      </button>
      <div aria-live="polite">
        {create.created && (
          <div className="toast toast--success" data-testid="toast-success" role="status">
            Meeting created.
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
