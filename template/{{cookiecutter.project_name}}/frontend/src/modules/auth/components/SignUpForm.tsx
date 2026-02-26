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
import { getAuthErrorMessage, isUserAlreadyConfirmed } from "../utils";
import { AuthLayout } from "./AuthLayout";
import { PasswordStrength } from "./PasswordStrength";
import {
  signUpSchema,
  confirmationSchema,
  type SignUpFormData,
  type ConfirmationFormData,
} from "../schemas/authSchemas";

/**
 * Sign Up Form Component Props
 */
interface SignUpFormProps {
  /** Callback when sign up and confirmation are successful */
  onSuccess?: () => void;
  /** Callback when user wants to go back to sign in */
  onBackToSignIn?: () => void;
}

/**
 * Sign Up Form Component (Presentational)
 *
 * Pure authentication form component that handles sign-up and confirmation
 * without managing navigation. Navigation is delegated to parent component.
 *
 * Features:
 * - Two-step process: signup → confirmation
 * - React Hook Form for form management
 * - Zod validation
 * - Password strength indicator
 * - Auto-focus management
 * - Accessible with ARIA attributes
 *
 * @example
 * ```tsx
 * <SignUpForm
 *   onSuccess={() => navigate("/dashboard")}
 *   onBackToSignIn={() => setView("sign-in")}
 * />
 * ```
 */
export function SignUpForm({
  onSuccess,
  onBackToSignIn,
}: SignUpFormProps = {}) {
  const [needsConfirmation, setNeedsConfirmation] = useState(false);
  const [isLoading, setIsLoading] = useState(false);
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const { toast } = useToast();
  const auth = useAuth();

  if (!auth.signUp || !auth.confirmSignUp) {
    throw new Error("Sign up is only available in native auth mode");
  }

  const { signUp, confirmSignUp, signIn } = auth;

  // Form for signup step
  const signUpForm = useForm<SignUpFormData>({
    resolver: zodResolver(signUpSchema),
    mode: "onChange",
  });

  // Form for confirmation step
  const confirmForm = useForm<ConfirmationFormData>({
    resolver: zodResolver(confirmationSchema),
    mode: "onChange",
  });

  // Auto-focus on first field
  useEffect(() => {
    if (!needsConfirmation) {
      signUpForm.setFocus("email");
    } else {
      confirmForm.setFocus("code");
    }
  }, [needsConfirmation, signUpForm, confirmForm]);

  // Watch password for strength indicator
  const watchPassword = signUpForm.watch("password");

  const onSignUpSubmit = async (data: SignUpFormData) => {
    setIsLoading(true);

    try {
      await signUp(data.email, data.password);
      setEmail(data.email);
      setPassword(data.password);
      setNeedsConfirmation(true);
      toast({
        title: "Verification code sent",
        description: "Please check your email for the confirmation code.",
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

  const onConfirmSubmit = async (data: ConfirmationFormData) => {
    setIsLoading(true);

    try {
      try {
        await confirmSignUp(email, data.code);
      } catch (error) {
        if (!isUserAlreadyConfirmed(error)) {
          throw error;
        }
      }

      toast({
        title: "Account confirmed",
        description: "Signing you in...",
      });
      await signIn(email, password);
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
    <AuthLayout
      title={needsConfirmation ? "Confirm Account" : "Create Account"}
    >
      {!needsConfirmation ? (
        /* Step 1: Sign Up */
        <form
          onSubmit={signUpForm.handleSubmit(onSignUpSubmit)}
          className="space-y-6"
        >
          {/* Email Field */}
          <div className="space-y-2">
            <Label htmlFor="email">Email</Label>
            <Input
              id="email"
              type="email"
              placeholder="Enter your email"
              autoComplete="email"
              aria-invalid={
                signUpForm.formState.errors.email ? "true" : "false"
              }
              aria-describedby={
                signUpForm.formState.errors.email ? "email-error" : undefined
              }
              {...signUpForm.register("email")}
            />
            {signUpForm.formState.errors.email && (
              <p id="email-error" className="text-sm text-destructive">
                {signUpForm.formState.errors.email.message}
              </p>
            )}
          </div>

          {/* Password Field */}
          <div className="space-y-2">
            <Label htmlFor="password">Password</Label>
            <Input
              id="password"
              type="password"
              placeholder="Create a password (min 8 chars)"
              autoComplete="new-password"
              aria-invalid={
                signUpForm.formState.errors.password ? "true" : "false"
              }
              aria-describedby={
                signUpForm.formState.errors.password
                  ? "password-error"
                  : "password-strength"
              }
              {...signUpForm.register("password")}
            />
            {signUpForm.formState.errors.password && (
              <p id="password-error" className="text-sm text-destructive">
                {signUpForm.formState.errors.password.message}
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
            disabled={isLoading || !signUpForm.formState.isValid}
          >
            {isLoading ? "Creating account..." : "Create Account"}
          </Button>
        </form>
      ) : (
        /* Step 2: Confirmation */
        <form
          onSubmit={confirmForm.handleSubmit(onConfirmSubmit)}
          className="space-y-6"
        >
          {/* Info Alert */}
          <Alert>
            <AlertDescription>
              We've sent a 6-digit confirmation code to <strong>{email}</strong>
              . Please enter it below.
            </AlertDescription>
          </Alert>

          {/* Confirmation Code Field */}
          <div className="space-y-2">
            <Label htmlFor="code">Confirmation Code</Label>
            <Input
              id="code"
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

          {/* Submit Button */}
          <Button
            type="submit"
            className="w-full"
            disabled={isLoading || !confirmForm.formState.isValid}
          >
            {isLoading ? "Confirming..." : "Confirm Account"}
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
