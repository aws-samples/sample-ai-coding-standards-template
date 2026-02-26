import {
  CognitoIdentityProviderClient,
  AdminCreateUserCommand,
  AdminSetUserPasswordCommand,
  AdminDeleteUserCommand,
  AdminGetUserCommand,
  AdminConfirmSignUpCommand,
  AdminUpdateUserAttributesCommand,
} from "@aws-sdk/client-cognito-identity-provider";

const client = new CognitoIdentityProviderClient({});
const userPoolId = process.env.VITE_USER_POOL_ID!;

/**
 * Create a test user in Cognito with admin privileges
 */
export async function createTestUser(email: string, password: string) {
  try {
    await client.send(
      new AdminCreateUserCommand({
        UserPoolId: userPoolId,
        Username: email,
        MessageAction: "SUPPRESS",
        TemporaryPassword: "TempPass123!", // pragma: allowlist secret
      }),
    );

    await client.send(
      new AdminSetUserPasswordCommand({
        UserPoolId: userPoolId,
        Username: email,
        Password: password, // pragma: allowlist secret
        Permanent: true,
      }),
    );

    // Mark email as verified so password reset works
    await client.send(
      new AdminUpdateUserAttributesCommand({
        UserPoolId: userPoolId,
        Username: email,
        UserAttributes: [
          {
            Name: "email_verified",
            Value: "true",
          },
        ],
      }),
    );
  } catch (error) {
    if (
      error instanceof Error &&
      "name" in error &&
      error.name !== "UsernameExistsException"
    ) {
      throw error;
    }
  }
}

/**
 * Delete a test user from Cognito
 */
export async function deleteTestUser(email: string) {
  try {
    await client.send(
      new AdminDeleteUserCommand({
        UserPoolId: userPoolId,
        Username: email,
      }),
    );
  } catch (error) {
    if (
      error instanceof Error &&
      "name" in error &&
      error.name !== "UserNotFoundException"
    ) {
      console.warn(`User ${email} not found`);
    }
  }
}

/**
 * Generate a unique test email address
 */
export function generateTestEmail() {
  return `test-${Date.now()}-${Math.random().toString(36).substring(7)}@example.com`;
}

/**
 * Confirm user sign up using Cognito Admin API
 * This bypasses the email verification step for automated testing
 */
export async function confirmUserSignUp(email: string): Promise<void> {
  try {
    await client.send(
      new AdminConfirmSignUpCommand({
        UserPoolId: userPoolId,
        Username: email,
      }),
    );
  } catch (error) {
    if (
      error instanceof Error &&
      "name" in error &&
      error.name !== "UserNotFoundException"
    ) {
      throw error;
    }
  }
}

/**
 * Set user password using Cognito Admin API
 * Used for password reset testing without requiring email codes
 */
export async function adminSetUserPassword(
  email: string,
  password: string,
): Promise<void> {
  try {
    await client.send(
      new AdminSetUserPasswordCommand({
        UserPoolId: userPoolId,
        Username: email,
        Password: password, // pragma: allowlist secret
        Permanent: true,
      }),
    );
  } catch (error) {
    if (
      error instanceof Error &&
      "name" in error &&
      error.name !== "UserNotFoundException"
    ) {
      throw error;
    }
  }
}

/**
 * Get user details from Cognito
 */
export async function getUserDetails(email: string) {
  try {
    const response = await client.send(
      new AdminGetUserCommand({
        UserPoolId: userPoolId,
        Username: email,
      }),
    );
    return response;
  } catch (error) {
    if (
      error instanceof Error &&
      "name" in error &&
      error.name === "UserNotFoundException"
    ) {
      return null;
    }
    throw error;
  }
}
