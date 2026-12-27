import { CreateMeetingForm } from "../components/CreateMeetingForm";
import { MeetingList } from "../components/MeetingList";
import { useMeetings } from "../hooks/useMeetings";
import { useHealth } from "../hooks/useHealth";
import { StatusBadge, type BadgeTone } from "../components/StatusBadge";

export function MeetingsPage() {
  const { state, add } = useMeetings();
  const health = useHealth();
  const tone: BadgeTone = health.status === "ok" ? "ok" : health.status === "error" ? "error" : "warn";
  const label =
    health.status === "ok" ? `Backend ${health.backend}` : health.status === "error" ? "Backend unreachable" : "Checking backend...";

  return (
    <main className="page">
      <header className="page__header">
        <h1 className="page__title">Meetings</h1>
        <span className="page__meta">
          <StatusBadge tone={tone} label={label} />
        </span>
      </header>
      <CreateMeetingForm onCreated={add} />
      {state.status === "loading" && <p className="page__meta">Loading meetings...</p>}
      {state.status === "error" && (
        <div className="error-banner" data-testid="error-banner" role="alert">
          Could not load meetings: {state.message}
        </div>
      )}
      {state.status === "ok" && <MeetingList meetings={state.meetings} />}
    </main>
  );
}
