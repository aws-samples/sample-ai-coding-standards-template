import React, {
  createContext,
  useEffect,
  useState,
  type FC,
  type ReactNode,
} from "react";
import type { AuthUser } from "aws-amplify/auth";
import {
  signIn as amplifySignIn,
  signUp as amplifySignUp,
  signOut as amplifySignOut,
  confirmSignUp as amplifyConfirmSignUp,
  resetPassword as amplifyResetPassword,
  confirmResetPassword as amplifyConfirmResetPassword,
  resendSignUpCode as amplifyResendSignUpCode,
  getCurrentUser as amplifyGetCurrentUser,
  signInWithRedirect as amplifySignInWithRedirect,
} from "aws-amplify/auth";
import { Hub } from "aws-amplify/utils";
import type { AuthContextValue } from "../types";
import { AUTH_MODE } from "../constants";
import { configureAmplify, getAuthMode, authLog } from "../utils";
import { AuthenticationError } from "../errors";
import { AuthErrorBoundary } from "./AuthErrorBoundary";

// Configure Amplify on module load
configureAmplify();

/**
 * Authentication context
 */
export const AuthContext = createContext<AuthContextValue | undefined>(
  undefined,
);

/**
 * AuthProvider props
 */
interface AuthProviderProps {
  children: ReactNode;
}

/**
 * Authentication provider component
 *
 * Wraps AWS Amplify Auth Gen 2 and provides authentication state and methods
 * for both native (email/password) and federated (OIDC) authentication modes.
 *
 * Features:
 * - Automatic authentication state management
 * - Hub event listening for auth state changes
 * - Token refresh handling (automatic via Amplify)
 * - Mode-specific methods (native vs federated)
 *
 * @example
 * ```tsx
 * <AuthProvider>
 *   <App />
 * </AuthProvider>
 * ```
 */
