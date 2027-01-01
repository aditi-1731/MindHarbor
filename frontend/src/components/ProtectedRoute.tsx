import { Navigate, Outlet, useLocation } from "react-router-dom";
import { useAuth } from "../context/contexts";
import { Skeleton } from "./ui/Badge";

interface LocationState {
  from?: {
    pathname: string;
    search?: string;
    hash?: string;
  };
}

function AuthLoadingScreen() {
  return (
    <div
      role="status"
      aria-label="Checking session"
      className="flex min-h-screen items-center justify-center bg-[#f6f8f7] p-6 dark:bg-[#0f171a]"
    >
      <div className="w-full max-w-md space-y-4">
        <Skeleton className="h-8 w-48" />
        <Skeleton className="h-32 w-full" />
        <Skeleton className="h-10 w-32" />
      </div>
    </div>
  );
}

export function ProtectedRoute() {
  const { isAuthenticated, isLoading } = useAuth();
  const location = useLocation();

  if (isLoading) {
    return <AuthLoadingScreen />;
  }

  if (!isAuthenticated) {
    return <Navigate to="/login" state={{ from: location }} replace />;
  }

  return <Outlet />;
}

export function GuestOnlyRoute() {
  const { isAuthenticated, isLoading } = useAuth();
  const location = useLocation();

  if (isLoading) {
    return <AuthLoadingScreen />;
  }

  if (isAuthenticated) {
    const from = (location.state as LocationState | null)?.from;
    const target = from
      ? `${from.pathname}${from.search ?? ""}${from.hash ?? ""}`
      : "/app";
    return <Navigate to={target} replace />;
  }

  return <Outlet />;
}
