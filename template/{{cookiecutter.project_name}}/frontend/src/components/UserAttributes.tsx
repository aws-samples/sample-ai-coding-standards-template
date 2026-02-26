import React from "react";
import Container from "@cloudscape-design/components/container";
import Header from "@cloudscape-design/components/header";
import ColumnLayout from "@cloudscape-design/components/column-layout";
import { OIDCClaims } from "../modules/auth/hooks/useOIDCClaims";

interface UserAttributesProps {
  claims: OIDCClaims | null;
}

// Helper function to format claim keys into readable labels
function formatClaimLabel(key: string): string {
  return key
    .split("_")
    .map((word) => word.charAt(0).toUpperCase() + word.slice(1))
    .join(" ");
}

export function UserAttributes({ claims }: UserAttributesProps) {
  if (!claims || Object.keys(claims).length === 0) {
    return null;
  }

  return (
    <Container header={<Header variant="h2">User Attributes</Header>}>
      <ColumnLayout columns={2} variant="text-grid">
        {Object.entries(claims).map(([key, value]) => (
          <div key={key}>
            <div className="text-sm text-[hsl(var(--muted-foreground))]">
              {formatClaimLabel(key)}
            </div>
            <div className="font-medium text-[hsl(var(--foreground))]">
              {value || "Not available"}
            </div>
          </div>
        ))}
      </ColumnLayout>
    </Container>
  );
}
