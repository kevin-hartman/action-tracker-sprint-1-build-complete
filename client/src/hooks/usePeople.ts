import { useEffect, useState } from "react";
import { listPeople, type Person } from "../api/people";

export interface PeopleState {
  people: Person[];
  error: string | null;
  loaded: boolean;
}

// Last successfully loaded owner list, so a form opened after another (e.g. edit after add)
// offers the same choices immediately while a fresh copy loads.
let lastLoaded: Person[] | null = null;

function initialState(): PeopleState {
  return lastLoaded ? { people: lastLoaded, error: null, loaded: true } : { people: [], error: null, loaded: false };
}

// Loads the current people (the owner choices); the api/ layer does the fetch.
export function usePeople(): PeopleState {
  const [state, setState] = useState<PeopleState>(initialState);

  useEffect(() => {
    let cancelled = false;
    listPeople()
      .then((people) => {
        lastLoaded = people;
        if (!cancelled) setState({ people, error: null, loaded: true });
      })
      .catch((err: unknown) => {
        if (!cancelled) setState({ people: [], error: err instanceof Error ? err.message : "unknown error", loaded: true });
      });
    return () => {
      cancelled = true;
    };
  }, []);

  return state;
}
