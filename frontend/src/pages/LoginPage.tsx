import { useState } from "react";
import { Link, useLocation, useNavigate } from "react-router-dom";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";
import { Eye, EyeOff, LogIn, ShieldCheck } from "lucide-react";
import { useAuth, useToast } from "../context/contexts";
import { Card } from "../components/ui/Card";
import { Input } from "../components/ui/Input";
import { Button } from "../components/ui/Button";

const loginSchema = z.object({
  email: z.string().email("Please enter a valid email address."),
  password: z.string().min(1, "Please enter your password."),
});

type LoginFormValues = z.infer<typeof loginSchema>;

export default function LoginPage() {
  const { login } = useAuth();
  const { showToast } = useToast();
  const navigate = useNavigate();
  const location = useLocation();
  const [showPassword, setShowPassword] = useState(false);
  const [serverError, setServerError] = useState<string | null>(null);

  const fromState = (
    location.state as { from?: { pathname: string; search?: string; hash?: string } } | null
  )?.from;
  const from = fromState
    ? `${fromState.pathname}${fromState.search ?? ""}${fromState.hash ?? ""}`
    : "/app";

  const {
    register,
    handleSubmit,
    formState: { errors, isSubmitting },
  } = useForm<LoginFormValues>({
    resolver: zodResolver(loginSchema),
  });

  const onSubmit = async (values: LoginFormValues) => {
    setServerError(null);
    try {
      await login(values.email, values.password);
      showToast("Welcome back to MindHarbor.", "success");
      navigate(from, { replace: true });
    } catch (err: unknown) {
      const detail =
        (err as { response?: { data?: { detail?: string } } })?.response?.data?.detail ||
        "We couldn't sign you in. Please check your email and password.";
      setServerError(detail);
    }
  };

  return (
    <div className="mx-auto flex max-w-md flex-col justify-center px-4 py-14 sm:py-20">
      <Card className="p-7 sm:p-8">
        <div className="text-center">
          <h1 className="text-2xl font-bold text-[#1e2d2b] dark:text-white">
            Welcome back
          </h1>
          <p className="mt-1.5 text-sm text-[#5b6e6b] dark:text-[#98b0ac]">
            Sign in to continue your private reflection space.
          </p>
        </div>

        {serverError && (
          <div
            role="alert"
            className="mt-5 rounded-xl border border-red-200 bg-red-50 px-4 py-3 text-xs text-red-700 dark:border-red-900/60 dark:bg-red-950/30 dark:text-red-300"
          >
            {serverError}
          </div>
        )}

        <form onSubmit={handleSubmit(onSubmit)} className="mt-6 space-y-4" noValidate>
          <div>
            <label
              htmlFor="login-email"
              className="mb-1.5 block text-xs font-semibold text-[#314542] dark:text-[#cde0dd]"
            >
              Email Address
            </label>
            <Input
              id="login-email"
              type="email"
              autoComplete="email"
              placeholder="you@example.com"
              {...register("email")}
            />
            {errors.email && (
              <p className="mt-1 text-xs text-red-600 dark:text-red-400">
                {errors.email.message}
              </p>
            )}
          </div>

          <div>
            <div className="mb-1.5 flex items-center justify-between">
              <label
                htmlFor="login-password"
                className="text-xs font-semibold text-[#314542] dark:text-[#cde0dd]"
              >
                Password
              </label>
              <Link
                to="/forgot-password"
                className="text-xs font-medium text-[#2b7a78] hover:underline dark:text-[#5eead4]"
              >
                Forgot password?
              </Link>
            </div>
            <div className="relative">
              <Input
                id="login-password"
                type={showPassword ? "text" : "password"}
                autoComplete="current-password"
                placeholder="Enter your password"
                className="pr-10"
                {...register("password")}
              />
              <button
                type="button"
                onClick={() => setShowPassword((v) => !v)}
                aria-label={showPassword ? "Hide password" : "Show password"}
                className="absolute right-3 top-1/2 -translate-y-1/2 text-[#6b807d] hover:text-[#1e2d2b] dark:hover:text-white cursor-pointer"
              >
                {showPassword ? <EyeOff className="h-4 w-4" /> : <Eye className="h-4 w-4" />}
              </button>
            </div>
            {errors.password && (
              <p className="mt-1 text-xs text-red-600 dark:text-red-400">
                {errors.password.message}
              </p>
            )}
          </div>

          <Button type="submit" className="w-full" size="lg" disabled={isSubmitting}>
            <LogIn className="h-4 w-4" />
            {isSubmitting ? "Signing in..." : "Sign In"}
          </Button>
        </form>

        <p className="mt-6 text-center text-xs text-[#5b6e6b] dark:text-[#98b0ac]">
          New to MindHarbor?{" "}
          <Link
            to="/register"
            className="font-semibold text-[#2b7a78] hover:underline dark:text-[#5eead4]"
          >
            Create a free account
          </Link>
        </p>

        <div className="mt-5 flex items-center justify-center gap-1.5 border-t border-[#ebf1f0] pt-4 text-[11px] text-[#708582] dark:border-[#203035]">
          <ShieldCheck className="h-3.5 w-3.5 text-[#2b7a78] dark:text-[#5eead4]" />
          <span>Non-clinical wellness space • Private &amp; encrypted</span>
        </div>
      </Card>
    </div>
  );
}
