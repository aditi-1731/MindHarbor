import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";
import { Eye, EyeOff, UserPlus, ShieldCheck } from "lucide-react";
import { useAuth, useToast } from "../context/contexts";
import { Card } from "../components/ui/Card";
import { Input } from "../components/ui/Input";
import { Button } from "../components/ui/Button";

const registerSchema = z.object({
  fullName: z.string().min(2, "Please enter at least 2 characters.").max(100),
  email: z.string().email("Please enter a valid email address."),
  password: z
    .string()
    .min(8, "Password must be at least 8 characters long."),
  acknowledgeNonClinical: z.boolean().refine((val) => val === true, {
    message: "Please confirm you understand MindHarbor is a non-clinical companion.",
  }),
});

type RegisterFormValues = z.infer<typeof registerSchema>;

export default function RegisterPage() {
  const { register: registerUser } = useAuth();
  const { showToast } = useToast();
  const navigate = useNavigate();
  const [showPassword, setShowPassword] = useState(false);
  const [serverError, setServerError] = useState<string | null>(null);

  const {
    register,
    handleSubmit,
    formState: { errors, isSubmitting },
  } = useForm<RegisterFormValues>({
    resolver: zodResolver(registerSchema),
    defaultValues: {
      acknowledgeNonClinical: false,
    },
  });

  const onSubmit = async (values: RegisterFormValues) => {
    setServerError(null);
    try {
      await registerUser(values.email, values.password, values.fullName);
      showToast("Welcome to MindHarbor! Your space is ready.", "success");
      navigate("/app", { replace: true });
    } catch (err: unknown) {
      const detail =
        (err as { response?: { data?: { detail?: string } } })?.response?.data?.detail ||
        "Could not create account. Please try again.";
      setServerError(detail);
    }
  };

  return (
    <div className="mx-auto flex max-w-md flex-col justify-center px-4 py-12 sm:py-16">
      <Card className="p-7 sm:p-8">
        <div className="text-center">
          <h1 className="text-2xl font-bold text-[#1e2d2b] dark:text-white">
            Create your MindHarbor space
          </h1>
          <p className="mt-1.5 text-sm text-[#5b6e6b] dark:text-[#98b0ac]">
            Private self-reflection, mood check-ins, and calm breathing.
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
              htmlFor="reg-name"
              className="mb-1.5 block text-xs font-semibold text-[#314542] dark:text-[#cde0dd]"
            >
              First Name or Nickname
            </label>
            <Input
              id="reg-name"
              type="text"
              autoComplete="name"
              placeholder="e.g., Aarav"
              {...register("fullName")}
            />
            {errors.fullName && (
              <p className="mt-1 text-xs text-red-600 dark:text-red-400">
                {errors.fullName.message}
              </p>
            )}
          </div>

          <div>
            <label
              htmlFor="reg-email"
              className="mb-1.5 block text-xs font-semibold text-[#314542] dark:text-[#cde0dd]"
            >
              Email Address
            </label>
            <Input
              id="reg-email"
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
            <label
              htmlFor="reg-password"
              className="mb-1.5 block text-xs font-semibold text-[#314542] dark:text-[#cde0dd]"
            >
              Password (minimum 8 characters)
            </label>
            <div className="relative">
              <Input
                id="reg-password"
                type={showPassword ? "text" : "password"}
                autoComplete="new-password"
                placeholder="Choose a strong password"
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

          <div className="rounded-xl border border-[#dce6e4] bg-[#f7faf9] p-3.5 dark:border-[#223338] dark:bg-[#0f181b]">
            <label className="flex items-start gap-2.5 text-xs leading-relaxed text-[#425552] dark:text-[#b4c7c4] cursor-pointer">
              <input
                type="checkbox"
                className="mt-0.5 h-4 w-4 rounded border-[#b8cbc8] accent-[#2b7a78]"
                {...register("acknowledgeNonClinical")}
              />
              <span>
                I understand MindHarbor is a <strong>non-clinical self-reflection companion</strong>, not therapy, diagnosis, or medical advice.
              </span>
            </label>
            {errors.acknowledgeNonClinical && (
              <p className="mt-1.5 text-xs text-red-600 dark:text-red-400">
                {errors.acknowledgeNonClinical.message}
              </p>
            )}
          </div>

          <Button type="submit" className="w-full" size="lg" disabled={isSubmitting}>
            <UserPlus className="h-4 w-4" />
            {isSubmitting ? "Creating account..." : "Create Free Account"}
          </Button>
        </form>

        <p className="mt-6 text-center text-xs text-[#5b6e6b] dark:text-[#98b0ac]">
          Already have an account?{" "}
          <Link
            to="/login"
            className="font-semibold text-[#2b7a78] hover:underline dark:text-[#5eead4]"
          >
            Sign in
          </Link>
        </p>

        <div className="mt-5 flex items-center justify-center gap-1.5 border-t border-[#ebf1f0] pt-4 text-[11px] text-[#708582] dark:border-[#203035]">
          <ShieldCheck className="h-3.5 w-3.5 text-[#2b7a78] dark:text-[#5eead4]" />
          <span>Argon2 password hashing • Export or delete anytime</span>
        </div>
      </Card>
    </div>
  );
}
