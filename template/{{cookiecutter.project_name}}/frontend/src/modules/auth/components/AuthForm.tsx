import { useAuth } from "@/hooks/useAuth";
import { useAuthFlow } from "../hooks/useAuthFlow";
import { SignInForm } from "./SignInForm";
import { SignUpForm } from "./SignUpForm";
import { ResetPasswordForm } from "./ResetPasswordForm";
import { FederatedAuthenticator } from "./FederatedAuthenticator";
import { Button } from "@/components/ui/button";
import { AuthLayout } from "./AuthLayout";

/**
 * AuthForm Component Props
 */
interface AuthFormProps {
  /** Callback when authentication is successful */
  onSuccess?: () => void;
}

/**
 * Unified Authentication Form Component (Container)
 *
 * Orchestrates all authentication flows in a single component:
 * - Sign In (native)
 * - Sign Up (native)
 * - Reset Password (native)
 * - Federated Authentication (OIDC)
 *
 * This component manages view state internally using a state machine,
 * eliminating the need for separate route-level pages for each auth flow.
 *
 * Architecture:
 * - Container Component: Manages state and navigation
 * - Presentational Components: Pure UI components (SignInForm, SignUpForm, etc.)
 * - State Machine: useAuthFlow hook for predictable state transitions
 * - Inversion of Control: Child components notify parent via callbacks
 *
 * Benefits:
 * - Single source of truth for auth UI
 * - Reusable in any context (page, modal, drawer)
 * - Testable without router
 * - Easy to extend with new flows
 *
 * @example
 * ```tsx
 * // In Welcome page
 * <AuthForm onSuccess={() => navigate("/dashboard")} />
 *
 * // In a modal
 * <Modal>
 *   <AuthForm onSuccess={() => closeModal()} />
 * </Modal>
 * ```
 */
export function AuthForm({ onSuccess }: AuthFormProps = {}) {
  const { authMode } = useAuth();
  const { currentView, navigateTo } = useAuthFlow();

  // For federated mode, show only the federated authenticator
  if (authMode === "federated") {
    return (
      <AuthLayout title="Sign In">
        <div className="space-y-4">
          <FederatedAuthenticator
            className="w-full px-4 py-2 bg-primary text-primary-foreground rounded-md hover:bg-primary/90 transition-colors"
            onSignInStart={() => {
              // Redirect is handled by FederatedAuthenticator
            }}
            onSignInError={(error) => {
              console.error("Federated sign in error:", error);
            }}
          />
        </div>
      </AuthLayout>
    );
  }

  // For native mode, show the appropriate form based on current view
  switch (currentView) {
    case "sign-up":
      return (
        <SignUpForm
          onSuccess={onSuccess}
          onBackToSignIn={() => navigateTo("sign-in")}
        />
      );

    case "reset-password":
      return (
        <ResetPasswordForm
          onSuccess={() => navigateTo("sign-in")}
          onBackToSignIn={() => navigateTo("sign-in")}
        />
      );

    case "sign-in":
    default:
      return (
        <SignInForm
          onSuccess={onSuccess}
          onCreateAccount={() => navigateTo("sign-up")}
          onResetPassword={() => navigateTo("reset-password")}
        />
      );
  }
}
