import type { TicketStatus } from "../types/ticket";

export function isTicketOverdue(
  status: TicketStatus,
  dueAt: string | null,
  now: number = Date.now()
): boolean {
  if (status === "closed" || dueAt === null) {
    return false;
  }

  const dueAtTime = Date.parse(dueAt);
  return Number.isFinite(dueAtTime) && now > dueAtTime;
}
