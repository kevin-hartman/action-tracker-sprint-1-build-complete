import { useCallback, useEffect, useState } from "react";
import { listMeetings, type Meeting } from "../api/meetings";

export type MeetingsState =
  | { status: "loading" }
  | { status: "ok"; meetings: Meeting[] }
  | { status: "error"; message: string };

export function useMeetings(): { state: MeetingsState; add: (m: Meeting) => void } {
  const [state, setState] = useState<MeetingsState>({ status: "loading" });

  useEffect(() => {
    let cancelled = false;
    listMeetings()
      .then((meetings) => !cancelled && setState({ status: "ok", meetings }))
      .catch((err: unknown) => {
        if (!cancelled) setState({ status: "error", message: err instanceof Error ? err.message : "unknown error" });
      });
    return () => {
      cancelled = true;
    };
  }, []);

  const add = useCallback((m: Meeting) => {
    setState((s) =>
      s.status === "ok" ? { status: "ok", meetings: [m, ...s.meetings.filter((x) => x.id !== m.id)] } : s,
    );
  }, []);

  return { state, add };
}
