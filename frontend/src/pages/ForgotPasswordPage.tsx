import { useState } from "react";
import { Link } from "react-router-dom";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";
import { ArrowLeft, MailCheck, KeyRound } from "lucide-react";
import { Card } from "../components/ui/Card";
import { Input } from "../components/ui/Input";
import { Button } from "../components/ui/Button";

const forgotSchema = z.object({
  email: z.string().email("Please enter a valid email address."),
});

type ForgotFormValues = z.infer<typeof forgotSchema>;

export default function ForgotPasswordPage() {
  const [submittedEmail, setSubmittedEmail] = useState<string | null>(null);

  const {
    register,
    handleSubmit,
    formState: { errors },
  } = useForm<ForgotFormValues>({
    resolver: zodResolver(forgotSchema),
  });

  // TODO(email): Wire up transactional SMTP/Resend reset endpoint when email provider is configured.
  const onSubmit = (values: ForgotFormValues) => {
    setSubmittedEmail(values.email);
  };

  return (
    <div className="mx-auto flex max-w-md flex-col justify-center px-4 py-14 sm:py-20">
      <Card className="p-7 sm:p-8">
        <div className="text-center">
          <div className="mx-auto mb-3 flex h-11 w-11 items-center justify-center rounded-xl bg-[#def2f1] text-[#2b7a78] dark:bg-[#193538] dark:text-[#5eead4]">
            <KeyRound className="h-5 w-5" />
          </div>
          <h1 className="text-2xl font-bold text-[#1e2d2b] dark:text-white">
            Reset your password
          </h1>
          <p className="mt-1.5 text-sm text-[#5b6e6b] dark:text-[#98b0ac]">
            Enter the email linked to your MindHarbor account.
          </p>
        </div>

        {submittedEmail ? (
          <div className="mt-6 rounded-2xl border border-[#cce5e2] bg-[#f0f9f8] p-5 text-center dark:border-[#1f4442] dark:bg-[#102628]">
            <MailCheck className="mx-auto h-7 w-7 text-[#2b7a78] dark:text-[#5eead4]" />
            <h2 className="mt-2 text-sm font-semibold text-[#1e2d2b] dark:text-white">
              Request Noted
            </h2>
            <p className="mt-1.5 text-xs leading-relaxed text-[#4c615e] dark:text-[#b4c7c4]">
              Automated password-reset emails are not yet enabled in this deployment (no SMTP provider configured). If you are testing locally, you can create a new account or update your password once signed in via Settings.
            </p>
            <p className="mt-2 text-[11px] text-[#6d827e]">
              Entered: {submittedEmail}
            </p>
            <Link to="/login" className="mt-4 inline-block">
              <Button variant="outline" size="sm">
                Back to Sign In
              </Button>
            </Link>
          </div>
        ) : (
          <form onSubmit={handleSubmit(onSubmit)} className="mt-6 space-y-4" noValidate>
            <div>
              <label
                htmlFor="forgot-email"
                className="mb-1.5 block text-xs font-semibold text-[#314542] dark:text-[#cde0dd]"
              >
                Email Address
              </label>
              <Input
                id="forgot-email"
                type="email"
                placeholder="you@example.com"
                {...register("email")}
              />
              {errors.email && (
                <p className="mt-1 text-xs text-red-600 dark:text-red-400">
                  {errors.email.message}
                </p>
              )}
            </div>

            <Button type="submit" className="w-full" size="lg">
              Request Password Reset
            </Button>
          </form>
        )}

        <div className="mt-6 text-center">
          <Link
            to="/login"
            className="inline-flex items-center gap-1.5 text-xs font-medium text-[#2b7a78] hover:underline dark:text-[#5eead4]"
          >
            <ArrowLeft className="h-3.5 w-3.5" />
            Back to Sign In
          </Link>
        </div>
      </Card>
    </div>
  );
}
