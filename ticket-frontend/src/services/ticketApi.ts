import type {
  ApiErrorBody,
  Comment,
  CommentCreate,
  Ticket,
  TicketCreate,
  TicketFilterParams,
  TicketUpdate,
  User,
  SlaSummary,
} from "../types/ticket";

const API_BASE_URL = (
  import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000"
).replace(/\/+$/, "");

let accessToken: string | null = null;

export function setAccessToken(token: string | null): void {
  accessToken = token;
}

export class ApiRequestError extends Error {
  status: number;

  constructor(message: string, status = 0) {
    super(message);
    this.name = "ApiRequestError";
    this.status = status;
  }
}

async function parseErrorMessage(response: Response): Promise<string> {
  try {
    const text = await response.text();
    if (!text) {
      return `Request failed with status ${response.status}`;
    }
    const parsed = JSON.parse(text) as ApiErrorBody;
    if (typeof parsed.detail === "string" && parsed.detail.trim().length > 0) {
      return parsed.detail;
    }
    if (Array.isArray(parsed.detail) && parsed.detail.length > 0) {
      const messages = parsed.detail
        .map((item) => item.msg)
        .filter((msg): msg is string => Boolean(msg));
      if (messages.length > 0) {
        return messages.join("; ");
      }
    }
    if (parsed.title) {
      return `${parsed.title} (${response.status})`;
    }
    return `Request failed with status ${response.status}`;
  } catch {
    return `Request failed with status ${response.status}`;
  }
}

async function requestJson<T>(path: string, init?: RequestInit): Promise<T> {
  let response: Response;
  try {
    response = await fetch(`${API_BASE_URL}${path}`, {
      ...init,
      headers: {
        "Content-Type": "application/json",
        ...(accessToken ? { Authorization: `Bearer ${accessToken}` } : {}),
        ...init?.headers,
      },
    });
  } catch {
    throw new ApiRequestError(
      `Unable to reach the Ticket Management API at ${API_BASE_URL}. Please ensure the FastAPI server is running.`,
      0
    );
  }

  if (!response.ok) {
    const message = await parseErrorMessage(response);
    throw new ApiRequestError(message, response.status);
  }

  if (response.status === 204) {
    return undefined as T;
  }

  try {
    return (await response.json()) as T;
  } catch {
    throw new ApiRequestError(
      "Received an invalid JSON response from the server.",
      response.status
    );
  }
}

export function getUsers(): Promise<User[]> {
  return requestJson<User[]>("/users");
}

export function getCurrentUser(): Promise<User> {
  return requestJson<User>("/users/me");
}

export function getSlaSummary(): Promise<SlaSummary> {
  return requestJson<SlaSummary>("/dashboard/sla-summary");
}

export async function authenticateUser(
  username: string,
  password: string
): Promise<{ accessToken: string; user: User }> {
  const form = new URLSearchParams({ username, password });
  const token = await requestJson<{ access_token: string }>("/token", {
    method: "POST",
    headers: { "Content-Type": "application/x-www-form-urlencoded" },
    body: form.toString(),
  });
  setAccessToken(token.access_token);

  try {
    const user = await getCurrentUser();
    return { accessToken: token.access_token, user };
  } catch (error) {
    setAccessToken(null);
    throw error;
  }
}

export async function registerUser(payload: {
  name: string;
  email: string;
  password: string;
}): Promise<{ accessToken: string; user: User }> {
  await requestJson<User>("/register", {
    method: "POST",
    body: JSON.stringify(payload),
  });
  return authenticateUser(payload.email, payload.password);
}

export function getTickets(params: TicketFilterParams = {}): Promise<Ticket[]> {
  const query = new URLSearchParams();
  if (params.status) {
    query.set("status", params.status);
  }
  if (params.priority) {
    query.set("priority", params.priority);
  }
  if (typeof params.skip === "number") {
    query.set("skip", String(params.skip));
  }
  if (typeof params.limit === "number") {
    query.set("limit", String(params.limit));
  }

  const queryString = query.toString();
  return requestJson<Ticket[]>(
    queryString ? `/tickets?${queryString}` : "/tickets"
  );
}

export function getTicketById(ticketId: number): Promise<Ticket> {
  return requestJson<Ticket>(`/tickets/${ticketId}`);
}

export function createTicket(payload: TicketCreate): Promise<Ticket> {
  return requestJson<Ticket>("/tickets", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export function updateTicket(
  ticketId: number,
  payload: TicketUpdate
): Promise<Ticket> {
  return requestJson<Ticket>(`/tickets/${ticketId}`, {
    method: "PATCH",
    body: JSON.stringify(payload),
  });
}

export function deleteTicket(ticketId: number): Promise<void> {
  return requestJson<void>(`/tickets/${ticketId}`, {
    method: "DELETE",
  });
}

export function getTicketComments(ticketId: number): Promise<Comment[]> {
  return requestJson<Comment[]>(`/tickets/${ticketId}/comments`);
}

export function createComment(
  ticketId: number,
  payload: CommentCreate
): Promise<Comment> {
  return requestJson<Comment>(`/tickets/${ticketId}/comments`, {
    method: "POST",
    body: JSON.stringify(payload),
  });
}
