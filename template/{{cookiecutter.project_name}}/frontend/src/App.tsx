import { Toaster } from "@/components/ui/toaster";
import { Toaster as Sonner } from "@/components/ui/sonner";
import { TooltipProvider } from "@/components/ui/tooltip";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { BrowserRouter, Routes, Route, Navigate } from "react-router-dom";
import { AuthProvider } from "@/modules/auth/providers/AuthProvider";
import Welcome from "./pages/Welcome";
import Dashboard from "./pages/Dashboard";

const queryClient = new QueryClient();

/**
 * Main Application Component
 *
 * Simplified routing with only two pages:
 * - Welcome: Landing page with unified auth form
 * - Dashboard: Protected page for authenticated users
 *
 * All authentication flows (sign-in, sign-up, password reset, federated)
 * are handled within the Welcome page via the AuthForm component.
 */
const App = () => (
  <QueryClientProvider client={queryClient}>
    <AuthProvider>
      <TooltipProvider>
        <Toaster />
        <Sonner />
        <BrowserRouter>
          <Routes>
            <Route path="/" element={<Welcome />} />
            <Route path="/dashboard" element={<Dashboard />} />
            {/* Redirect all unknown routes to welcome page */}
            <Route path="*" element={<Navigate to="/" replace />} />
          </Routes>
        </BrowserRouter>
      </TooltipProvider>
    </AuthProvider>
  </QueryClientProvider>
);

export default App;
