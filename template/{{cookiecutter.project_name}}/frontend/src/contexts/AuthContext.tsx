/**
 * AuthContext wrapper
 *
 * Re-exports authentication context and provider from the auth module.
 * This provides a convenient import path for components that need authentication.
 */

export { AuthProvider, AuthContext } from "../modules/auth";
export type { AuthContextValue } from "../modules/auth";
