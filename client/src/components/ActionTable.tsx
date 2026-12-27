import type { ActionItem } from "../api/meetings";

function statusClass(status: string): string {
  return `badge badge--${status.replace(/[\s_]+/g, "-")}`;
}

function Muted({ children }: { children: string }) {
  return <span className="muted-value">{children}</span>;
}

export function ActionTable({ actions }: { actions: ActionItem[] }) {
  return (
    <table className="action-table" data-testid="action-table">
      <thead>
        <tr>
          <th scope="col">Action</th>
          <th scope="col">Owner</th>
          <th scope="col">Due</th>
          <th scope="col">Status</th>
        </tr>
      </thead>
      <tbody>
        {actions.map((a) => (
          <tr key={a.id} data-testid="action-row">
            <td data-testid="action-title">{a.title}</td>
            <td data-testid="action-owner">{a.owner_name ?? <Muted>Unassigned</Muted>}</td>
            <td className="action-table__date" data-testid="action-due">
              {a.due_date ?? <Muted>No due date</Muted>}
            </td>
            <td data-testid="action-status">
              <span className={statusClass(a.status)}>{a.status}</span>
            </td>
          </tr>
        ))}
      </tbody>
    </table>
  );
}
