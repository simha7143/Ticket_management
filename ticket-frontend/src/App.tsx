import { useCallback, useEffect, useState } from "react";
import "./App.css";
import { AuthForm } from "./components/AuthForm";
import { SlaDashboard } from "./components/SlaDashboard";
import { TicketDetails } from "./components/TicketDetails";
import { TicketForm } from "./components/TicketForm";
import { TicketList } from "./components/TicketList";
import { getTickets, getUsers, setAccessToken } from "./services/ticketApi";
import type { Ticket, User } from "./types/ticket";

type ActiveView = "list" | "create" | "details" | "sla";

export default function App() {
  const [activeView, setActiveView] = useState<ActiveView>("list");
  const [selectedTicket, setSelectedTicket] = useState<Ticket | null>(null);
  const [users, setUsers] = useState<User[]>([]);
  const [currentUser, setCurrentUser] = useState<User | null>(null);
  const [allTickets, setAllTickets] = useState<Ticket[]>([]);
  const [refreshKey, setRefreshKey] = useState(0);

  const loadSummaryData = useCallback(async () => {
    if (!currentUser) {
      return;
    }

    try {
      const [usersData, ticketsData] = await Promise.all([
        currentUser.role === "agent" ? getUsers() : Promise.resolve([currentUser]),
        getTickets({ skip: 0, limit: 100 }),
      ]);
      setUsers(usersData);
      setAllTickets(ticketsData);
    } catch {
      // Errors are surfaced by the active view components.
    }
  }, [currentUser]);

  useEffect(() => {
    if (!currentUser) {
      return;
    }
    void loadSummaryData();
  }, [currentUser, loadSummaryData, refreshKey]);

  const handleAuthenticated = (session: { accessToken: string; user: User }) => {
    setAccessToken(session.accessToken);
    setCurrentUser(session.user);
  };

  const handleSignOut = () => {
    setAccessToken(null);
    setCurrentUser(null);
    setUsers([]);
    setAllTickets([]);
    setSelectedTicket(null);
    setActiveView("list");
  };

  const handleTicketsLoaded = useCallback(
    (tickets: Ticket[], isFiltered: boolean) => {
      if (!isFiltered) {
        setAllTickets(tickets);
      }
    },
    []
  );

  const handleSelectTicket = (ticket: Ticket) => {
    setSelectedTicket(ticket);
    setActiveView("details");
  };

  const handleTicketCreated = () => {
    setRefreshKey((prev) => prev + 1);
    setActiveView("list");
  };

  const handleTicketUpdated = (updated: Ticket) => {
    setSelectedTicket(updated);
    setRefreshKey((prev) => prev + 1);
  };

  const openCount = allTickets.filter((t) => t.status === "open").length;
  const inProgressCount = allTickets.filter(
    (t) => t.status === "in_progress"
  ).length;
  const closedCount = allTickets.filter((t) => t.status === "closed").length;

  if (!currentUser) {
    return (
      <div className="app-shell">
        <header className="app-header">
          <div className="header-inner">
            <div>
              <h1>Ticket Management System</h1>
              <p className="header-subtitle">Sign in to manage your support tickets</p>
            </div>
          </div>
        </header>
        <main className="app-main">
          <AuthForm onAuthenticated={handleAuthenticated} />
        </main>
      </div>
    );
  }

  return (
    <div className="app-shell">
      <header className="app-header">
        <div className="header-inner">
          <div>
            <h1>Ticket Management System</h1>
            <p className="header-subtitle">
              Track, filter, and resolve support tickets
            </p>
          </div>

          <nav className="primary-nav" aria-label="Primary navigation">
            <button
              type="button"
              className={`nav-btn ${activeView === "list" ? "active" : ""}`}
              aria-current={activeView === "list" ? "page" : undefined}
              onClick={() => setActiveView("list")}
            >
              Ticket List
            </button>
            <button
              type="button"
              className={`nav-btn ${activeView === "create" ? "active" : ""}`}
              aria-current={activeView === "create" ? "page" : undefined}
              onClick={() => setActiveView("create")}
            >
              Create Ticket
            </button>
            <button
              type="button"
              className={`nav-btn ${activeView === "sla" ? "active" : ""}`}
              aria-current={activeView === "sla" ? "page" : undefined}
              onClick={() => setActiveView("sla")}
            >
              SLA Dashboard
            </button>
            <span className="signed-in-user">
              {currentUser.name} · {currentUser.role}
            </span>
            <button type="button" className="nav-btn" onClick={handleSignOut}>
              Sign out
            </button>
          </nav>
        </div>
      </header>

      <main className="app-main">
        <section className="stats-grid" aria-label="Ticket summary">
          <div className="stat-card">
            <span className="stat-label">Total Tickets</span>
            <strong className="stat-value">{allTickets.length}</strong>
          </div>
          <div className="stat-card">
            <span className="stat-label">Open</span>
            <strong className="stat-value stat-open">{openCount}</strong>
          </div>
          <div className="stat-card">
            <span className="stat-label">In Progress</span>
            <strong className="stat-value stat-progress">
              {inProgressCount}
            </strong>
          </div>
          <div className="stat-card">
            <span className="stat-label">Closed</span>
            <strong className="stat-value stat-closed">{closedCount}</strong>
          </div>
        </section>

        {activeView === "list" && (
          <TicketList
            users={users}
            refreshKey={refreshKey}
            onSelectTicket={handleSelectTicket}
            onTicketsLoaded={handleTicketsLoaded}
            onCreateClick={() => setActiveView("create")}
          />
        )}

        {activeView === "sla" && <SlaDashboard />}

        {activeView === "create" && (
          <TicketForm
            onCreated={handleTicketCreated}
            onCancel={() => setActiveView("list")}
          />
        )}

        {activeView === "details" && selectedTicket && (
          <TicketDetails
            ticketId={selectedTicket.id}
            initialTicket={selectedTicket}
            users={users}
            onBack={() => setActiveView("list")}
            onTicketUpdated={handleTicketUpdated}
          />
        )}
      </main>
    </div>
  );
}
