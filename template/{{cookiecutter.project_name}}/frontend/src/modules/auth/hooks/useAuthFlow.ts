import { useReducer, useCallback } from "react";

/**
 * Auth flow views
 */
export type AuthView = "sign-in" | "sign-up" | "reset-password" | "federated";

/**
 * Auth flow state
 */
interface AuthFlowState {
  currentView: AuthView;
  history: AuthView[];
}

/**
 * Auth flow actions
 */
type AuthFlowAction =
  | { type: "NAVIGATE_TO"; view: AuthView }
  | { type: "GO_BACK" }
  | { type: "RESET" };

/**
 * Auth flow reducer
 */
function authFlowReducer(
  state: AuthFlowState,
  action: AuthFlowAction,
): AuthFlowState {
  switch (action.type) {
    case "NAVIGATE_TO":
      return {
        currentView: action.view,
        history: [...state.history, state.currentView],
      };

    case "GO_BACK": {
      if (state.history.length === 0) {
        return state;
      }
      const newHistory = [...state.history];
      const previousView = newHistory.pop()!;
      return {
        currentView: previousView,
        history: newHistory,
      };
    }

    case "RESET":
      return {
        currentView: "sign-in",
        history: [],
      };

    default:
      return state;
  }
}

/**
 * Hook to manage authentication flow state machine
 *
 * Provides a clean API to navigate between auth views:
 * - sign-in
 * - sign-up
 * - reset-password
 * - federated
 *
 * Maintains navigation history for back navigation.
 *
 * @param initialView - Initial view to display (default: "sign-in")
 *
 * @example
 * ```tsx
 * const { currentView, navigateTo, goBack } = useAuthFlow();
 *
 * // Navigate to sign up
 * navigateTo("sign-up");
 *
 * // Go back to previous view
 * goBack();
 * ```
 */
export function useAuthFlow(initialView: AuthView = "sign-in") {
  const [state, dispatch] = useReducer(authFlowReducer, {
    currentView: initialView,
    history: [],
  });

  const navigateTo = useCallback((view: AuthView) => {
    dispatch({ type: "NAVIGATE_TO", view });
  }, []);

  const goBack = useCallback(() => {
    dispatch({ type: "GO_BACK" });
  }, []);

  const reset = useCallback(() => {
    dispatch({ type: "RESET" });
  }, []);

  return {
    currentView: state.currentView,
    canGoBack: state.history.length > 0,
    navigateTo,
    goBack,
    reset,
  };
}
