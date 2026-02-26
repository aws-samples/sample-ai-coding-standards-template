import { useContext } from "react";
import { AuthContext } from "../providers";
import type { AuthContextValue } from "../types";

/**
 * Hook to access authentication context
 *
 * Provides access to authentication state and methods.
 * Must be used within an AuthProvider component.
 *
 * @throws {Error} If used outside of AuthProvider
 *
 * @returns Authentication context value with user state and auth methods
 *
 * @example
 * ```tsx
 * function MyComponent() {
 *   const { user, isAuthenticated, signIn, signOut } = useAuth();
 *
 *   if (!isAuthenticated) {
 *     return <button onClick={() => signIn('user@example.com', 'password')}>Sign In</button>;
 *   }
 *
 *   return (
 *     <div>
 *       <p>Welcome, {user?.username}</p>
 *       <button onClick={signOut}>Sign Out</button>
 *     </div>
 *   );
 * }
 * ```
 */
export function useAuth(): AuthContextValue {
  const context = useContext(AuthContext);

  if (context === undefined) {
    throw new Error("useAuth must be used within an AuthProvider");
  }

  return context;
}
