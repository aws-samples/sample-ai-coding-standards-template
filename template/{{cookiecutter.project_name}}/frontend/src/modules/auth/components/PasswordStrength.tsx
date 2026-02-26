import { useMemo } from "react";
import { cn } from "@/utils/utils";

interface PasswordStrengthProps {
  password: string;
}

interface StrengthResult {
  score: number;
  label: string;
  color: string;
}

/**
 * Calculate password strength
 * Returns score 0-4 based on various criteria
 */
function calculatePasswordStrength(password: string): StrengthResult {
  if (!password) {
    return { score: 0, label: "", color: "" };
  }

  let score = 0;

  // Length check
  if (password.length >= 8) score++;
  if (password.length >= 12) score++;

  // Character variety checks
  if (/[a-z]/.test(password) && /[A-Z]/.test(password)) score++;
  if (/\d/.test(password)) score++;
  if (/[^a-zA-Z0-9]/.test(password)) score++;

  // Cap at 4
  score = Math.min(score, 4);

  const labels = ["", "Weak", "Fair", "Good", "Strong"];
  const colors = [
    "",
    "bg-destructive",
    "bg-orange-500",
    "bg-yellow-500",
    "bg-green-500",
  ];

  return {
    score,
    label: labels[score],
    color: colors[score],
  };
}

/**
 * Password Strength Indicator
 * Visual feedback for password quality
 */
export function PasswordStrength({ password }: PasswordStrengthProps) {
  const strength = useMemo(
    () => calculatePasswordStrength(password),
    [password],
  );

  if (!password) return null;

  return (
    <div className="space-y-2">
      <div className="flex gap-1">
        {[1, 2, 3, 4].map((level) => (
          <div
            key={level}
            className={cn(
              "h-1 flex-1 rounded-full transition-colors",
              level <= strength.score ? strength.color : "bg-muted",
            )}
          />
        ))}
      </div>
      {strength.label && (
        <p className="text-xs text-muted-foreground">
          Password strength:{" "}
          <span className="font-medium">{strength.label}</span>
        </p>
      )}
    </div>
  );
}
