import { useState, useEffect } from "react";
import { fetchAuthSession } from "aws-amplify/auth";
import { useAuth } from "./useAuth";

/**
 * Hook to get the current authentication token
 *
 * @returns Object with token and loading state
 */
export function useAuthToken() {
  const { isAuthenticated } = useAuth();
  const [token, setToken] = useState<string | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<Error | null>(null);

  useEffect(() => {
    let isMounted = true;

    const getToken = async () => {
      if (!isAuthenticated) {
        setToken(null);
        setIsLoading(false);
        return;
      }

      try {
        setIsLoading(true);
        const session = await fetchAuthSession({ forceRefresh: false });
        const idToken = session.tokens?.idToken?.toString();

        if (isMounted) {
          setToken(idToken || null);
          setError(null);
        }
      } catch (err) {
        if (isMounted) {
          setError(
            err instanceof Error ? err : new Error("Failed to get token"),
          );
          setToken(null);
        }
      } finally {
        if (isMounted) {
          setIsLoading(false);
        }
      }
    };

    getToken();

    return () => {
      isMounted = false;
    };
  }, [isAuthenticated]);

  return { token, isLoading, error };
}
