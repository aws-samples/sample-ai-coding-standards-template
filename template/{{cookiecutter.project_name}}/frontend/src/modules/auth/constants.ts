/**
 * Authentication mode constants
 */
export const AUTH_MODE = {
  NATIVE: "native",
  FEDERATED: "federated",
} as const;

/**
 * Authentication mode type
 */
export type AuthMode = (typeof AUTH_MODE)[keyof typeof AUTH_MODE];

/**
 * Standard OIDC claims that should be excluded from custom claims extraction
 * These are the standard claims defined by the OIDC specification and Cognito-specific claims
 */
export const STANDARD_OIDC_CLAIMS = new Set([
  // Standard OIDC claims
  "sub",
  "email",
  "email_verified",
  "aud",
  "exp",
  "iat",
  "iss",
  "auth_time",
  // Cognito-specific claims
  "cognito:username",
  "cognito:groups",
  "token_use",
  "origin_jti",
]);
