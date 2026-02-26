import type { AuthUser } from "aws-amplify/auth";
import type { AuthMode } from "./constants";

/**
 * Authentication context value interface
 * Provides authentication state and methods for both native and federated modes
 */
export interface AuthContextValue {
  /** Current authenticated user (null if not authenticated) */
  user: AuthUser | null;

  /** Whether the user is currently authenticated */
  isAuthenticated: boolean;

  /** Whether authentication state is being loaded */
  isLoading: boolean;

  /** Current authentication mode */
  authMode: AuthMode;

  // Common methods (available in both modes)

  /** Sign in with username and password */
  signIn: (username: string, password: string) => Promise<void>;

  /** Sign out the current user */
  signOut: () => Promise<void>;

  /** Get the current authenticated user */
  getCurrentUser: () => Promise<AuthUser>;

  // Native mode only methods

  /** Sign up a new user (native mode only) */
  signUp?: (username: string, password: string) => Promise<void>;

  /** Confirm user sign up with verification code (native mode only) */
  confirmSignUp?: (username: string, code: string) => Promise<void>;

  /** Initiate password reset (native mode only) */
  resetPassword?: (username: string) => Promise<void>;

  /** Confirm password reset with code and new password (native mode only) */
  confirmResetPassword?: (
    username: string,
    code: string,
    newPassword: string,
  ) => Promise<void>;

  /** Resend sign up verification code (native mode only) */
  resendSignUpCode?: (username: string) => Promise<void>;

  // Federated mode only methods

  /** Sign in with redirect to identity provider (federated mode only) */
  signInWithRedirect?: () => Promise<void>;
}
