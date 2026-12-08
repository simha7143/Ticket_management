import { randomUUID } from "node:crypto";
import { expect, test, type Page } from "@playwright/test";

const username = process.env.E2E_USERNAME;
const password = process.env.E2E_PASSWORD;
const apiBaseUrl =
  process.env.E2E_API_URL ??
  process.env.VITE_API_BASE_URL ??
  "http://127.0.0.1:8000";
const otherUsername = process.env.E2E_OTHER_USERNAME;
const otherPassword = process.env.E2E_OTHER_PASSWORD;

async function signIn(page: Page): Promise<void> {
  await page.goto("/");
  await page.getByLabel("Name or email").fill(username!);
  await page.getByLabel("Password").fill(password!);

  const loginResponsePromise = page.waitForResponse((response) => {
    const requestUrl = new URL(response.url());
    return (
      requestUrl.pathname === "/token" &&
      response.request().method() === "POST"
    );
  });

  await page.getByRole("button", { name: "Sign in" }).click();
  const loginResponse = await loginResponsePromise;
  expect(loginResponse.ok()).toBeTruthy();
  await expect(page.getByRole("button", { name: "Sign out" })).toBeVisible();
  await expect(
    page.getByRole("navigation", { name: "Primary navigation" })
  ).toContainText("· employee");
}

