import React, { Component, type ReactNode, type ErrorInfo } from "react";
import { AuthError } from "../errors";

/**
 * AuthErrorBoundary props
 */
interface AuthErrorBoundaryProps {
  children: ReactNode;
}

/**
 * AuthErrorBoundary state
 */
interface AuthErrorBoundaryState {
  hasError: boolean;
  error: Error | null;
}

/**
 * Error fallback UI component
 */
const AuthErrorFallback: React.FC<{ error: Error | null }> = ({ error }) => {
  const handleReload = () => {
    window.location.reload();
  };

  return (
    <div
      style={{
        display: "flex",
        flexDirection: "column",
        alignItems: "center",
        justifyContent: "center",
        minHeight: "100vh",
        padding: "2rem",
        backgroundColor: "#f9fafb",
      }}
    >
      <div
        style={{
          maxWidth: "32rem",
          width: "100%",
          backgroundColor: "white",
          borderRadius: "0.5rem",
          boxShadow: "0 1px 3px 0 rgba(0, 0, 0, 0.1)",
          padding: "2rem",
        }}
      >
        <div
          style={{
            display: "flex",
            alignItems: "center",
            marginBottom: "1rem",
          }}
        >
          <svg
            style={{
              width: "1.5rem",
              height: "1.5rem",
              color: "#ef4444",
              marginRight: "0.75rem",
            }}
            fill="none"
            stroke="currentColor"
            viewBox="0 0 24 24"
          >
            <path
              strokeLinecap="round"
              strokeLinejoin="round"
              strokeWidth={2}
              d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z"
            />
          </svg>
          <h2
            style={{
              fontSize: "1.25rem",
              fontWeight: "600",
              color: "#111827",
              margin: 0,
            }}
          >
            Authentication Error
          </h2>
        </div>

        <p
          style={{
            color: "#6b7280",
            marginBottom: "1rem",
            lineHeight: "1.5",
          }}
        >
          An error occurred while processing authentication. This might be a
          temporary issue.
        </p>

        {error && (
          <div
            style={{
              backgroundColor: "#fef2f2",
              border: "1px solid #fecaca",
              borderRadius: "0.375rem",
              padding: "0.75rem",
              marginBottom: "1rem",
            }}
          >
            <p
              style={{
                fontSize: "0.875rem",
                color: "#991b1b",
                margin: 0,
                fontFamily: "monospace",
              }}
            >
              {error.message}
            </p>
          </div>
        )}

        <div
          style={{
            display: "flex",
            gap: "0.75rem",
          }}
        >
          <button
            onClick={handleReload}
            style={{
              flex: 1,
              backgroundColor: "#3b82f6",
              color: "white",
              padding: "0.5rem 1rem",
              borderRadius: "0.375rem",
              border: "none",
              fontSize: "0.875rem",
              fontWeight: "500",
              cursor: "pointer",
            }}
            onMouseOver={(e) => {
              e.currentTarget.style.backgroundColor = "#2563eb";
            }}
            onMouseOut={(e) => {
              e.currentTarget.style.backgroundColor = "#3b82f6";
            }}
          >
            Reload Page
          </button>
        </div>
      </div>
    </div>
  );
};

/**
 * Error boundary for authentication module
 *
 * Catches and handles errors that occur within the authentication provider
 * and its children. Provides a fallback UI and logs errors for monitoring.
 *
 * Features:
 * - Catches React component errors
 * - Logs errors to console (can be extended to monitoring service)
 * - Provides user-friendly error fallback UI
 * - Allows page reload to recover from errors
 *
 * @example
 * ```tsx
 * <AuthErrorBoundary>
 *   <AuthProvider>
 *     <App />
 *   </AuthProvider>
 * </AuthErrorBoundary>
 * ```
 */
export class AuthErrorBoundary extends Component<
  AuthErrorBoundaryProps,
  AuthErrorBoundaryState
> {
  constructor(props: AuthErrorBoundaryProps) {
    super(props);
    this.state = {
      hasError: false,
      error: null,
    };
  }

  /**
   * Update state when an error is caught
   */
  static getDerivedStateFromError(error: Error): AuthErrorBoundaryState {
    return {
      hasError: true,
      error,
    };
  }

  /**
   * Log error details when an error is caught
   */
  componentDidCatch(error: Error, errorInfo: ErrorInfo): void {
    // Log error details
    console.error("Authentication Error Boundary caught an error:", {
      error,
      errorInfo,
      componentStack: errorInfo.componentStack,
    });

    // Log additional details for AuthError instances
    if (error instanceof AuthError) {
      console.error("Auth Error Details:", {
        code: error.code,
        cause: error.cause,
      });
    }

    // TODO: Send error to monitoring service (e.g., Sentry, CloudWatch)
    // Example:
    // logErrorToService({
    //   error,
    //   errorInfo,
    //   context: 'authentication',
    // });
  }

  render(): ReactNode {
    if (this.state.hasError) {
      return <AuthErrorFallback error={this.state.error} />;
    }

    return this.props.children;
  }
}
