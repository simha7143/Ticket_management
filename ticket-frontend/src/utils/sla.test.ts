import { describe, expect, it } from "vitest";
import { isTicketOverdue } from "./sla";

describe("isTicketOverdue", () => {
  const dueAt = new Date(5000).toISOString();

  it("marks an active ticket overdue only after its due time", () => {
    expect(isTicketOverdue("open", dueAt, 4999)).toBe(false);
    expect(isTicketOverdue("open", dueAt, 5000)).toBe(false);
    expect(isTicketOverdue("open", dueAt, 5001)).toBe(true);
    expect(isTicketOverdue("in_progress", dueAt, 5001)).toBe(true);
  });

  it("does not mark closed tickets or tickets without a due date overdue", () => {
    expect(isTicketOverdue("closed", dueAt, 5001)).toBe(false);
    expect(isTicketOverdue("open", null, 5001)).toBe(false);
  });
});
