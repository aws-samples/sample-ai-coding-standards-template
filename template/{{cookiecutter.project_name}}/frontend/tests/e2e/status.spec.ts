import { test, expect } from "@playwright/test";
import {
  createTestUser,
  deleteTestUser,
  generateTestEmail,
} from "./auth.setup";
import { AUTH_MODE } from "@/modules/auth/constants";

const TEST_PASSWORD = "TestPassword123!"; // pragma: allowlist secret
const DASHBOARD_URL_PATTERN = /dashboard/;

let testEmail: string;

const authMode = process.env.VITE_AUTH_MODE;

if (!authMode) {
  throw new Error(
    'VITE_AUTH_MODE environment variable is not set. Run "npm run generate-env" first.',
  );
}

/**
 * Status Updates - Integration Testing (Native Mode Only)
 *
 * These tests validate the complete status update flow including:
 * - Authentication with AWS Cognito (native mode)
 * - API calls to AWS Lambda/API Gateway
 * - DynamoDB data persistence
 * - Real-time UI updates
 *
 * Prerequisites:
 * - AWS infrastructure must be deployed in NATIVE mode
 * - VITE_API_URL must be configured
 * - VITE_USER_POOL_ID must be configured
 *
 * Note: These tests are skipped in federated mode as they require
 * native email/password authentication.
 */
