import { useState, useEffect } from "react";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { AlertCircle } from "lucide-react";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Button } from "@/components/ui/button";
import { Alert, AlertDescription } from "@/components/ui/alert";
import { useToast } from "@/hooks/use-toast";
import { useAuth } from "@/hooks/useAuth";
import { getAuthErrorMessage } from "../utils";
import { AuthLayout } from "./AuthLayout";
import { PasswordStrength } from "./PasswordStrength";
import {
  resetPasswordRequestSchema,
  resetPasswordConfirmSchema,
  type ResetPasswordRequestFormData,
  type ResetPasswordConfirmFormData,
} from "../schemas/authSchemas";

/**
 * Reset Password Form Component Props
 */
interface ResetPasswordFormProps {
  /** Callback when password reset is successful */
  onSuccess?: () => void;
  /** Callback when user wants to go back to sign in */
  onBackToSignIn?: () => void;
}

/**
 * Reset Password Form Component (Presentational)
 *
 * Pure authentication form component that handles password reset
 * without managing navigation. Navigation is delegated to parent component.
 *
 * Features:
 * - Two-step process: request → confirm
 * - React Hook Form for form management
 * - Zod validation
 * - Password strength indicator
 * - Auto-focus management
 * - Accessible with ARIA attributes
 *
 * @example
 * ```tsx
 * <ResetPasswordForm
 *   onSuccess={() => setView("sign-in")}
 *   onBackToSignIn={() => setView("sign-in")}
 * />
 * ```
 */
export function ResetPasswordForm({
  onSuccess,
  onBackToSignIn,
}: ResetPasswordFormProps = {}) {
  const [codeSent, setCodeSent] = useState(false);
  const [isLoading, setIsLoading] = useState(false);
  const [email, setEmail] = useState("");
  const { toast } = useToast();
  const auth = useAuth();

  if (!auth.resetPassword || !auth.confirmResetPassword) {
    throw new Error("Password reset is only available in native auth mode");
  }

  const { resetPassword, confirmResetPassword } = auth;

  // Form for request step
  const requestForm = useForm<ResetPasswordRequestFormData>({
    resolver: zodResolver(resetPasswordRequestSchema),
    mode: "onChange",
  });

  // Form for confirm step
  const confirmForm = useForm<ResetPasswordConfirmFormData>({
    resolver: zodResolver(resetPasswordConfirmSchema),
    mode: "onChange",
  });

  // Auto-focus on first field
  useEffect(() => {
    if (!codeSent) {
      requestForm.setFocus("email");
    } else {
      confirmForm.setFocus("code");
    }
  }, [codeSent, requestForm, confirmForm]);

  // Watch password for strength indicator
  const watchPassword = confirmForm.watch("newPassword");

  const onRequestSubmit = async (data: ResetPasswordRequestFormData) => {
    setIsLoading(true);

    try {
      await resetPassword(data.email);
      setEmail(data.email);
      setCodeSent(true);
      toast({
        title: "Verification code sent",
        description: "Please check your email for the reset code.",
      });
    } catch (error) {
      toast({
        title: "Error",
        description: getAuthErrorMessage(error),
        variant: "destructive",
      });
    } finally {
      setIsLoading(false);
    }
  };

  const onConfirmSubmit = async (data: ResetPasswordConfirmFormData) => {
    setIsLoading(true);

    try {
      await confirmResetPassword(email, data.code, data.newPassword);
      toast({
        title: "Password reset successful",
        description: "You can now sign in with your new password.",
      });
      onSuccess?.();
    } catch (error) {
      toast({
        title: "Error",
        description: getAuthErrorMessage(error),
        variant: "destructive",
      });
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <AuthLayout title={codeSent ? "Confirm Reset" : "Reset Password"}>
      {!codeSent ? (
        /* Step 1: Request Reset */
        <form
          onSubmit={requestForm.handleSubmit(onRequestSubmit)}
          className="space-y-6"
        >
          {/* Info Alert */}
          <Alert>
            <AlertDescription>
              Enter your email address and we'll send you a verification code to
              reset your password.
            </AlertDescription>
          </Alert>

          {/* Email Field */}
          <div className="space-y-2">
            <Label htmlFor="email">Email</Label>
            <Input
              id="email"
              type="email"
              placeholder="Enter your email"
              autoComplete="email"
              aria-invalid={
                requestForm.formState.errors.email ? "true" : "false"
              }
              aria-describedby={
                requestForm.formState.errors.email ? "email-error" : undefined
              }
              {...requestForm.register("email")}
            />
            {requestForm.formState.errors.email && (
              <p id="email-error" className="text-sm text-destructive">
                {requestForm.formState.errors.email.message}
              </p>
            )}
          </div>

          {/* Submit Button */}
          <Button
            type="submit"
            className="w-full"
            disabled={isLoading || !requestForm.formState.isValid}
          >
            {isLoading ? "Sending code..." : "Send Code"}
          </Button>
        </form>
      ) : (
        /* Step 2: Confirm Reset */
        <form
          onSubmit={confirmForm.handleSubmit(onConfirmSubmit)}
          className="space-y-6"
        >
          {/* Info Alert */}
          <Alert>
            <AlertDescription>
              We've sent a 6-digit verification code to <strong>{email}</strong>
              . Enter it below along with your new password.
            </AlertDescription>
          </Alert>

          {/* Verification Code Field */}
          <div className="space-y-2">
            <Label htmlFor="code">Verification Code</Label>
            <Input
              id="code"
              name="code"
              type="text"
              placeholder="Enter 6-digit code"
              maxLength={6}
              inputMode="numeric"
              pattern="[0-9]*"
              aria-invalid={
                confirmForm.formState.errors.code ? "true" : "false"
              }
              aria-describedby={
                confirmForm.formState.errors.code ? "code-error" : undefined
              }
              {...confirmForm.register("code")}
            />
            {confirmForm.formState.errors.code && (
              <p id="code-error" className="text-sm text-destructive">
                {confirmForm.formState.errors.code.message}
              </p>
            )}
          </div>

          {/* New Password Field */}
          <div className="space-y-2">
            <Label htmlFor="new-password">New Password</Label>
            <Input
              id="new-password"
              type="password"
              placeholder="Enter new password (min 8 chars)"
              autoComplete="new-password"
              aria-invalid={
                confirmForm.formState.errors.newPassword ? "true" : "false"
              }
              aria-describedby={
                confirmForm.formState.errors.newPassword
                  ? "password-error"
                  : "password-strength"
              }
              {...confirmForm.register("newPassword")}
            />
            {confirmForm.formState.errors.newPassword && (
              <p id="password-error" className="text-sm text-destructive">
                {confirmForm.formState.errors.newPassword.message}
              </p>
            )}
            <div id="password-strength" aria-live="polite">
              <PasswordStrength password={watchPassword || ""} />
            </div>
          </div>

          {/* Submit Button */}
          <Button
            type="submit"
            className="w-full"
            disabled={isLoading || !confirmForm.formState.isValid}
          >
            {isLoading ? "Resetting password..." : "Reset Password"}
          </Button>
        </form>
      )}

      {/* Back Link */}
      <p className="mt-6 text-center text-sm">
        <button
          type="button"
          onClick={onBackToSignIn}
          className="text-primary hover:underline focus:outline-none focus:ring-2 focus:ring-primary focus:ring-offset-2 rounded"
        >
          Back to Sign In
        </button>
      </p>
    </AuthLayout>
  );
}
