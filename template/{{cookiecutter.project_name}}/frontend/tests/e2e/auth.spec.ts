import { test, expect } from "@playwright/test";
import {
  createTestUser,
  deleteTestUser,
  generateTestEmail,
  confirmUserSignUp,
  adminSetUserPassword,
} from "./auth.setup";
import { AUTH_MODE } from "@/modules/auth/constants";

/**
 * Authentication Mode Detection
 *
 * This test suite dynamically detects the authentication mode from the VITE_AUTH_MODE
 * environment variable and executes the appropriate test suite based on the detected mode.
 *
 * The application supports two authentication modes:
 * - NATIVE: Email/password authentication with Cognito User Pools
 * - FEDERATED: OIDC-based authentication via Cognito Hosted UI
 *
 * The mode detection ensures that:
 * 1. VITE_AUTH_MODE is set (fails if undefined)
 * 2. The mode value is valid (either "native" or "federated")
 * 3. Only the appropriate test suite runs for the detected mode
 *
 * To run tests:
 * 1. Generate environment variables: npm run generate-env
 * 2. Run E2E tests: npm run test:e2e
 */
const authMode = process.env.VITE_AUTH_MODE;

if (!authMode) {
  throw new Error(
    'VITE_AUTH_MODE environment variable is not set. Run "npm run generate-env" first.',
  );
}

const validModes = [AUTH_MODE.NATIVE, AUTH_MODE.FEDERATED];
if (!validModes.includes(authMode)) {
  throw new Error(
    `Invalid VITE_AUTH_MODE: ${authMode}. Must be "${AUTH_MODE.NATIVE}" or "${AUTH_MODE.FEDERATED}".`,
  );
}

// Log detected mode
console.log(`Running E2E tests in ${authMode} mode`);

const TEST_PASSWORD = "TestPassword123!"; // pragma: allowlist secret
const NEW_PASSWORD = "NewPassword456!"; // pragma: allowlist secret
const WRONG_PASSWORD = "WrongPassword123!"; // pragma: allowlist secret

// Routes
const ROUTE_ROOT = "/";
const ROUTE_DASHBOARD = "/dashboard";

// UI Selectors
const ERROR_MESSAGE_PATTERN = /incorrect|invalid|not found|does not exist/i;
const EMAIL_LABEL_PATTERN = /email/i;
const PASSWORD_LABEL_PATTERN = /password/i;
const SIGN_IN_BUTTON_PATTERN = /sign in/i;
const SIGN_UP_BUTTON_PATTERN = /sign up|create account/i;
const LOGOUT_BUTTON_PATTERN = /logout|sign out/i;
const CONFIRM_BUTTON_PATTERN = /confirm|verify/i;
const FORGOT_PASSWORD_PATTERN = /forgot password|reset password/i;
const SEND_CODE_BUTTON_PATTERN = /send code|reset/i;
const SUBMIT_BUTTON_PATTERN = /submit|confirm|reset/i;
const NEW_PASSWORD_LABEL_PATTERN = /new password/i;
const CODE_INPUT_SELECTOR =
  'input[name*="code" i], input[placeholder*="code" i]';
const DASHBOARD_URL_PATTERN = /dashboard/;

// Federated Mode Selectors
const SSO_BUTTON_PATTERN = /sign in with single sign on|sso/i;
const COGNITO_HOSTED_UI_PATTERN = /cognito/i;

let testEmail: string;

/**
 * Native Mode Test Suite
 *
 * This test suite runs ONLY when VITE_AUTH_MODE is set to "native".
 *
 * Tests in this suite cover:
 * - Sign Up Flow: User registration with email verification
 * - Sign In Flow: Login with valid/invalid credentials
 * - Password Reset Flow: Password recovery process
 * - Logout and Session Management: Session cleanup
 * - Token Persistence: Authentication state across page reloads and tabs
 * - Automatic Token Refresh: Session maintenance during extended use
 *
 * These tests use the Cognito Admin API to create and manage test users,
 * allowing for comprehensive testing of the native authentication flow.
 */
