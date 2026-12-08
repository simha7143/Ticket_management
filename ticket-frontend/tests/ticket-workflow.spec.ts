import { randomUUID } from "node:crypto";
import { expect, test } from "@playwright/test";

test("employee creates, updates, and closes a ticket", async ({
  page,
  request,
}) => {
  const username = process.env.E2E_USERNAME;
  const password = process.env.E2E_PASSWORD;
  const apiBaseUrl =
    process.env.E2E_API_URL ??
    process.env.VITE_API_BASE_URL ??
    "http://127.0.0.1:8000";

  if (!username || !password) {
    throw new Error("Set E2E_USERNAME and E2E_PASSWORD to run this test.");
  }

  const ticketTitle = `Playwright E2E ${randomUUID()}`;
  let createdTicketId: number | null = null;

  try {
    await page.goto("/");

    await page.getByLabel("Name or email").fill(username);
    await page.getByLabel("Password").fill(password);
    const loginResponsePromise = page.waitForResponse((response) => {
      const requestUrl = new URL(response.url());
      return (
        requestUrl.pathname === "/token" &&
        response.request().method() === "POST"
      );
    });
    await page.getByRole("button", { name: "Sign in" }).click();
    const loginResponse = await loginResponsePromise;
    expect(
      loginResponse.ok(),
      "Sign in must succeed with an employee account from the E2E database."
    ).toBeTruthy();

    const createTicketButton = page
      .getByRole("banner")
      .getByRole("button", { name: "Create Ticket", exact: true });
    await expect(createTicketButton).toBeVisible();
    await createTicketButton.click();

    await expect(
      page.getByRole("heading", { name: "Create New Ticket" })
    ).toBeVisible();
    await page.getByLabel("Title").fill(ticketTitle);
    await page
      .getByLabel("Description")
      .fill("Ticket created by the Playwright end-to-end workflow.");
    const createResponsePromise = page.waitForResponse((response) => {
      const requestUrl = new URL(response.url());
      return (
        requestUrl.pathname === "/tickets" &&
        response.request().method() === "POST"
      );
    });
    await page
      .getByRole("main")
      .locator("form")
      .getByRole("button", { name: "Create Ticket" })
      .click();
    const createResponse = await createResponsePromise;
    expect(createResponse.ok()).toBeTruthy();
    const createdTicket = (await createResponse.json()) as { id: number };
    createdTicketId = createdTicket.id;

    const ticketCard = page
      .getByRole("article")
      .filter({ has: page.getByRole("heading", { name: ticketTitle }) });
    await expect(ticketCard).toBeVisible();
    await ticketCard.getByRole("button", { name: "View Details" }).click();
    await expect(page.getByText(`Ticket #${createdTicket.id}`)).toBeVisible();

    const statusSelect = page.getByLabel("Update Ticket Status");
    const detailsHeader = page.locator(".details-header");
    await statusSelect.selectOption("in_progress");
    await page.getByRole("button", { name: "Save Status" }).click();
    await expect(
      detailsHeader.getByText("In Progress", { exact: true })
    ).toBeVisible();

    await statusSelect.selectOption("closed");
    await page.getByRole("button", { name: "Save Status" }).click();
    await expect(detailsHeader.getByText("Closed", { exact: true })).toBeVisible();
  } finally {
    if (createdTicketId !== null) {
      const tokenResponse = await request.post(`${apiBaseUrl}/token`, {
        form: { username, password },
      });
      expect(tokenResponse.ok()).toBeTruthy();
      const token = (await tokenResponse.json()) as {
        access_token: string;
      };
      const deleteResponse = await request.delete(
        `${apiBaseUrl}/tickets/${createdTicketId}`,
        { headers: { Authorization: `Bearer ${token.access_token}` } }
      );
      expect(deleteResponse.status()).toBe(204);
    }
  }
});
