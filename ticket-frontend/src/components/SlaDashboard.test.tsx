// @vitest-environment jsdom

import { cleanup, render, screen } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";
import { getSlaSummary } from "../services/ticketApi";
import type { SlaSummary } from "../types/ticket";
import { SlaDashboard } from "./SlaDashboard";

vi.mock("../services/ticketApi", () => ({
  getSlaSummary: vi.fn(),
}));

const mockedGetSlaSummary = vi.mocked(getSlaSummary);

afterEach(() => {
  cleanup();
  vi.clearAllMocks();
});

describe("SlaDashboard", () => {
  it("renders all metrics from the SLA summary response", async () => {
    const summary: SlaSummary = {
      total_tickets: 12,
      open_tickets: 8,
      closed_tickets: 4,
      overdue_tickets: 3,
      within_sla_tickets: 5,
    };
    mockedGetSlaSummary.mockResolvedValue(summary);

    render(<SlaDashboard />);

    expect(await screen.findByText("Total Tickets")).toBeTruthy();
    expect(screen.getByText("Open Tickets")).toBeTruthy();
    expect(screen.getByText("Closed Tickets")).toBeTruthy();
    expect(screen.getByText("Overdue Tickets")).toBeTruthy();
    expect(screen.getByText("Within SLA Tickets")).toBeTruthy();
    for (const value of Object.values(summary)) {
      expect(screen.getByText(String(value))).toBeTruthy();
    }
  });

  it("shows a retryable error when the summary request fails", async () => {
    mockedGetSlaSummary.mockRejectedValue(new Error("Service unavailable"));

    render(<SlaDashboard />);

    const error = await screen.findByRole("alert");
    expect(error.textContent).toContain("Service unavailable");
    expect(screen.getByRole("button", { name: "Try Again" })).toBeTruthy();
  });
});