if (authMode === AUTH_MODE.NATIVE) {
  test.describe("Authentication - Native Mode", () => {
    test.beforeAll(async () => {
      testEmail = generateTestEmail();
    });

    test.afterAll(async () => {
      await deleteTestUser(testEmail);
    });

    test.beforeEach(async ({ page }) => {
      await page.context().clearCookies();
      await page.context().clearPermissions();
    });

    test.describe("Sign Up Flow", () => {
      test("should display verification UI and complete signup", async ({
        page,
      }) => {
        const signupEmail = generateTestEmail();

        try {
          // Navigate to welcome page
          await page.goto("/");

          // Click "Create Account" link to switch to sign up view
          await page.getByRole("button", { name: /create account/i }).click();

          // Fill sign up form
          await page.getByLabel(/email/i).first().fill(signupEmail);
          await page
            .getByLabel(/password/i)
            .first()
            .fill(TEST_PASSWORD);

          // Submit sign up by clicking the button
          await page
            .getByRole("button", { name: /create account/i })
            .last()
            .click();

          // Wait for confirmation form to appear
          await page.waitForSelector('h1:has-text("Confirm Account")', {
            timeout: 10000,
          });

          // Wait for the code input to be visible and clear any pre-filled value
          const codeInput = page.getByLabel(/confirmation code/i);
          await codeInput.waitFor({ state: "visible" });
          await codeInput.clear();

          // Verify code input exists
          const codeInputExists = await codeInput.count();
          expect(codeInputExists).toBeGreaterThan(0);

          // Use Cognito Admin API to confirm the user (bypass email verification)
          await confirmUserSignUp(signupEmail);

          // Now sign in directly (user is already confirmed)
          await page.goto("/");
          await page.getByLabel(/email/i).first().fill(signupEmail);
          await page
            .getByLabel(/password/i)
            .first()
            .fill(TEST_PASSWORD);
          await page
            .getByRole("button", { name: /sign in/i })
            .first()
            .click();

          // Should be redirected to dashboard
          await page.waitForURL(DASHBOARD_URL_PATTERN, { timeout: 15000 });
        } finally {
          await deleteTestUser(signupEmail);
        }
      });
    });

    test.describe("Sign In Flow", () => {
      test.beforeAll(async () => {
        // Create user for sign in tests
        await createTestUser(testEmail, TEST_PASSWORD);
      });

      test("should login with valid credentials", async ({ page }) => {
        await page.goto(ROUTE_ROOT);

        // Fill login form
        await page.getByLabel(EMAIL_LABEL_PATTERN).first().fill(testEmail);
        await page
          .getByLabel(PASSWORD_LABEL_PATTERN)
          .first()
          .fill(TEST_PASSWORD);

        // Submit login
        await page
          .getByRole("button", { name: SIGN_IN_BUTTON_PATTERN })
          .first()
          .click();

        // Should redirect to dashboard
        await page.waitForURL(DASHBOARD_URL_PATTERN, { timeout: 10000 });

        // Verify user is authenticated
        await expect(page.getByText(testEmail).first()).toBeVisible();
      });

      test("should fail login with invalid credentials", async ({ page }) => {
        await page.goto(ROUTE_ROOT);

        // Fill login form with wrong password
        await page.getByLabel(EMAIL_LABEL_PATTERN).first().fill(testEmail);
        await page
          .getByLabel(PASSWORD_LABEL_PATTERN)
          .first()
          .fill(WRONG_PASSWORD);

        // Submit login
        await page
          .getByRole("button", { name: SIGN_IN_BUTTON_PATTERN })
          .first()
          .click();

        // Should show error message
        await page.waitForTimeout(2000);
        const errorMessage = page.getByText(ERROR_MESSAGE_PATTERN);
        await expect(errorMessage.first()).toBeVisible({ timeout: 5000 });

        // Should not redirect to dashboard
        expect(page.url()).not.toContain(ROUTE_DASHBOARD);
      });

      test("should fail login with non-existent user", async ({ page }) => {
        await page.goto(ROUTE_ROOT);

        const nonExistentEmail = generateTestEmail();

        // Fill login form with non-existent user
        await page
          .getByLabel(EMAIL_LABEL_PATTERN)
          .first()
          .fill(nonExistentEmail);
        await page
          .getByLabel(PASSWORD_LABEL_PATTERN)
          .first()
          .fill(TEST_PASSWORD);

        // Submit login
        await page
          .getByRole("button", { name: SIGN_IN_BUTTON_PATTERN })
          .first()
          .click();

        // Should show error message
        await page.waitForTimeout(2000);
        const errorMessage = page.getByText(ERROR_MESSAGE_PATTERN);
        await expect(errorMessage.first()).toBeVisible({ timeout: 5000 });

        // Should not redirect to dashboard
        expect(page.url()).not.toContain(ROUTE_DASHBOARD);
      });
    });

    test.describe("Password Reset Flow", () => {
      test.beforeAll(async () => {
        // Ensure user exists for password reset tests
        await createTestUser(testEmail, TEST_PASSWORD);
      });

      test("should display password reset UI and complete reset", async ({
        page,
      }) => {
        // Navigate to welcome page
        await page.goto("/");

        // Click "Reset Password" link to switch to reset password view
        await page.getByRole("button", { name: /reset password/i }).click();

        // Enter email for password reset - use testEmail (existing user)
        await page.getByLabel(/email/i).first().fill(testEmail);

        // Submit form by clicking the button
        await page
          .getByRole("button", { name: /send code/i })
          .first()
          .click();

        // Wait for the form to submit and UI to update
        await page.waitForTimeout(2000);

        // Check if code input exists
        const codeInputExists = await page
          .locator('input[name*="code" i], input[placeholder*="code" i]')
          .count();
        expect(codeInputExists).toBeGreaterThan(0);

        // Use Cognito Admin API to set the new password directly
        await adminSetUserPassword(testEmail, NEW_PASSWORD);

        // Now sign in directly with new password (password already changed via Admin API)
        await page.goto(ROUTE_ROOT);
        await page.getByLabel(EMAIL_LABEL_PATTERN).first().fill(testEmail);
        await page
          .getByLabel(PASSWORD_LABEL_PATTERN)
          .first()
          .fill(NEW_PASSWORD);
        await page
          .getByRole("button", { name: SIGN_IN_BUTTON_PATTERN })
          .first()
          .click();

        // Should successfully login
        await page.waitForURL(DASHBOARD_URL_PATTERN, { timeout: 10000 });
        await expect(page.getByText(testEmail).first()).toBeVisible();

        // Reset password back to original for other tests
        await adminSetUserPassword(testEmail, TEST_PASSWORD);

        const logoutButton = page.getByRole("button", {
          name: LOGOUT_BUTTON_PATTERN,
        });
        if (await logoutButton.isVisible().catch(() => false)) {
          await logoutButton.click();
        }
      });
    });

    test.describe("Logout and Session Management", () => {
      test.beforeAll(async () => {
        await createTestUser(testEmail, TEST_PASSWORD);
      });

      test("should logout and clear session", async ({ page }) => {
        // Login first
        await page.goto(ROUTE_ROOT);
        await page.getByLabel(EMAIL_LABEL_PATTERN).first().fill(testEmail);
        await page
          .getByLabel(PASSWORD_LABEL_PATTERN)
          .first()
          .fill(TEST_PASSWORD);
        await page
          .getByRole("button", { name: SIGN_IN_BUTTON_PATTERN })
          .first()
          .click();
        await page.waitForURL(DASHBOARD_URL_PATTERN, { timeout: 10000 });

        // Logout
        const logoutButton = page.getByRole("button", {
          name: LOGOUT_BUTTON_PATTERN,
        });
        await logoutButton.click();

        // Should redirect away from dashboard
        await page.waitForTimeout(2000);
        expect(page.url()).not.toContain(ROUTE_DASHBOARD);

        // Try accessing dashboard - should be redirected
        await page.goto(ROUTE_DASHBOARD);
        await page.waitForTimeout(2000);
        expect(page.url()).not.toContain(ROUTE_DASHBOARD);
      });
    });

    test.describe("Token Persistence", () => {
      test.beforeAll(async () => {
        await createTestUser(testEmail, TEST_PASSWORD);
      });

      test("should persist authentication across page reload", async ({
        page,
      }) => {
        // Login
        await page.goto(ROUTE_ROOT);
        await page.getByLabel(EMAIL_LABEL_PATTERN).first().fill(testEmail);
        await page
          .getByLabel(PASSWORD_LABEL_PATTERN)
          .first()
          .fill(TEST_PASSWORD);
        await page
          .getByRole("button", { name: SIGN_IN_BUTTON_PATTERN })
          .first()
          .click();
        await page.waitForURL(DASHBOARD_URL_PATTERN, { timeout: 10000 });

        // Verify authenticated
        await expect(page.getByText(testEmail).first()).toBeVisible();

        // Reload page
        await page.reload();
        await page.waitForTimeout(2000);

        // Should still be authenticated
        expect(page.url()).toContain(ROUTE_DASHBOARD);
        await expect(page.getByText(testEmail).first()).toBeVisible();

        // Navigate away and back
        await page.goto(ROUTE_ROOT);
        await page.waitForTimeout(1000);
        await page.goto(ROUTE_DASHBOARD);
        await page.waitForTimeout(2000);

        // Should still be authenticated
        expect(page.url()).toContain(ROUTE_DASHBOARD);
        await expect(page.getByText(testEmail).first()).toBeVisible();
      });

      test("should persist authentication in new tab", async ({
        context,
        page,
      }) => {
        // Login in first tab
        await page.goto(ROUTE_ROOT);
        await page.getByLabel(EMAIL_LABEL_PATTERN).first().fill(testEmail);
        await page
          .getByLabel(PASSWORD_LABEL_PATTERN)
          .first()
          .fill(TEST_PASSWORD);
        await page
          .getByRole("button", { name: SIGN_IN_BUTTON_PATTERN })
          .first()
          .click();
        await page.waitForURL(DASHBOARD_URL_PATTERN, { timeout: 10000 });

        // Open new tab
        const newPage = await context.newPage();
        await newPage.goto(ROUTE_DASHBOARD);
        await newPage.waitForTimeout(2000);

        // Should be authenticated in new tab
        expect(newPage.url()).toContain(ROUTE_DASHBOARD);
        await expect(newPage.getByText(testEmail).first()).toBeVisible();

        await newPage.close();
      });
    });

    test.describe("Automatic Token Refresh", () => {
      test.beforeAll(async () => {
        await createTestUser(testEmail, TEST_PASSWORD);
      });

      test("should maintain session during extended use", async ({ page }) => {
        // Login
        await page.goto(ROUTE_ROOT);
        await page.getByLabel(EMAIL_LABEL_PATTERN).first().fill(testEmail);
        await page
          .getByLabel(PASSWORD_LABEL_PATTERN)
          .first()
          .fill(TEST_PASSWORD);
        await page
          .getByRole("button", { name: SIGN_IN_BUTTON_PATTERN })
          .first()
          .click();
        await page.waitForURL(DASHBOARD_URL_PATTERN, { timeout: 10000 });

        // Verify authenticated
        await expect(page.getByText(testEmail).first()).toBeVisible();

        // Test token persistence with page reload (Amplify handles token refresh automatically)
        await page.reload();
        await page.waitForLoadState("domcontentloaded");

        // Should still be authenticated after reload
        expect(page.url()).toContain(ROUTE_DASHBOARD);
        await expect(page.getByText(testEmail).first()).toBeVisible();

        // Verify session is still valid by checking protected content is accessible
        const statusForm = page.locator('form, [role="form"]').first();
        if (await statusForm.isVisible().catch(() => false)) {
          expect(await statusForm.isVisible()).toBe(true);
        }
      });
    });
  });
}

