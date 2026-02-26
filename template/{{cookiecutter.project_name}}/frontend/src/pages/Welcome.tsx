import { useEffect } from "react";
import { useNavigate } from "react-router-dom";
import { useAuth } from "@/modules/auth/hooks/useAuth";
import { AuthForm } from "@/modules/auth/components";

/**
 * Welcome Page
 *
 * Landing page for unauthenticated users.
 * Displays the unified authentication form that handles all auth flows:
 * - Sign in
 * - Sign up
 * - Password reset
 * - Federated authentication
 *
 * Redirects to dashboard if user is already authenticated.
 */
const Welcome = () => {
  const { isAuthenticated } = useAuth();
  const navigate = useNavigate();

  useEffect(() => {
    if (isAuthenticated) {
      navigate("/dashboard");
    }
  }, [isAuthenticated, navigate]);

  return <AuthForm onSuccess={() => navigate("/dashboard")} />;
};

export default Welcome;
