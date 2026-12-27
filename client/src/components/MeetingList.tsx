import { Link } from "react-router-dom";
import type { Meeting } from "../api/meetings";

export function MeetingList({ meetings }: { meetings: Meeting[] }) {
  if (meetings.length === 0) {
    return (
      <div className="empty-state" data-testid="meetings-empty">
        <p className="empty-state__title">No meetings yet</p>
        <p>Create your first meeting above.</p>
      </div>
    );
  }
  return (
    <ul className="meeting-list" data-testid="meeting-list">
      {meetings.map((m) => (
        <li key={m.id} className="meeting-list__row" data-testid="meeting-row">
          <Link className="meeting-list__title" to={`/meetings/${m.id}`} data-testid="meeting-link">
            {m.title}
          </Link>
          <span className="meeting-list__date">{m.date}</span>
        </li>
      ))}
    </ul>
  );
}
