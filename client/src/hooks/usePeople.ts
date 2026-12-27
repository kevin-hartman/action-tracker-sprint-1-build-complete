import { useEffect, useState } from "react";
import { listPeople, type Person } from "../api/people";

export interface PeopleState {
  people: Person[];
  error: string | null;
}

// Loads the current people (the owner choices); the api/ layer does the fetch.
export function usePeople(): PeopleState {
  const [state, setState] = useState<PeopleState>({ people: [], error: null });

  useEffect(() => {
    let cancelled = false;
    listPeople()
      .then((people) => !cancelled && setState({ people, error: null }))
      .catch((err: unknown) => {
        if (!cancelled) setState({ people: [], error: err instanceof Error ? err.message : "unknown error" });
      });
    return () => {
      cancelled = true;
    };
  }, []);

  return state;
}