if (authMode === AUTH_MODE.NATIVE) {
  test.describe("Status Updates - Integration with AWS", () => {
    test.beforeAll(async () => {
      testEmail = generateTestEmail();
      await createTestUser(testEmail, TEST_PASSWORD);
    });

    test.afterAll(async () => {
      await deleteTestUser(testEmail);
    });

    test.beforeEach(async ({ page }) => {
      // Clear state and authenticate
      await page.context().clearCookies();
      await page.goto("/");

      // Sign in
      await page.getByLabel(/email/i).first().fill(testEmail);
      await page
        .getByLabel(/password/i)
        .first()
        .fill(TEST_PASSWORD);
      await page
        .getByRole("button", { name: /sign in/i })
        .first()
        .click();

      // Wait for dashboard
      await page.waitForURL(DASHBOARD_URL_PATTERN, { timeout: 10000 });
    });

    test.describe("End-to-End Status Updates", () => {
      test("should update status to Active and persist in AWS", async ({
        page,
      }) => {
        // Update status
        const dropdown = page.getByRole("button", { name: /current status/i });
        await dropdown.click();
        await page.getByRole("option", { name: "Active", exact: true }).click();
        await page.getByRole("button", { name: /update status/i }).click();

        // Verify success message
        await expect(page.getByText(/status updated/i).first()).toBeVisible({
          timeout: 5000,
        });

        // Verify UI reflects the change
        await expect(page.getByText("ACTIVE").nth(1)).toBeVisible();

        // Reload page to verify persistence
        await page.reload();
        await page.waitForLoadState("domcontentloaded");

        // Status should still be Active after reload (data persisted in DynamoDB)
        await expect(page.getByText("ACTIVE").nth(1)).toBeVisible();
      });

      test("should update status to Inactive and persist in AWS", async ({
        page,
      }) => {
        // Update status
        const dropdown = page.getByRole("button", { name: /current status/i });
        await dropdown.click();
        await page.getByRole("option", { name: "Inactive" }).click();
        await page.getByRole("button", { name: /update status/i }).click();

        // Verify success message
        await expect(page.getByText(/status updated/i).first()).toBeVisible({
          timeout: 5000,
        });

        // Verify UI reflects the change
        await expect(page.getByText("INACTIVE").nth(1)).toBeVisible({
          timeout: 10000,
        });

        // Reload page to verify persistence
        await page.reload();
        await page.waitForLoadState("domcontentloaded");

        // Status should still be Inactive after reload
        await expect(page.getByText("INACTIVE").nth(1)).toBeVisible();
      });

      test("should update status to Pending and persist in AWS", async ({
        page,
      }) => {
        // Update status
        const dropdown = page.getByRole("button", { name: /current status/i });
        await dropdown.click();
        await page.getByRole("option", { name: "Pending" }).click();
        await page.getByRole("button", { name: /update status/i }).click();

        // Verify success message
        await expect(page.getByText(/status updated/i).first()).toBeVisible({
          timeout: 5000,
        });

        // Verify UI reflects the change
        await expect(page.getByText("PENDING").nth(1)).toBeVisible();

        // Reload page to verify persistence
        await page.reload();
        await page.waitForLoadState("domcontentloaded");

        // Status should still be Pending after reload
        await expect(page.getByText("PENDING").nth(1)).toBeVisible();
      });
    });

    test.describe("Multiple Status Updates", () => {
      test("should handle multiple consecutive status updates", async ({
        page,
      }) => {
        const statuses = [
          { name: "Active", exact: true, display: "ACTIVE" },
          { name: "Pending", exact: false, display: "PENDING" },
          { name: "Inactive", exact: false, display: "INACTIVE" },
        ];

        for (const status of statuses) {
          // Update status
          const dropdown = page.getByRole("button", {
            name: /current status/i,
          });
          await dropdown.click();
          await page
            .getByRole("option", { name: status.name, exact: status.exact })
            .click();
          await page.getByRole("button", { name: /update status/i }).click();

          // Verify success message
          await expect(page.getByText(/status updated/i).first()).toBeVisible({
            timeout: 10000,
          });

          // Verify UI update
          await expect(page.getByText(status.display).nth(1)).toBeVisible({
            timeout: 10000,
          });

          // Wait between updates to ensure state is stable
          await page.waitForTimeout(2000);
        }

        // Reload to verify final state persisted
        await page.reload();
        await page.waitForLoadState("domcontentloaded");

        // Should show the last status (Inactive)
        await expect(page.getByText("INACTIVE").nth(1)).toBeVisible();
      });
    });

    test.describe("Cross-Session Persistence", () => {
      test("should persist status across logout and login", async ({
        page,
      }) => {
        // Update status to Active
        const dropdown = page.getByRole("button", { name: /current status/i });
        await dropdown.click();
        await page.getByRole("option", { name: "Active", exact: true }).click();
        await page.getByRole("button", { name: /update status/i }).click();

        // Wait for success
        await expect(page.getByText(/status updated/i).first()).toBeVisible({
          timeout: 5000,
        });

        // Logout
        await page.getByRole("button", { name: /sign out/i }).click();
        await page.waitForTimeout(2000);

        // Login again
        await page.goto("/");
        await page.getByLabel(/email/i).first().fill(testEmail);
        await page
          .getByLabel(/password/i)
          .first()
          .fill(TEST_PASSWORD);
        await page
          .getByRole("button", { name: /sign in/i })
          .first()
          .click();
        await page.waitForURL(DASHBOARD_URL_PATTERN, { timeout: 10000 });

        // Status should still be Active (persisted in DynamoDB)
        await expect(page.getByText("ACTIVE").nth(1)).toBeVisible();
      });

      test("should persist status in new browser tab", async ({
        context,
        page,
      }) => {
        // Update status to Pending
        const dropdown = page.getByRole("button", { name: /current status/i });
        await dropdown.click();
        await page.getByRole("option", { name: "Pending" }).click();
        await page.getByRole("button", { name: /update status/i }).click();

        // Wait for success
        await expect(page.getByText(/status updated/i).first()).toBeVisible({
          timeout: 5000,
        });

        // Open new tab and navigate to dashboard
        const newPage = await context.newPage();
        await newPage.goto("/dashboard");
        await newPage.waitForTimeout(2000);

        // Status should be Pending in new tab (same session, data from DynamoDB)
        await expect(newPage.getByText("PENDING").nth(1)).toBeVisible();

        await newPage.close();
      });
    });

    // Note: API Error Handling and Authentication Integration mock tests removed
    // These tests mock network requests and test implementation details rather than user behavior
    // Real error handling and authentication are tested through integration tests with actual AWS services
  });
}

// Skip tests if not in native mode
if (authMode !== AUTH_MODE.NATIVE) {
  test.describe("Status Updates - Skipped (Not in Native Mode)", () => {
    test("should skip status update tests in federated mode", () => {
      console.log(
        "Status update tests require native mode authentication (email/password)",
      );
    });
  });
}