test.describe("QA collaboration", () => {
  test("login page, invalid credentials, and valid credentials", async ({ page }) => {
    await page.goto("/");
    await expect(
      page.getByRole("heading", { name: "Sign in" })
    ).toBeVisible();
    await expect(page.getByLabel("Name or email")).toBeVisible();
    await expect(page.getByLabel("Password")).toBeVisible();

    if (!username || !password) {
      test.skip(
        true,
        "Set E2E_USERNAME and E2E_PASSWORD to test valid credentials."
      );
    }

    await page.getByLabel("Name or email").fill(
      `qa-invalid-${randomUUID()}@example.com`
    );
    await page.getByLabel("Password").fill(randomUUID());
    const invalidLoginResponsePromise = page.waitForResponse((response) => {
      const requestUrl = new URL(response.url());
      return (
        requestUrl.pathname === "/token" &&
        response.request().method() === "POST"
      );
    });
    await page.getByRole("button", { name: "Sign in" }).click();
    const invalidLoginResponse = await invalidLoginResponsePromise;
    expect(invalidLoginResponse.status()).toBe(401);
    await expect(page.getByText("Incorrect username or password")).toBeVisible();

    await signIn(page);
    await expect(
      page.getByRole("heading", { name: "Ticket Management System" })
    ).toBeVisible();
    await expect(page.getByRole("button", { name: "Sign out" })).toBeVisible();
  });

  test("employee can create a ticket", async ({ page, request }) => {
    if (!username || !password) {
      test.skip(
        true,
        "Set E2E_USERNAME and E2E_PASSWORD to test ticket creation."
      );
    }

    let createdTicketId: number | null = null;

    try {
      await signIn(page);
      await page
        .getByRole("banner")
        .getByRole("button", { name: "Create Ticket", exact: true })
        .click();

      await page
        .getByRole("main")
        .locator("form")
        .getByRole("button", { name: "Create Ticket" })
        .click();
      await expect(page.getByText("Title is required.", { exact: true })).toBeVisible();

      const ticketTitle = `QA ticket ${randomUUID()}`;
      await page.getByLabel("Title").fill(ticketTitle);
      await page
        .getByLabel("Description")
        .fill("Created by the QA collaboration Playwright test.");
      await page.getByLabel("Priority").selectOption("high");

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
      const createdTicket = (await createResponse.json()) as {
        id: number;
        priority: "low" | "medium" | "high" | "urgent";
      };
      expect(createdTicket.priority).toBe("high");
      createdTicketId = createdTicket.id;

      const ticketCard = page
        .getByRole("article")
        .filter({ has: page.getByRole("heading", { name: ticketTitle }) });
      await expect(ticketCard).toBeVisible();
      await expect(
        ticketCard.getByText("Priority: High", { exact: true })
      ).toBeVisible();
    } finally {
      if (createdTicketId !== null) {
        const tokenResponse = await request.post(`${apiBaseUrl}/token`, {
          form: { username: username!, password: password! },
        });
        expect(tokenResponse.ok()).toBeTruthy();
        const token = (await tokenResponse.json()) as { access_token: string };
        const deleteResponse = await request.delete(
          `${apiBaseUrl}/tickets/${createdTicketId}`,
          { headers: { Authorization: `Bearer ${token.access_token}` } }
        );
        expect(deleteResponse.status()).toBe(204);
      }
    }
  });

  test("employee can update and close an existing ticket", async ({
    page,
    request,
  }) => {
    if (!username || !password) {
      test.skip(
        true,
        "Set E2E_USERNAME and E2E_PASSWORD to test ticket updates."
      );
    }

    let ticketId: number | null = null;

    try {
      const tokenResponse = await request.post(`${apiBaseUrl}/token`, {
        form: { username: username!, password: password! },
      });
      expect(tokenResponse.ok()).toBeTruthy();
      const token = (await tokenResponse.json()) as { access_token: string };

      const createResponse = await request.post(`${apiBaseUrl}/tickets`, {
        headers: { Authorization: `Bearer ${token.access_token}` },
        data: {
          title: `QA close ticket ${randomUUID()}`,
          description: "Created for the QA close-ticket Playwright test.",
          status: "open",
          priority: "medium",
        },
      });
      expect(createResponse.ok()).toBeTruthy();
      const createdTicket = (await createResponse.json()) as {
        id: number;
        title: string;
      };
      ticketId = createdTicket.id;

      await signIn(page);
      const ticketCard = page
        .getByRole("article")
        .filter({ has: page.getByRole("heading", { name: createdTicket.title }) });
      await ticketCard.getByRole("button", { name: "View Details" }).click();

      await page.getByLabel("Update Ticket Status").selectOption("closed");
      const updateResponsePromise = page.waitForResponse((response) => {
        const requestUrl = new URL(response.url());
        return (
          requestUrl.pathname === `/tickets/${ticketId}` &&
          response.request().method() === "PATCH"
        );
      });
      await page.getByRole("button", { name: "Save Status" }).click();
      const updateResponse = await updateResponsePromise;
      expect(updateResponse.status()).toBe(200);
      const updatedTicket = (await updateResponse.json()) as {
        status: string;
      };
      expect(updatedTicket.status).toBe("closed");
      await expect(
        page.locator(".details-header").getByText("Closed", { exact: true })
      ).toBeVisible();

      if (otherUsername && otherPassword) {
        const otherLoginResponse = await request.post(`${apiBaseUrl}/token`, {
          form: { username: otherUsername, password: otherPassword },
        });
        expect(otherLoginResponse.ok()).toBeTruthy();
        const otherToken = (await otherLoginResponse.json()) as {
          access_token: string;
        };

        const unauthorizedUpdate = await request.patch(
          `${apiBaseUrl}/tickets/${ticketId}`,
          {
            headers: { Authorization: `Bearer ${otherToken.access_token}` },
            data: { status: "in_progress" },
          }
        );
        expect(unauthorizedUpdate.status()).toBe(403);
      }
    } finally {
      if (ticketId !== null) {
        const tokenResponse = await request.post(`${apiBaseUrl}/token`, {
          form: { username: username!, password: password! },
        });
        expect(tokenResponse.ok()).toBeTruthy();
        const token = (await tokenResponse.json()) as { access_token: string };
        const deleteResponse = await request.delete(
          `${apiBaseUrl}/tickets/${ticketId}`,
          { headers: { Authorization: `Bearer ${token.access_token}` } }
        );
        expect(deleteResponse.status()).toBe(204);
      }
    }
  });
});
