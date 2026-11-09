import { Navigate, useLocation } from "react-router-dom";
import { useAuthStore } from "@/features/auth/stores/auth";

interface ProtectedRouteProps {
  children: React.ReactNode;
}

export function ProtectedRoute({ children }: ProtectedRouteProps) {
  const access = useAuthStore((s) => s.access);
  const user = useAuthStore((s) => s.user);
  const location = useLocation();

  if (!access || !user) {
    return <Navigate to="/login" replace state={{ from: location }} />;
  }

  // Onboarding redirect is handled at the auth entry points (LoginPage /
  // RegisterPage) — NOT here. A persistent guard bounced already-onboarded
  // users out of e.g. /profile whenever the profile was momentarily stale
  // (pre-/me-refetch), so it lives only where the user actually authenticates.
  return <>{children}</>;
}
