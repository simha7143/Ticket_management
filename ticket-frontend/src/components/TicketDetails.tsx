import { useCallback, useEffect, useState } from "react";
import { getTicketById, updateTicket } from "../services/ticketApi";
import type { Ticket, TicketStatus, User } from "../types/ticket";
import { CommentSection } from "./CommentSection";
import { ErrorMessage } from "./ErrorMessage";
import { Loading } from "./Loading";
import { StatusBadge } from "./StatusBadge";
import { isTicketOverdue } from "../utils/sla";

const kolkataDateTimeFormatter = new Intl.DateTimeFormat("en-IN", {
  day: "2-digit",
  month: "short",
  year: "numeric",
  hour: "2-digit",
  minute: "2-digit",
  timeZone: "Asia/Kolkata",
  timeZoneName: "short",
});

function formatDateTime(value: string): string {
  return kolkataDateTimeFormatter.format(new Date(value));
}

interface TicketDetailsProps {
  ticketId: number;
  initialTicket: Ticket;
  users: User[];
  onBack: () => void;
  onTicketUpdated: (ticket: Ticket) => void;
}

export function TicketDetails({
  ticketId,
  initialTicket,
  users,
  onBack,
  onTicketUpdated,
}: TicketDetailsProps) {
  const [ticket, setTicket] = useState<Ticket>(initialTicket);
  const [isLoading, setIsLoading] = useState(true);
  const [loadError, setLoadError] = useState<string | null>(null);

  const [selectedStatus, setSelectedStatus] = useState<TicketStatus>(
    initialTicket.status
  );
  const [isUpdatingStatus, setIsUpdatingStatus] = useState(false);
  const [statusError, setStatusError] = useState<string | null>(null);
  const [statusSuccess, setStatusSuccess] = useState<string | null>(null);

  const owner = users.find((u) => u.id === ticket.user_id);

  const fetchDetails = useCallback(async () => {
    setIsLoading(true);
    setLoadError(null);
    try {
      const fresh = await getTicketById(ticketId);
      setTicket(fresh);
      setSelectedStatus(fresh.status);
    } catch (err) {
      setLoadError(
        err instanceof Error ? err.message : "Failed to load ticket details."
      );
    } finally {
      setIsLoading(false);
    }
  }, [ticketId]);

  useEffect(() => {
    void fetchDetails();
  }, [fetchDetails]);

  const handleStatusUpdate = async () => {
    setStatusError(null);
    setStatusSuccess(null);
    setIsUpdatingStatus(true);
    try {
      const updated = await updateTicket(ticket.id, { status: selectedStatus });
      setTicket(updated);
      setSelectedStatus(updated.status);
      onTicketUpdated(updated);
      setStatusSuccess(`Status updated to "${updated.status.replace("_", " ")}".`);
    } catch (err) {
      setStatusError(
        err instanceof Error ? err.message : "Failed to update ticket status."
      );
    } finally {
      setIsUpdatingStatus(false);
    }
  };

  return (
    <section aria-labelledby="ticket-details-heading">
      <div className="details-top-bar">
        <button type="button" className="btn btn-secondary" onClick={onBack}>
          ← Back to Ticket List
        </button>
      </div>

      {isLoading && <Loading message="Loading ticket details..." />}

      {!isLoading && loadError && (
        <ErrorMessage
          message={loadError}
          onRetry={() => void fetchDetails()}
        />
      )}

      {!isLoading && !loadError && (
        <article className="details-card">
          <div className="details-header">
            <div>
              <span className="ticket-id">Ticket #{ticket.id}</span>
              <h2 id="ticket-details-heading">{ticket.title}</h2>
            </div>
            <div className="badge-row">
              <StatusBadge type="status" value={ticket.status} />
              <StatusBadge type="priority" value={ticket.priority} />
              {isTicketOverdue(ticket.status, ticket.due_at) && (
                <span className="badge badge-overdue">Overdue</span>
              )}
            </div>
          </div>

          <p className="details-description">
            {ticket.description?.trim()
              ? ticket.description
              : "No description provided."}
          </p>

          <dl className="details-meta-grid">
            <div>
              <dt>Reported By</dt>
              <dd>
                {owner ? `${owner.name} (${owner.email})` : `User #${ticket.user_id}`}
              </dd>
            </div>
            <div>
              <dt>Created At</dt>
              <dd>
                <time dateTime={ticket.created_at}>
                  {formatDateTime(ticket.created_at)}
                </time>
              </dd>
            </div>
            <div>
              <dt>SLA Due Date</dt>
              <dd>
                {ticket.due_at ? (
                  <time dateTime={ticket.due_at}>
                    {formatDateTime(ticket.due_at)}
                  </time>
                ) : (
                  "Not available"
                )}
              </dd>
            </div>
          </dl>

          <div className="status-update-box">
            <label htmlFor="detail-status-select">Update Ticket Status</label>
            <div className="status-update-controls">
              <select
                id="detail-status-select"
                value={selectedStatus}
                onChange={(e) =>
                  setSelectedStatus(e.target.value as TicketStatus)
                }
                disabled={isUpdatingStatus}
              >
                <option value="open">Open</option>
                <option value="in_progress">In Progress</option>
                <option value="closed">Closed</option>
              </select>
              <button
                type="button"
                className="btn btn-primary"
                onClick={() => void handleStatusUpdate()}
                disabled={isUpdatingStatus || selectedStatus === ticket.status}
              >
                {isUpdatingStatus ? "Updating..." : "Save Status"}
              </button>
            </div>
            {statusError && <ErrorMessage message={statusError} />}
            {statusSuccess && (
              <p className="success-banner" role="status" aria-live="polite">
                {statusSuccess}
              </p>
            )}
          </div>

          <CommentSection ticketId={ticket.id} users={users} />
        </article>
      )}
    </section>
  );
}
