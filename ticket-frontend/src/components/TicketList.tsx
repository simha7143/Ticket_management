import { useCallback, useEffect, useState } from "react";
import { getTickets } from "../services/ticketApi";
import type {
  Ticket,
  TicketPriority,
  TicketStatus,
  User,
} from "../types/ticket";
import { ErrorMessage } from "./ErrorMessage";
import { Loading } from "./Loading";
import { TicketCard } from "./TicketCard";
import { TicketFilters } from "./TicketFilters";

interface TicketListProps {
  users: User[];
  refreshKey: number;
  onSelectTicket: (ticket: Ticket) => void;
  onTicketsLoaded: (tickets: Ticket[], isFiltered: boolean) => void;
  onCreateClick: () => void;
}

export function TicketList({
  users,
  refreshKey,
  onSelectTicket,
  onTicketsLoaded,
  onCreateClick,
}: TicketListProps) {
  const [tickets, setTickets] = useState<Ticket[]>([]);
  const [statusFilter, setStatusFilter] = useState<TicketStatus | "">("");
  const [priorityFilter, setPriorityFilter] = useState<TicketPriority | "">("");
  const [isLoading, setIsLoading] = useState<boolean>(true);
  const [error, setError] = useState<string | null>(null);

  const userMap = new Map(users.map((user) => [user.id, user]));

  const fetchTickets = useCallback(async () => {
    setIsLoading(true);
    setError(null);
    try {
      const data = await getTickets({
        status: statusFilter,
        priority: priorityFilter,
        skip: 0,
        limit: 100,
      });
      setTickets(data);
      onTicketsLoaded(data, statusFilter !== "" || priorityFilter !== "");
    } catch (err) {
      setError(
        err instanceof Error ? err.message : "Failed to load tickets."
      );
    } finally {
      setIsLoading(false);
    }
  }, [statusFilter, priorityFilter, onTicketsLoaded]);

  useEffect(() => {
    void fetchTickets();
  }, [fetchTickets, refreshKey]);

  const handleResetFilters = () => {
    setStatusFilter("");
    setPriorityFilter("");
  };

  return (
    <section aria-labelledby="ticket-list-heading">
      <div className="section-header">
        <div>
          <h2 id="ticket-list-heading">Tickets</h2>
          <p className="section-subtitle">
            Browse, filter, and inspect support tickets.
          </p>
        </div>
        <button
          type="button"
          className="btn btn-primary"
          onClick={onCreateClick}
        >
          + Create Ticket
        </button>
      </div>

      <TicketFilters
        status={statusFilter}
        priority={priorityFilter}
        onStatusChange={setStatusFilter}
        onPriorityChange={setPriorityFilter}
        onReset={handleResetFilters}
      />

      {isLoading && <Loading message="Loading tickets..." />}

      {!isLoading && error && (
        <ErrorMessage message={error} onRetry={() => void fetchTickets()} />
      )}

      {!isLoading && !error && tickets.length === 0 && (
        <div className="empty-state">
          <h3>No tickets found</h3>
          <p>
            {statusFilter || priorityFilter
              ? "No tickets match the selected filters."
              : "There are no tickets yet. Create your first ticket to get started."}
          </p>
          {statusFilter || priorityFilter ? (
            <button
              type="button"
              className="btn btn-secondary"
              onClick={handleResetFilters}
            >
              Show All Tickets
            </button>
          ) : (
            <button
              type="button"
              className="btn btn-primary"
              onClick={onCreateClick}
            >
              Create Ticket
            </button>
          )}
        </div>
      )}

      {!isLoading && !error && tickets.length > 0 && (
        <div className="ticket-grid">
          {tickets.map((ticket) => (
            <TicketCard
              key={ticket.id}
              ticket={ticket}
              owner={userMap.get(ticket.user_id)}
              onSelect={onSelectTicket}
            />
          ))}
        </div>
      )}
    </section>
  );
}
