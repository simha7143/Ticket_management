import type { TicketPriority, TicketStatus } from "../types/ticket";

interface StatusBadgeProps {
  type: "status" | "priority";
  value: TicketStatus | TicketPriority;
}

const STATUS_LABELS: Record<TicketStatus, string> = {
  open: "Open",
  in_progress: "In Progress",
  closed: "Closed",
};

const PRIORITY_LABELS: Record<TicketPriority, string> = {
  low: "Low",
  medium: "Medium",
  high: "High",
  urgent: "Urgent",
};

export function StatusBadge({ type, value }: StatusBadgeProps) {
  const label =
    type === "status"
      ? STATUS_LABELS[value as TicketStatus] ?? value
      : PRIORITY_LABELS[value as TicketPriority] ?? value;

  return (
    <span className={`badge badge-${type}-${value}`}>
      {type === "priority" ? `Priority: ${label}` : label}
    </span>
  );
}
