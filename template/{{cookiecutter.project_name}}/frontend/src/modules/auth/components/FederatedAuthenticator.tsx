import React, { type FC, useState } from "react";
import { signInWithRedirect } from "aws-amplify/auth";
import { AuthenticationError } from "../errors";

/**
 * FederatedAuthenticator props
 */
interface FederatedAuthenticatorProps {
  /** Button text (default: "Sign in with Single Sign On") */
  children?: React.ReactNode;

  /** Additional CSS classes */
  className?: string;

  /** Callback when sign in starts */
  onSignInStart?: () => void;

  /** Callback when sign in fails */
  onSignInError?: (error: Error) => void;
}

/**
 * Federated authentication component
 *
 * Provides a button that initiates the OAuth flow by redirecting to the
 * Cognito Hosted UI, which then redirects to the configured OIDC provider.
 *
 * After successful authentication, the user is redirected back to the
 * application with an authorization code that Amplify exchanges for tokens.
 *
 * @example
 * ```tsx
 * <FederatedAuthenticator>
 *   Sign in with Single Sign On
 * </FederatedAuthenticator>
 * ```
 */
export const FederatedAuthenticator: FC<FederatedAuthenticatorProps> = ({
  children = "Sign in with Single Sign On",
  className = "",
  onSignInStart,
  onSignInError,
}) => {
  const [isLoading, setIsLoading] = useState(false);

  const handleSignIn = async (): Promise<void> => {
    try {
      setIsLoading(true);
      onSignInStart?.();

      // Redirect to Cognito Hosted UI with OIDC provider
      await signInWithRedirect({ provider: { custom: "OIDC" } });
    } catch (error) {
      setIsLoading(false);
      const authError = new AuthenticationError(
        "Failed to initiate federated sign in",
        "FEDERATED_SIGN_IN_FAILED",
        error,
      );
      onSignInError?.(authError);
      throw authError;
    }
  };

  return (
    <button
      type="button"
      onClick={handleSignIn}
      disabled={isLoading}
      className={className}
    >
      {isLoading ? "Redirecting..." : children}
    </button>
  );
};
