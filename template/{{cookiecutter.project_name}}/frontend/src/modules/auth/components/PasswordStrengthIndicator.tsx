import { useMemo } from "react";
import { cn } from "@/lib/utils";

interface PasswordStrengthIndicatorProps {
  password: string;
}

type StrengthLevel = "weak" | "fair" | "good" | "strong";

interface StrengthInfo {
  level: StrengthLevel;
  label: string;
  color: string;
  width: string;
}

function calculatePasswordStrength(password: string): StrengthInfo {
  if (!password) {
    return { level: "weak", label: "", color: "", width: "0%" };
  }

  let strength = 0;

  // Length check
  if (password.length >= 8) strength += 1;
  if (password.length >= 12) strength += 1;

  // Character variety checks
  if (/[a-z]/.test(password)) strength += 1;
  if (/[A-Z]/.test(password)) strength += 1;
  if (/[0-9]/.test(password)) strength += 1;
  if (/[^a-zA-Z0-9]/.test(password)) strength += 1;

  if (strength <= 2) {
    return {
      level: "weak",
      label: "Weak",
      color: "bg-destructive",
      width: "25%",
    };
  }
  if (strength <= 4) {
    return {
      level: "fair",
      label: "Fair",
      color: "bg-orange-500",
      width: "50%",
    };
  }
  if (strength <= 5) {
    return {
      level: "good",
      label: "Good",
      color: "bg-yellow-500",
      width: "75%",
    };
  }
  return {
    level: "strong",
    label: "Strong",
    color: "bg-green-500",
    width: "100%",
  };
}

export function PasswordStrengthIndicator({
  password,
}: PasswordStrengthIndicatorProps) {
  const strength = useMemo(
    () => calculatePasswordStrength(password),
    [password],
  );

  if (!password) return null;

  return (
    <div className="space-y-2">
      <div className="h-2 w-full bg-muted rounded-full overflow-hidden">
        <div
          className={cn("h-full transition-all duration-300", strength.color)}
          style={{ width: strength.width }}
        />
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
