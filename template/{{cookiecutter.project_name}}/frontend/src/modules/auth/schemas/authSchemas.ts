import { z } from "zod";

/**
 * Sign In Schema
 */
export const signInSchema = z.object({
  email: z
    .string()
    .min(1, "Email is required")
    .email("Please enter a valid email address"),
  password: z
    .string()
    .min(1, "Password is required")
    .min(8, "Password must be at least 8 characters"),
});

export type SignInFormData = z.infer<typeof signInSchema>;

/**
 * Sign Up Schema
 */
export const signUpSchema = z.object({
  email: z
    .string()
    .min(1, "Email is required")
    .email("Please enter a valid email address"),
  password: z
    .string()
    .min(8, "Password must be at least 8 characters")
    .regex(
      /^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)/,
      "Password must contain at least one uppercase letter, one lowercase letter, and one number",
    ),
});

export type SignUpFormData = z.infer<typeof signUpSchema>;

/**
 * Confirmation Code Schema
 */
export const confirmationSchema = z.object({
  code: z
    .string()
    .min(1, "Confirmation code is required")
    .regex(/^\d{6}$/, "Confirmation code must be 6 digits"),
});

export type ConfirmationFormData = z.infer<typeof confirmationSchema>;

/**
 * Reset Password Request Schema
 */
export const resetPasswordRequestSchema = z.object({
  email: z
    .string()
    .min(1, "Email is required")
    .email("Please enter a valid email address"),
});

export type ResetPasswordRequestFormData = z.infer<
  typeof resetPasswordRequestSchema
>;

/**
 * Reset Password Confirm Schema
 */
export const resetPasswordConfirmSchema = z.object({
  code: z
    .string()
    .min(1, "Verification code is required")
    .regex(/^\d{6}$/, "Verification code must be 6 digits"),
  newPassword: z
    .string()
    .min(8, "Password must be at least 8 characters")
    .regex(
      /^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)/,
      "Password must contain at least one uppercase letter, one lowercase letter, and one number",
    ),
});

export type ResetPasswordConfirmFormData = z.infer<
  typeof resetPasswordConfirmSchema
>;
