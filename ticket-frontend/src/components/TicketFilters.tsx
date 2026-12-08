import type { TicketPriority, TicketStatus } from "../types/ticket";

interface TicketFiltersProps {
  status: TicketStatus | "";
  priority: TicketPriority | "";
  onStatusChange: (status: TicketStatus | "") => void;
  onPriorityChange: (priority: TicketPriority | "") => void;
  onReset: () => void;
}

export function TicketFilters({
  status,
  priority,
  onStatusChange,
  onPriorityChange,
  onReset,
}: TicketFiltersProps) {
  const hasFilters = status !== "" || priority !== "";

  return (
    <section className="filters-bar" aria-label="Ticket filters">
      <div className="filter-group">
        <label htmlFor="filter-status">Status</label>
        <select
          id="filter-status"
          value={status}
          onChange={(e) => onStatusChange(e.target.value as TicketStatus | "")}
        >
          <option value="">All Tickets</option>
          <option value="open">Open</option>
          <option value="in_progress">In Progress</option>
          <option value="closed">Closed</option>
        </select>
      </div>

      <div className="filter-group">
        <label htmlFor="filter-priority">Priority</label>
        <select
          id="filter-priority"
          value={priority}
          onChange={(e) =>
            onPriorityChange(e.target.value as TicketPriority | "")
          }
        >
          <option value="">All Priorities</option>
          <option value="low">Low</option>
          <option value="medium">Medium</option>
          <option value="high">High</option>
          <option value="urgent">Urgent</option>
        </select>
      </div>

      {hasFilters && (
        <button
          type="button"
          className="btn btn-secondary filter-reset-btn"
          onClick={onReset}
        >
          All Tickets
        </button>
      )}
    </section>
  );
}