export const AuthProvider: FC<AuthProviderProps> = ({ children }) => {
  const [user, setUser] = useState<AuthUser | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const authMode = getAuthMode();

  /**
   * Check current authentication state
   */
  const checkAuthState = async (): Promise<void> => {
    try {
      setIsLoading(true);
      const currentUser = await amplifyGetCurrentUser();
      setUser(currentUser);
      authLog.success("checkAuthState", { username: currentUser.username });
    } catch (error) {
      // User is not authenticated
      setUser(null);
    } finally {
      setIsLoading(false);
    }
  };

  /**
   * Check auth state on mount
   */
  useEffect(() => {
    checkAuthState();
  }, []);

  /**
   * Listen to Hub events for authentication state changes
   */
  useEffect(() => {
    const unsubscribe = Hub.listen("auth", ({ payload }) => {
      switch (payload.event) {
        case "signedIn":
          // User signed in, refresh auth state
          checkAuthState();
          break;

        case "signedOut":
          // User signed out, clear state
          setUser(null);
          break;

        case "tokenRefresh":
          // Token refreshed successfully (handled automatically by Amplify)
          // No action needed, but we could log or notify
          break;

        case "tokenRefresh_failure":
          // Token refresh failed, user needs to re-authenticate
          console.error("Token refresh failed");
          setUser(null);
          break;

        default:
          break;
      }
    });

    return unsubscribe;
  }, []);

  /**
   * Sign in with username and password
   */
  const signIn = async (username: string, password: string): Promise<void> => {
    authLog.start("signIn", { username });
    try {
      await amplifySignIn({ username, password });
      await checkAuthState();
      authLog.success("signIn", { username });
    } catch (error) {
      authLog.error("signIn", error, { username });
      throw new AuthenticationError(
        "Failed to sign in",
        "SIGN_IN_FAILED",
        error,
      );
    }
  };

  /**
   * Sign out the current user
   */
  const signOut = async (): Promise<void> => {
    try {
      await amplifySignOut();
      setUser(null);
    } catch (error) {
      throw new AuthenticationError(
        "Failed to sign out",
        "SIGN_OUT_FAILED",
        error,
      );
    }
  };

  /**
   * Get the current authenticated user
   */
  const getCurrentUser = async (): Promise<AuthUser> => {
    try {
      return await amplifyGetCurrentUser();
    } catch (error) {
      throw new AuthenticationError(
        "Failed to get current user",
        "GET_USER_FAILED",
        error,
      );
    }
  };

  /**
   * Sign up a new user (native mode only)
   */
  const signUp = async (username: string, password: string): Promise<void> => {
    authLog.start("signUp", { username });
    try {
      await amplifySignUp({
        username,
        password,
        options: {
          userAttributes: {
            email: username,
          },
        },
      });
      authLog.success("signUp", { username });
    } catch (error) {
      authLog.error("signUp", error, { username });
      throw new AuthenticationError(
        "Failed to sign up",
        "SIGN_UP_FAILED",
        error,
      );
    }
  };

  /**
   * Confirm user sign up with verification code (native mode only)
   */
  const confirmSignUp = async (
    username: string,
    code: string,
  ): Promise<void> => {
    authLog.start("confirmSignUp", { username });
    try {
      await amplifyConfirmSignUp({
        username,
        confirmationCode: code,
      });
      authLog.success("confirmSignUp", { username });
    } catch (error) {
      authLog.error("confirmSignUp", error, { username });
      throw new AuthenticationError(
        "Failed to confirm sign up",
        "CONFIRM_SIGN_UP_FAILED",
        error,
      );
    }
  };

  /**
   * Initiate password reset (native mode only)
   */
  const resetPassword = async (username: string): Promise<void> => {
    authLog.start("resetPassword", { username });
    try {
      await amplifyResetPassword({ username });
      authLog.success("resetPassword", { username });
    } catch (error) {
      authLog.error("resetPassword", error, { username });
      throw new AuthenticationError(
        "Failed to reset password",
        "RESET_PASSWORD_FAILED",
        error,
      );
    }
  };

  /**
   * Confirm password reset with code and new password (native mode only)
   */
  const confirmResetPassword = async (
    username: string,
    code: string,
    newPassword: string,
  ): Promise<void> => {
    authLog.start("confirmResetPassword", { username });
    try {
      await amplifyConfirmResetPassword({
        username,
        confirmationCode: code,
        newPassword,
      });
      authLog.success("confirmResetPassword", { username });
    } catch (error) {
      authLog.error("confirmResetPassword", error, { username });
      throw new AuthenticationError(
        "Failed to confirm password reset",
        "CONFIRM_RESET_PASSWORD_FAILED",
        error,
      );
    }
  };

  /**
   * Resend sign up verification code (native mode only)
   */
  const resendSignUpCode = async (username: string): Promise<void> => {
    try {
      await amplifyResendSignUpCode({ username });
    } catch (error) {
      throw new AuthenticationError(
        "Failed to resend sign up code",
        "RESEND_CODE_FAILED",
        error,
      );
    }
  };

  /**
   * Sign in with redirect to identity provider (federated mode only)
   */
  const signInWithRedirect = async (): Promise<void> => {
    try {
      await amplifySignInWithRedirect();
    } catch (error) {
      throw new AuthenticationError(
        "Failed to sign in with redirect",
        "SIGN_IN_REDIRECT_FAILED",
        error,
      );
    }
  };

  /**
   * Build context value based on authentication mode
   */
  const value: AuthContextValue = {
    user,
    isAuthenticated: !!user,
    isLoading,
    authMode,

    // Common methods (available in both modes)
    signIn,
    signOut,
    getCurrentUser,

    // Native mode methods
    ...(authMode === AUTH_MODE.NATIVE && {
      signUp,
      confirmSignUp,
      resetPassword,
      confirmResetPassword,
      resendSignUpCode,
    }),

    // Federated mode methods
    ...(authMode === AUTH_MODE.FEDERATED && {
      signInWithRedirect,
    }),
  };

  return (
    <AuthErrorBoundary>
      <AuthContext.Provider value={value}>{children}</AuthContext.Provider>
    </AuthErrorBoundary>
  );
};
