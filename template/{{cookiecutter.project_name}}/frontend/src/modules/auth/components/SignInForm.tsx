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
import { signInSchema, type SignInFormData } from "../schemas/authSchemas";

interface SignInFormProps {
  onCreateAccount?: () => void;
  onResetPassword?: () => void;
  onSuccess?: () => void;
}

/**
 * Sign In Form Component (Enhanced)
 * - React Hook Form for better form management
 * - Zod validation for robust client-side validation
 * - Improved error display with Alert component
 * - Auto-focus on first field
 * - Better accessibility with ARIA attributes
 */
export function SignInForm({
  onCreateAccount,
  onResetPassword,
  onSuccess,
}: SignInFormProps = {}) {
  const [isLoading, setIsLoading] = useState(false);
  const [errorMessage, setErrorMessage] = useState("");
  const { toast } = useToast();
  const { signIn } = useAuth();

  const {
    register,
    handleSubmit,
    formState: { errors, isValid },
    setFocus,
  } = useForm<SignInFormData>({
    resolver: zodResolver(signInSchema),
    mode: "onChange",
  });

  // Auto-focus on email field when component mounts
  useEffect(() => {
    setFocus("email");
  }, [setFocus]);

  const onSubmit = async (data: SignInFormData) => {
    setIsLoading(true);
    setErrorMessage("");

    try {
      await signIn(data.email, data.password);
      onSuccess?.();
    } catch (error) {
      const message = getAuthErrorMessage(error);
      setErrorMessage(message);
      toast({
        title: "Authentication failed",
        description: message,
        variant: "destructive",
      });
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <AuthLayout title="Sign In">
      <form onSubmit={handleSubmit(onSubmit)} className="space-y-6">
        {/* Email Field */}
        <div className="space-y-2">
          <Label htmlFor="email">Email</Label>
          <Input
            id="email"
            type="email"
            placeholder="Enter your email"
            autoComplete="email"
            aria-invalid={errors.email ? "true" : "false"}
            aria-describedby={errors.email ? "email-error" : undefined}
            {...register("email")}
          />
          {errors.email && (
            <p id="email-error" className="text-sm text-destructive">
              {errors.email.message}
            </p>
          )}
        </div>

        {/* Password Field */}
        <div className="space-y-2">
          <Label htmlFor="password">Password</Label>
          <Input
            id="password"
            type="password"
            placeholder="Enter your password"
            autoComplete="current-password"
            aria-invalid={errors.password ? "true" : "false"}
            aria-describedby={errors.password ? "password-error" : undefined}
            {...register("password")}
          />
          {errors.password && (
            <p id="password-error" className="text-sm text-destructive">
              {errors.password.message}
            </p>
          )}
        </div>

        {/* Global Error Alert */}
        {errorMessage && (
          <Alert variant="destructive">
            <AlertCircle className="h-4 w-4" />
            <AlertDescription>{errorMessage}</AlertDescription>
          </Alert>
        )}

        {/* Submit Button */}
        <Button
          type="submit"
          className="w-full"
          disabled={isLoading || !isValid}
        >
          {isLoading ? "Signing in..." : "Sign In"}
        </Button>
      </form>

      {/* Links */}
      <div className="mt-6 flex justify-between text-sm">
        <button
          type="button"
          onClick={onResetPassword}
          className="text-primary hover:underline focus:outline-none focus:ring-2 focus:ring-primary focus:ring-offset-2 rounded"
        >
          Reset Password
        </button>
        <button
          type="button"
          onClick={onCreateAccount}
          className="text-primary hover:underline focus:outline-none focus:ring-2 focus:ring-primary focus:ring-offset-2 rounded"
        >
          Create Account
        </button>
      </div>
    </AuthLayout>
  );
}
