/**
 * Base authentication error class
 */
export class AuthError extends Error {
  /** Error code for categorization */
  code: string;

  /** Original error that caused this error */
  cause?: unknown;

  constructor(message: string, code: string, cause?: unknown) {
    super(message);
    this.name = "AuthError";
    this.code = code;
    this.cause = cause;

    // Maintains proper stack trace for where our error was thrown (only available on V8)
    if (Error.captureStackTrace) {
      Error.captureStackTrace(this, AuthError);
    }
  }
}

/**
 * Configuration error - thrown when authentication configuration is invalid or missing
 */
export class ConfigurationError extends AuthError {
  constructor(message: string, cause?: unknown) {
    super(message, "CONFIGURATION_ERROR", cause);
    this.name = "ConfigurationError";

    if (Error.captureStackTrace) {
      Error.captureStackTrace(this, ConfigurationError);
    }
  }
}

/**
 * Authentication error - thrown when authentication operations fail
 */
export class AuthenticationError extends AuthError {
  constructor(
    message: string,
    code: string = "AUTHENTICATION_ERROR",
    cause?: unknown,
  ) {
    super(message, code, cause);
    this.name = "AuthenticationError";

    if (Error.captureStackTrace) {
      Error.captureStackTrace(this, AuthenticationError);
    }
  }
}
