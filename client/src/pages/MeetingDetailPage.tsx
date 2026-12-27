import { useCallback, useState } from "react";
import { Link, useParams } from "react-router-dom";
import { ActionTable } from "../components/ActionTable";
import { AddActionForm } from "../components/AddActionForm";
import { useMeeting } from "../hooks/useMeeting";

export function MeetingDetailPage() {
  const { id = "" } = useParams();
  const state = useMeeting(id);
  const [statusSaves, setStatusSaves] = useState(0);
  const onStatusSaved = useCallback(() => setStatusSaves((n) => n + 1), []);

  return (
    <main className="page">
      <p className="page__meta">
        <Link to="/" data-testid="back-to-meetings">
          ← All meetings
        </Link>
      </p>
      {state.status === "loading" && (
        <p className="page__meta" aria-live="polite">
          Loading meeting...
        </p>
      )}
      {state.status === "error" && (
        <div className="error-banner" data-testid="error-banner" role="alert">
          Could not open this meeting: {state.message}
        </div>
      )}
      {state.status === "ok" && (
        <>
          <header className="page__header">
            <h1 className="page__title" data-testid="meeting-heading">
              {state.meeting.title}
            </h1>
            <span className="page__meta" data-testid="meeting-date">
              {state.meeting.date}
            </span>
          </header>
          <AddActionForm meetingId={state.meeting.id} onAdded={state.reload} dismissSignal={statusSaves} />
          {state.meeting.actions.length === 0 ? (
            <div className="empty-state" data-testid="actions-empty">
              <p className="empty-state__title">No actions in this meeting yet</p>
            </div>
          ) : (
            <ActionTable actions={state.meeting.actions} onStatusSaved={onStatusSaved} />
          )}
        </>
      )}
    </main>
  );
}
