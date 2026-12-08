import type { Ticket, User } from "../types/ticket";
import { isTicketOverdue } from "../utils/sla";
import { StatusBadge } from "./StatusBadge";

interface TicketCardProps {
  ticket: Ticket;
  owner?: User;
  onSelect: (ticket: Ticket) => void;
}

export function TicketCard({ ticket, owner, onSelect }: TicketCardProps) {
  const createdDate = new Date(ticket.created_at).toLocaleDateString(
    undefined,
    {
      year: "numeric",
      month: "short",
      day: "numeric",
    }
  );

  return (
    <article className="ticket-card">
      <div className="ticket-card-header">
        <span className="ticket-id">Ticket #{ticket.id}</span>
        <div className="badge-row">
          <StatusBadge type="status" value={ticket.status} />
          <StatusBadge type="priority" value={ticket.priority} />
          {isTicketOverdue(ticket.status, ticket.due_at) && (
            <span className="badge badge-overdue">Overdue</span>
          )}
        </div>
      </div>

      <h3 className="ticket-title">{ticket.title}</h3>

      <p className="ticket-description">
        {ticket.description?.trim()
          ? ticket.description
          : "No description provided."}
      </p>

      <div className="ticket-card-footer">
        <div className="ticket-meta">
          <span>{owner ? owner.name : `User #${ticket.user_id}`}</span>
          <span aria-hidden="true">•</span>
          <time dateTime={ticket.created_at}>{createdDate}</time>
        </div>

        <button
          type="button"
          className="btn btn-primary btn-sm"
          onClick={() => onSelect(ticket)}
        >
          View Details
        </button>
      </div>
    </article>
  );
}
