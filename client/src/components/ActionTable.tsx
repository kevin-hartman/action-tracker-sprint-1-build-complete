import type { ActionItem } from "../api/meetings";
import { ActionRow } from "./ActionRow";

export interface ActionTableProps {
  actions: ActionItem[];
  onStatusSaved?: () => void;
}

export function ActionTable({ actions, onStatusSaved }: ActionTableProps) {
  return (
    <table className="action-table" data-testid="action-table">
      <thead>
        <tr>
          <th scope="col">Action</th>
          <th scope="col">Owner</th>
          <th scope="col">Due</th>
          <th scope="col">Status</th>
          <th scope="col">Edit</th>
        </tr>
      </thead>
      <tbody>
        {actions.map((a) => (
          <ActionRow key={a.id} action={a} onStatusSaved={onStatusSaved} />
        ))}
      </tbody>
    </table>
  );
}
