import { getJson } from "./client";

export interface Person {
  id: string;
  name: string;
}

/** Current people (departed excluded): the only valid action owners. */
export function listPeople(): Promise<Person[]> {
  return getJson<Person[]>("/api/people");
}
