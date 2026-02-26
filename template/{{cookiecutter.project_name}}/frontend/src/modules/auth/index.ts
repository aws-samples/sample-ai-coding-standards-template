/**
 * Authentication module public API
 *
 * This module provides authentication functionality using AWS Amplify Auth Gen 2
 * with support for both native (email/password) and federated (OIDC) authentication modes.
 */

// Constants
export { AUTH_MODE } from "./constants";
export type { AuthMode } from "./constants";

// Types
export type { AuthContextValue } from "./types";

// Errors
export { AuthError, ConfigurationError, AuthenticationError } from "./errors";

// Utilities
export { configureAmplify, getAuthMode } from "./utils";

// Providers
export { AuthProvider, AuthContext } from "./providers";

// Hooks
export { useAuth } from "./hooks";
export { useAuthFlow } from "./hooks/useAuthFlow";

// Components
export {
  AuthForm,
  NativeAuthenticator,
  FederatedAuthenticator,
} from "./components";