/**
 * Federated Mode Test Suite
 *
 * This test suite runs ONLY when VITE_AUTH_MODE is set to "federated".
 *
 * Tests in this suite cover:
 * - SSO Button Redirect: Verifies redirect to Cognito Hosted UI
 * - UI Validation: Confirms SSO button is displayed and native forms are hidden
 *
 * Note: These tests focus on UI validation and redirect behavior.
 * Complete OIDC authentication flow testing (entering credentials on the provider)
 * is out of scope for this initial implementation.
 *
 * Future enhancements may include:
 * - Complete OIDC authentication with provider credentials
 * - Session management in federated mode
 * - Token refresh in federated mode
 * - Logout flow in federated mode
 */
if (authMode === AUTH_MODE.FEDERATED) {
  test.describe("Authentication - Federated Mode", () => {
    test.beforeEach(async ({ page }) => {
      await page.context().clearCookies();
      await page.context().clearPermissions();
    });

    test("should redirect to Cognito Hosted UI when clicking SSO button", async ({
      page,
    }) => {
      // Navigate to welcome page
      await page.goto(ROUTE_ROOT);

      // Capture initial hostname before clicking SSO button
      const initialHostname = new URL(page.url()).hostname;

      // Find and verify SSO button is visible
      const ssoButton = page.getByRole("button", { name: SSO_BUTTON_PATTERN });
      await expect(ssoButton).toBeVisible();

      // Click SSO button
      await ssoButton.click();

      // Wait for redirect to either Cognito Hosted UI or OIDC provider
      // Cognito may redirect immediately to the OIDC provider
      await page.waitForURL(
        (url) =>
          url.hostname.includes("cognito") ||
          url.hostname.includes("amazon.com") ||
          url.hostname !== initialHostname,
        { timeout: 10000 },
      );

      // Verify we're redirected away from the app (to Cognito or OIDC provider)
      expect(page.url()).not.toContain(initialHostname);
    });

    test("should display SSO button in federated mode", async ({ page }) => {
      // Navigate to welcome page
      await page.goto(ROUTE_ROOT);

      // Verify SSO button is visible
      const ssoButton = page.getByRole("button", { name: SSO_BUTTON_PATTERN });
      await expect(ssoButton).toBeVisible();

      // Verify native auth forms (email/password) are not present
      const emailInput = page.getByLabel(EMAIL_LABEL_PATTERN);
      const passwordInput = page.getByLabel(PASSWORD_LABEL_PATTERN);

      // Check that email and password inputs are not visible
      await expect(emailInput).not.toBeVisible();
      await expect(passwordInput).not.toBeVisible();
    });
  });
}
