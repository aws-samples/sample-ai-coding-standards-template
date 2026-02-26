/**
 * Simple auth logging - KISS principle
 * Logs auth operations for debugging
 */

const isDev = import.meta.env.DEV;

export const authLog = {
  start: (action: string, data?: unknown) => {
    if (isDev) console.log("🚀 [Auth]", action, data || "");
  },

  success: (action: string, data?: unknown) => {
    if (isDev) console.log("✅ [Auth] - success", action, data || "");
  },

  error: (action: string, error: unknown, data?: Record<string, unknown>) => {
    if (isDev) console.error("❌ [Auth] - failed", action, { error, ...data });
  },
};
