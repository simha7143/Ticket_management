export type TicketStatus = "open" | "in_progress" | "closed";

export type TicketPriority = "low" | "medium" | "high" | "urgent";

export type UserRole = "employee" | "agent";

export interface User {
  id: number;
  name: string;
  email: string;
  role: UserRole;
}

export interface Ticket {
  id: number;
  title: string;
  description: string | null;
  status: TicketStatus;
  priority: TicketPriority;
  user_id: number;
  created_at: string;
  due_at: string | null;
}

export interface SlaSummary {
  total_tickets: number;
  open_tickets: number;
  closed_tickets: number;
  overdue_tickets: number;
  within_sla_tickets: number;
}

export interface TicketCreate {
  title: string;
  description?: string | null;
  status?: TicketStatus;
  priority?: TicketPriority;
}

export interface TicketUpdate {
  title?: string;
  description?: string | null;
  status?: TicketStatus;
  priority?: TicketPriority;
}

export interface Comment {
  id: number;
  content: string;
  ticket_id: number;
  user_id: number;
  created_at: string;
}

export interface CommentCreate {
  content: string;
}

export interface TicketFilterParams {
  status?: TicketStatus | "";
  priority?: TicketPriority | "";
  skip?: number;
  limit?: number;
}

export interface ApiErrorDetail {
  msg?: string;
  loc?: Array<string | number>;
}

export interface ApiErrorBody {
  type?: string;
  title?: string;
  status?: number;
  detail?: string | ApiErrorDetail[];
}
