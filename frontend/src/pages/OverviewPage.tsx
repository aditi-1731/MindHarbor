import { Link } from "react-router-dom";
import {
  ArrowRight,
  BookOpen,
  ClipboardCheck,
  LifeBuoy,
  MessageCircleHeart,
  Sparkles,
  Wind,
} from "lucide-react";
import { useAuth } from "../context/contexts";

const QUICK_SPACES = [
  {
    to: "/app/companion",
    title: "AI Companion",
    description: "Pause and talk through what is on your mind in a calm, non-clinical space.",
    icon: MessageCircleHeart,
  },
  {
    to: "/app/check-ins",
    title: "My Check-ins",
    description: "Notice mood, energy, and sleep patterns gently over time.",
    icon: ClipboardCheck,
  },
  {
    to: "/app/activities",
    title: "Activities",
    description: "Guided breathing and grounding practices for busy days.",
    icon: Wind,
  },
  {
    to: "/app/learn",
    title: "Learn",
    description: "Short, student-friendly reads on stress, rest, and emotional habits.",
    icon: BookOpen,
  },
];

function resolveDisplayName(fullName: string | null | undefined, email: string | undefined): string {
  const trimmed = fullName?.trim();
  if (trimmed) return trimmed;
  const emailPrefix = email?.split("@")[0]?.trim();
  return emailPrefix || "Friend";
}

export default function OverviewPage() {
  const { user } = useAuth();
  const displayName = resolveDisplayName(user?.full_name, user?.email);

  return (
    <div className="space-y-6">
      {/* Welcome Card */}
      <section
        aria-labelledby="welcome-heading"
        className="rounded-3xl border border-[#DCE9DF] bg-white p-6 shadow-2xs sm:p-8 dark:border-[#243A32] dark:bg-[#15221D]"
      >
        <div className="flex flex-col gap-5 sm:flex-row sm:items-center sm:justify-between">
          <div className="max-w-xl">
            <span className="inline-flex items-center gap-1.5 rounded-full bg-[#DCE9DF] px-3 py-1 text-xs font-semibold text-[#243A32] dark:bg-[#243A32] dark:text-[#DCE9DF]">
              <Sparkles className="h-3.5 w-3.5" aria-hidden="true" />
              Welcome back
            </span>
            <h1
              id="welcome-heading"
              className="mt-4 text-2xl font-bold tracking-tight text-[#243A32] sm:text-3xl dark:text-[#F7F6F0]"
            >
              Hello, {displayName}
            </h1>
            <p className="mt-2.5 text-sm leading-relaxed text-[#496358] sm:text-base dark:text-[#B5C8BE]">
              Take a quiet breath. Your MindHarbor session is active and ready—explore your spaces below as new wellness modules roll out.
            </p>
          </div>

          <Link
            to="/app/support"
            className="inline-flex shrink-0 items-center justify-center gap-2 self-start rounded-2xl bg-[#243A32] px-4 py-2.5 text-sm font-semibold text-[#F7F6F0] transition-colors hover:bg-[#1B2D26] focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-[#243A32] sm:self-center dark:bg-[#DCE9DF] dark:text-[#243A32] dark:hover:bg-[#CBE0D1] dark:focus-visible:outline-[#DCE9DF]"
          >
            <LifeBuoy className="h-4 w-4" aria-hidden="true" />
            Support Centre
          </Link>
        </div>
      </section>

      {/* Space Cards */}
      <section aria-label="MindHarbor spaces" className="grid gap-4 sm:grid-cols-2">
        {QUICK_SPACES.map(({ to, title, description, icon: Icon }) => (
          <Link
            key={to}
            to={to}
            className="group flex flex-col justify-between rounded-3xl border border-[#DCE9DF] bg-white p-6 transition-colors hover:border-[#779786] hover:bg-[#FCFDFC] focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-[#243A32] dark:border-[#243A32] dark:bg-[#15221D] dark:hover:border-[#779786] dark:hover:bg-[#192923] dark:focus-visible:outline-[#DCE9DF]"
          >
            <div>
              <span className="flex h-11 w-11 items-center justify-center rounded-2xl bg-[#DCE9DF] text-[#243A32] dark:bg-[#243A32] dark:text-[#DCE9DF]">
                <Icon className="h-5 w-5" aria-hidden="true" />
              </span>
              <h2 className="mt-4 text-lg font-semibold text-[#243A32] dark:text-[#F7F6F0]">
                {title}
              </h2>
              <p className="mt-1.5 text-sm leading-relaxed text-[#496358] dark:text-[#B1C4BA]">
                {description}
              </p>
            </div>
            <span className="mt-5 inline-flex items-center gap-1.5 text-xs font-semibold text-[#4A6B5C] transition-transform group-hover:translate-x-0.5 dark:text-[#9FC0AF]">
              Coming soon
              <ArrowRight className="h-3.5 w-3.5" aria-hidden="true" />
            </span>
          </Link>
        ))}
      </section>
    </div>
  );
}
