import { useEffect, useState } from "react";
import { getMeeting, type MeetingDetail } from "../api/meetings";

export type MeetingState =
  | { status: "loading" }
  | { status: "ok"; meeting: MeetingDetail }
  | { status: "error"; message: string };

export function useMeeting(id: string): MeetingState {
  const [state, setState] = useState<MeetingState>({ status: "loading" });

  useEffect(() => {
    let cancelled = false;
    setState({ status: "loading" });
    getMeeting(id)
      .then((meeting) => !cancelled && setState({ status: "ok", meeting }))
      .catch((err: unknown) => {
        if (!cancelled) setState({ status: "error", message: err instanceof Error ? err.message : "unknown error" });
      });
    return () => {
      cancelled = true;
    };
  }, [id]);

  return state;
}
