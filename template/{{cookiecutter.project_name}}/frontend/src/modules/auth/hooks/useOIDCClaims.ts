import { useEffect, useState } from "react";
import { fetchAuthSession } from "aws-amplify/auth";
import { STANDARD_OIDC_CLAIMS } from "../constants";

/**
 * Interface for OIDC custom claims
 * Allows any string key with string or undefined values
 */
export interface OIDCClaims {
  [key: string]: string | undefined;
}

/**
 * Hook to extract custom OIDC claims from the ID token
 *
 * Extracts all non-standard claims from the ID token payload and converts
 * them to strings for consistent display. Standard OIDC claims are filtered out.
 *
 * @returns Object with claims, loading state, and error
 */
export function useOIDCClaims() {
  const [claims, setClaims] = useState<OIDCClaims | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<Error | null>(null);

  useEffect(() => {
    async function loadClaims() {
      try {
        const session = await fetchAuthSession();
        const idToken = session.tokens?.idToken;

        if (!idToken) {
          setClaims(null);
          return;
        }

        // Extract ALL custom claims from token payload dynamically
        const payload = idToken.payload;
        const customClaims: OIDCClaims = {};

        // Extract all non-standard claims dynamically
        // Convert all values to strings for consistent display
        for (const [key, value] of Object.entries(payload)) {
          if (
            !STANDARD_OIDC_CLAIMS.has(key) &&
            value !== null &&
            value !== undefined
          ) {
            // Convert to string: primitives directly, objects/arrays as JSON
            customClaims[key] =
              typeof value === "object" ? JSON.stringify(value) : String(value);
          }
        }

        setClaims(customClaims);
      } catch (err) {
        setError(err as Error);
      } finally {
        setLoading(false);
      }
    }

    loadClaims();
  }, []);

  return { claims, loading, error };
}
