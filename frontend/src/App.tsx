import { lazy, Suspense } from "react";
import { Navigate, Route, Routes } from "react-router-dom";
import { PublicLayout } from "./components/PublicLayout";
import { DashboardLayout } from "./components/DashboardLayout";
import { GuestOnlyRoute, ProtectedRoute } from "./components/ProtectedRoute";
import { Skeleton } from "./components/ui/Badge";

const LandingPage = lazy(() => import("./pages/LandingPage"));
const AboutSafetyPage = lazy(() => import("./pages/AboutSafetyPage"));
const LoginPage = lazy(() => import("./pages/LoginPage"));
const RegisterPage = lazy(() => import("./pages/RegisterPage"));
const ForgotPasswordPage = lazy(() => import("./pages/ForgotPasswordPage"));
const OverviewPage = lazy(() => import("./pages/OverviewPage"));
const ComingSoonPage = lazy(() => import("./pages/ComingSoonPage"));

function PageLoader() {
  return (
    <div className="mx-auto max-w-4xl space-y-4 p-8">
      <Skeleton className="h-10 w-64" />
      <Skeleton className="h-48 w-full" />
    </div>
  );
}

export default function App() {
  return (
    <Suspense fallback={<PageLoader />}>
      <Routes>
        <Route element={<PublicLayout />}>
          <Route path="/" element={<LandingPage />} />
          <Route path="/about-safety" element={<AboutSafetyPage />} />
          <Route element={<GuestOnlyRoute />}>
            <Route path="/login" element={<LoginPage />} />
            <Route path="/register" element={<RegisterPage />} />
          </Route>
          <Route path="/forgot-password" element={<ForgotPasswordPage />} />
        </Route>

        <Route element={<ProtectedRoute />}>
          <Route path="/app" element={<DashboardLayout />}>
            <Route index element={<OverviewPage />} />
            <Route
              path="companion"
              element={
                <ComingSoonPage
                  title="AI Companion"
                  description="Your supportive, non-clinical reflective chat space will arrive in Week 3."
                />
              }
            />
            <Route
              path="check-ins"
              element={
                <ComingSoonPage
                  title="My Check-ins"
                  description="Daily mood, sleep, and reflection check-ins with trends will arrive in Week 4."
                />
              }
            />
            <Route
              path="activities"
              element={
                <ComingSoonPage
                  title="Activities"
                  description="Guided breathing exercises and grounding practices will arrive in Week 4."
                />
              }
            />
            <Route
              path="learn"
              element={
                <ComingSoonPage
                  title="Learn"
                  description="Curated wellness awareness articles and reflection guides will arrive in Week 4."
                />
              }
            />
            <Route
              path="support"
              element={
                <ComingSoonPage
                  title="Support Centre"
                  description="Dedicated helpline directories and safety guides will arrive in Week 4. For immediate crisis resources, use the safety disclaimer link below."
                />
              }
            />
            <Route path="*" element={<Navigate to="/app" replace />} />
          </Route>
        </Route>

        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </Suspense>
  );
}
