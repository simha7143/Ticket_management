import { useCallback, useEffect, useState } from "react";
import { getSlaSummary } from "../services/ticketApi";
import type { SlaSummary } from "../types/ticket";
import { ErrorMessage } from "./ErrorMessage";
import { Loading } from "./Loading";

const SLA_METRICS: Array<{ label: string; key: keyof SlaSummary }> = [
  { label: "Total Tickets", key: "total_tickets" },
  { label: "Open Tickets", key: "open_tickets" },
  { label: "Closed Tickets", key: "closed_tickets" },
  { label: "Overdue Tickets", key: "overdue_tickets" },
  { label: "Within SLA Tickets", key: "within_sla_tickets" },
];

export function SlaDashboard() {
  const [summary, setSummary] = useState<SlaSummary | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const fetchSummary = useCallback(() => {
    return getSlaSummary()
      .then((result) => {
        setSummary(result);
        setError(null);
      })
      .catch((err: unknown) => {
        setError(
          err instanceof Error ? err.message : "Failed to load SLA summary."
        );
      })
      .finally(() => {
        setIsLoading(false);
      });
  }, []);

  useEffect(() => {
    void fetchSummary();
  }, [fetchSummary]);

  const handleRetry = () => {
    setIsLoading(true);
    setError(null);
    void fetchSummary();
  };

  return (
    <section aria-labelledby="sla-dashboard-heading">
      <div className="section-header">
        <div>
          <h2 id="sla-dashboard-heading">SLA Dashboard</h2>
          <p className="section-subtitle">
            Summary of ticket volume and SLA status.
          </p>
        </div>
      </div>

      {isLoading && <Loading message="Loading SLA summary..." />}
      {!isLoading && error && (
        <ErrorMessage message={error} onRetry={handleRetry} />
      )}
      {!isLoading && !error && summary && (
        <div className="stats-grid" role="group" aria-label="SLA summary metrics">
          {SLA_METRICS.map(({ label, key }) => (
            <div className="stat-card" key={key}>
              <span className="stat-label">{label}</span>
              <strong className="stat-value">{summary[key]}</strong>
            </div>
          ))}
        </div>
      )}
    </section>
  );
}
