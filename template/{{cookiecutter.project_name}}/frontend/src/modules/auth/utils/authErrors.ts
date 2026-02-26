/**
 * Simple auth error handling - KISS principle
 * Extracts user-friendly messages from Amplify errors
 */

export function getAuthErrorMessage(error: unknown): string {
  if (!(error instanceof Error)) return "An unexpected error occurred";

  const cause = (error as Error & { cause?: Error }).cause;
  const msg = (cause?.message || error.message).toLowerCase();
  const name = (cause?.name || "").toLowerCase();

  // User already confirmed - not really an error
  // Note: When user is already confirmed, Cognito may return CodeMismatchException
  if (
    msg.includes("already confirmed") ||
    msg.includes("current status is confirmed") ||
    (name.includes("codemismatch") && msg.includes("invalid verification code"))
  ) {
    return "User already confirmed";
  }

  // Rate limit
  if (msg.includes("limit exceeded") || name.includes("limitexceeded")) {
    return "Too many requests. Please try again later.";
  }

  // User exists
  if (msg.includes("user already exists") || name.includes("usernameexists")) {
    return "An account with this email already exists";
  }

  // Invalid credentials
  if (msg.includes("incorrect") || msg.includes("password")) {
    return "Incorrect username or password";
  }

  // User not found
  if (msg.includes("not found") || msg.includes("does not exist")) {
    return "User does not exist";
  }

  // Invalid code
  if (msg.includes("code mismatch") || msg.includes("invalid code")) {
    return "Invalid verification code";
  }

  // Code expired
  if (msg.includes("expired")) {
    return "Verification code has expired";
  }

  // Return original message
  return cause?.message || error.message;
}

export function isUserAlreadyConfirmed(error: unknown): boolean {
  return getAuthErrorMessage(error) === "USER_ALREADY_CONFIRMED";
}
