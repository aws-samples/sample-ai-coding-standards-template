import React, { type FC, type ReactNode } from "react";
import { Authenticator } from "@aws-amplify/ui-react";
import "@aws-amplify/ui-react/styles.css";

/**
 * NativeAuthenticator props
 */
interface NativeAuthenticatorProps {
  /** Child components to render when authenticated */
  children: ReactNode;
}

/**
 * Native authentication component using Amplify UI Authenticator
 *
 * Provides a complete authentication UI for native mode (email/password) including:
 * - Sign in form
 * - Sign up form with email verification
 * - Forgot password flow
 * - Email verification
 *
 * The Authenticator component handles all authentication flows automatically
 * and only renders children when the user is authenticated.
 *
 * @example
 * ```tsx
 * <NativeAuthenticator>
 *   <Dashboard />
 * </NativeAuthenticator>
 * ```
 */
export const NativeAuthenticator: FC<NativeAuthenticatorProps> = ({
  children,
}) => {
  return (
    <Authenticator loginMechanisms={["email"]} signUpAttributes={["email"]}>
      {children}
    </Authenticator>
  );
};
