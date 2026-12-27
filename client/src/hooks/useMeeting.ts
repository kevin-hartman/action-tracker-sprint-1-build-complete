import { useCallback, useEffect, useState } from "react";
import { getMeeting, type MeetingDetail } from "../api/meetings";

export type MeetingState =
  | { status: "loading" }
  | { status: "ok"; meeting: MeetingDetail }
  | { status: "error"; message: string };

export type MeetingResult = MeetingState & { reload: () => void };

export function useMeeting(id: string): MeetingResult {
  const [state, setState] = useState<MeetingState>({ status: "loading" });
  const [version, setVersion] = useState(0);
  const reload = useCallback(() => setVersion((v) => v + 1), []);

  useEffect(() => {
    let cancelled = false;
    if (version === 0) setState({ status: "loading" });
    getMeeting(id)
      .then((meeting) => !cancelled && setState({ status: "ok", meeting }))
      .catch((err: unknown) => {
        if (!cancelled) setState({ status: "error", message: err instanceof Error ? err.message : "unknown error" });
      });
    return () => {
      cancelled = true;
    };
  }, [id, version]);

  return { ...state, reload };
}
