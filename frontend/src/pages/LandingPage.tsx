import { useState } from "react";
import { Link } from "react-router-dom";
import { useQuery } from "@tanstack/react-query";
import {
  ArrowRight,
  Brain,
  CalendarHeart,
  ChevronDown,
  Lock,
  MessageCircleHeart,
  ShieldAlert,
  ShieldCheck,
  Sparkles,
  Wind,
  BookOpen,
} from "lucide-react";
import { healthApi } from "../services/api";
import { useAuth } from "../context/contexts";
import { Button } from "../components/ui/Button";
import { Card } from "../components/ui/Card";
import { Badge } from "../components/ui/Badge";
import heroImg from "../assets/hero.png";

const STEPS = [
  {
    step: "01",
    title: "30-Second Daily Check-In",
    description:
      "Log your mood, energy, sleep quality, and what's on your mind—exam prep, friends, family, or rest.",
    icon: CalendarHeart,
  },
  {
    step: "02",
    title: "Reflect Safely with Your Companion",
    description:
      "Talk through stress or overthinking in a calm, non-judgmental space protected by rule-based safety guardrails.",
    icon: MessageCircleHeart,
  },
  {
    step: "03",
    title: "Build Grounding Habits",
    description:
      "Practice guided breathing, write in your private journal, and explore student-friendly psychoeducational guides.",
    icon: Sparkles,
  },
];

const FEATURES = [
  {
    title: "Guided AI Reflection",
    description:
      "Warm, open-ended prompts powered by Gemini with strict non-clinical guardrails—never cold, never diagnostic.",
    icon: Brain,
    tone: "teal" as const,
  },
  {
    title: "Mood & Check-In Trends",
    description:
      "Spot gentle patterns across your week—sleep, stress, and energy—without clinical labels or scores.",
    icon: CalendarHeart,
    tone: "blue" as const,
  },
  {
    title: "Breathing Studio",
    description:
      "Animated Box Breathing (4-4-4-4) and 4-7-8 exercises that respect your motion preferences.",
    icon: Wind,
    tone: "lavender" as const,
  },
  {
    title: "Private Journal",
    description:
      "Unpack worries or gratitude with curated prompts, full search, and complete ownership of your entries.",
    icon: BookOpen,
    tone: "teal" as const,
  },
  {
    title: "Independent Safety Engine",
    description:
      "Rule-based crisis detection (English & Hinglish) intercepts distress immediately and connects you to Tele-MANAS 14416.",
    icon: ShieldCheck,
    tone: "blue" as const,
  },
  {
    title: "Privacy First",
    description:
      "Your email and identifiers are never sent to AI models. Export or permanently delete your data anytime.",
    icon: Lock,
    tone: "lavender" as const,
  },
];

const FAQS = [
  {
    q: "Is MindHarbor therapy or a medical service?",
    a: "No. MindHarbor is strictly a non-clinical mental wellness awareness and self-reflection tool. It cannot diagnose conditions, replace licensed psychologists or psychiatrists, or prescribe medications.",
  },
  {
    q: "What happens if I type something about self-harm or crisis?",
    a: "Our independent rule-based safety engine detects crisis language before any AI call is made. It immediately pauses AI generation and displays verified, 24/7 human support helplines including Tele-MANAS (14416) and Emergency (112).",
  },
  {
    q: "Is my personal data shared with Gemini or third parties?",
    a: "No. Only the recent trimmed conversation context (without your name, email, or account identifiers) is used to generate a reflective reply. Your journal and mood logs stay private in PostgreSQL and can be exported or deleted anytime.",
  },
  {
    q: "Is MindHarbor free for students?",
    a: "Yes. MindHarbor is built to be an accessible, calm self-reflection space for students and young adults across India.",
  },
];

export default function LandingPage() {
  const { isAuthenticated } = useAuth();
  const [openFaq, setOpenFaq] = useState<number | null>(0);

  const healthQuery = useQuery({
    queryKey: ["health"],
    queryFn: async () => (await healthApi.check()).data,
    retry: 1,
    staleTime: 60_000,
  });

  return (
    <div>
      {/* Hero Section */}
      <section className="relative overflow-hidden py-14 sm:py-20">
        <div className="mx-auto grid max-w-6xl items-center gap-12 px-4 sm:px-6 lg:grid-cols-12">
          <div className="lg:col-span-7">
            <Badge variant="teal" className="mb-5">
              <Sparkles className="h-3.5 w-3.5" />
              Non-Clinical Wellness Companion for Students &amp; Young Adults
            </Badge>

            <h1 className="text-4xl font-bold tracking-tight text-[#1a2b29] sm:text-5xl dark:text-white">
              A quiet harbor for{" "}
              <span className="text-[#2b7a78] dark:text-[#5eead4]">
                everyday reflection
              </span>{" "}
              and calm.
            </h1>

            <p className="mt-5 max-w-2xl text-base leading-relaxed text-[#4f6461] sm:text-lg dark:text-[#a8beb9]">
              Exam pressure, late-night overthinking, or simply needing space to breathe—MindHarbor offers supportive AI-guided reflection, 30-second mood check-ins, breathing exercises, and private journaling with built-in safety guardrails.
            </p>

            <div className="mt-8 flex flex-wrap items-center gap-3.5">
              <Link to={isAuthenticated ? "/app" : "/register"}>
                <Button size="lg">
                  {isAuthenticated ? "Go to Your Dashboard" : "Get Started Free"}
                  <ArrowRight className="h-4 w-4" />
                </Button>
              </Link>
              <Link to="/about-safety">
                <Button variant="outline" size="lg">
                  How Safety Works
                </Button>
              </Link>
            </div>

            {/* Subtle System Status Pill */}
            <div className="mt-6 flex flex-wrap items-center gap-4 text-xs text-[#5b6e6b] dark:text-[#8ea6a2]">
              <span className="inline-flex items-center gap-1.5">
                <span
                  className={`h-2 w-2 rounded-full ${
                    healthQuery.isSuccess
                      ? "bg-emerald-500"
                      : healthQuery.isError
                      ? "bg-amber-500"
                      : "bg-slate-400"
                  }`}
                />
                {healthQuery.isSuccess
                  ? `API & Database ${healthQuery.data.database}`
                  : healthQuery.isError
                  ? "Offline preview mode"
                  : "Checking service status..."}
              </span>
              <span>•</span>
              <span>Private &amp; Encrypted Auth</span>
              <span>•</span>
              <span>Tele-MANAS 14416 Integrated</span>
            </div>
          </div>

          <div className="lg:col-span-5">
            <div className="relative rounded-3xl border border-[#dce7e4] bg-white p-5 shadow-lg dark:border-[#213338] dark:bg-[#142024]">
              <img
                src={heroImg}
                alt="Calm MindHarbor illustration representing reflection and emotional balance"
                className="mx-auto max-h-72 w-full rounded-2xl object-contain"
              />
              <div className="mt-4 rounded-2xl bg-[#f2f8f7] p-4 dark:bg-[#0f191c]">
                <p className="text-xs font-semibold uppercase tracking-wider text-[#2b7a78] dark:text-[#5eead4]">
                  Gentle Daily Prompt
                </p>
                <p className="mt-1 text-sm text-[#1e2d2b] dark:text-[#e6efed]">
                  &ldquo;What is one small worry you can set down for the next ten minutes while you take a breath?&rdquo;
                </p>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* Not Therapy Boundary Callout */}
      <section className="mx-auto max-w-6xl px-4 sm:px-6">
        <div className="flex flex-col items-start justify-between gap-4 rounded-2xl border border-amber-200/80 bg-amber-50/70 p-5 sm:flex-row sm:items-center dark:border-amber-900/50 dark:bg-amber-950/25">
          <div className="flex items-start gap-3">
            <ShieldAlert className="mt-0.5 h-5 w-5 shrink-0 text-amber-700 dark:text-amber-400" />
            <div>
              <h2 className="text-sm font-semibold text-amber-950 dark:text-amber-200">
                Important Notice: MindHarbor is NOT therapy or medical care
              </h2>
              <p className="mt-1 text-xs leading-relaxed text-amber-900/90 dark:text-amber-300/90">
                MindHarbor is designed for self-reflection, awareness, and grounding exercises. It never diagnoses mental health conditions, treats illness, or recommends medications. Always consult a qualified healthcare professional for clinical guidance.
              </p>
            </div>
          </div>
          <Link to="/about-safety" className="shrink-0">
            <Button variant="outline" size="sm">
              Read Safety Policy
            </Button>
          </Link>
        </div>
      </section>

      {/* How It Works (3 Steps) */}
      <section className="py-16 sm:py-20">
        <div className="mx-auto max-w-6xl px-4 sm:px-6">
          <div className="mx-auto max-w-2xl text-center">
            <Badge variant="blue">How It Works</Badge>
            <h2 className="mt-3 text-3xl font-bold text-[#1e2d2b] dark:text-white">
              Three gentle steps toward clarity
            </h2>
            <p className="mt-2 text-sm text-[#5b6e6b] dark:text-[#98b0ac]">
              Designed to feel calm and unhurried—take what helps, at your own pace.
            </p>
          </div>

          <div className="mt-10 grid gap-6 md:grid-cols-3">
            {STEPS.map((item) => {
              const Icon = item.icon;
              return (
                <Card key={item.step} className="relative">
                  <div className="flex items-center justify-between">
                    <div className="flex h-11 w-11 items-center justify-center rounded-xl bg-[#def2f1] text-[#2b7a78] dark:bg-[#193538] dark:text-[#5eead4]">
                      <Icon className="h-5 w-5" />
                    </div>
                    <span className="text-2xl font-bold text-[#d4e2df] dark:text-[#23393e]">
                      {item.step}
                    </span>
                  </div>
                  <h3 className="mt-4 text-lg font-semibold text-[#1e2d2b] dark:text-white">
                    {item.title}
                  </h3>
                  <p className="mt-2 text-sm leading-relaxed text-[#5b6e6b] dark:text-[#98b0ac]">
                    {item.description}
                  </p>
                </Card>
              );
            })}
          </div>
        </div>
      </section>

      {/* Feature Highlights */}
      <section className="border-y border-[#e2eae8] bg-white py-16 sm:py-20 dark:border-[#1f3136] dark:bg-[#111b1e]">
        <div className="mx-auto max-w-6xl px-4 sm:px-6">
          <div className="mx-auto max-w-2xl text-center">
            <Badge variant="lavender">Thoughtful Toolkit</Badge>
            <h2 className="mt-3 text-3xl font-bold text-[#1e2d2b] dark:text-white">
              Everything you need in one calm workspace
            </h2>
          </div>

          <div className="mt-10 grid gap-6 sm:grid-cols-2 lg:grid-cols-3">
            {FEATURES.map((feat) => {
              const Icon = feat.icon;
              return (
                <Card key={feat.title} className="bg-[#f9fbfa] dark:bg-[#142024]">
                  <Badge variant={feat.tone} className="mb-3">
                    <Icon className="h-3.5 w-3.5" />
                    Feature
                  </Badge>
                  <h3 className="text-base font-semibold text-[#1e2d2b] dark:text-white">
                    {feat.title}
                  </h3>
                  <p className="mt-2 text-sm leading-relaxed text-[#5b6e6b] dark:text-[#98b0ac]">
                    {feat.description}
                  </p>
                </Card>
              );
            })}
          </div>
        </div>
      </section>

      {/* Safety & Privacy Promise */}
      <section className="py-16">
        <div className="mx-auto max-w-6xl px-4 sm:px-6">
          <div className="rounded-3xl bg-gradient-to-br from-[#235d5b] to-[#345e78] p-8 text-white shadow-md sm:p-12 dark:from-[#173e3d] dark:to-[#1d394a]">
            <div className="grid items-center gap-8 lg:grid-cols-12">
              <div className="lg:col-span-8">
                <span className="inline-flex items-center gap-1.5 rounded-full bg-white/15 px-3 py-1 text-xs font-medium">
                  <ShieldCheck className="h-3.5 w-3.5" />
                  Safety &amp; Privacy Promise
                </span>
                <h2 className="mt-4 text-2xl font-bold sm:text-3xl">
                  Built with independent guardrails, never raw AI guesswork.
                </h2>
                <p className="mt-3 text-sm leading-relaxed text-white/90 sm:text-base">
                  Every message passes through our deterministic safety classifier before reaching Gemini, and every response is validated before you see it. If you ever express acute distress, MindHarbor immediately steps back and connects you to verified human helplines like Tele-MANAS (14416).
                </p>
              </div>
              <div className="flex flex-col gap-3 lg:col-span-4 lg:items-end">
                <Link to="/about-safety" className="w-full sm:w-auto">
                  <Button
                    variant="secondary"
                    size="lg"
                    className="w-full bg-white text-[#1e4e4c] hover:bg-[#eaf5f4]"
                  >
                    Explore Safety Engine
                  </Button>
                </Link>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* FAQ Section */}
      <section className="pb-16 sm:pb-20">
        <div className="mx-auto max-w-3xl px-4 sm:px-6">
          <h2 className="text-center text-2xl font-bold text-[#1e2d2b] sm:text-3xl dark:text-white">
            Frequently Asked Questions
          </h2>
          <div className="mt-8 space-y-3">
            {FAQS.map((faq, idx) => {
              const isOpen = openFaq === idx;
              return (
                <div
                  key={faq.q}
                  className="rounded-2xl border border-[#dce6e4] bg-white dark:border-[#223338] dark:bg-[#142024]"
                >
                  <button
                    type="button"
                    aria-expanded={isOpen}
                    onClick={() => setOpenFaq(isOpen ? null : idx)}
                    className="flex w-full items-center justify-between gap-4 px-5 py-4 text-left text-sm font-semibold text-[#1e2d2b] dark:text-white cursor-pointer"
                  >
                    <span>{faq.q}</span>
                    <ChevronDown
                      className={`h-4 w-4 shrink-0 text-[#5b6e6b] transition-transform ${
                        isOpen ? "rotate-180" : ""
                      }`}
                    />
                  </button>
                  {isOpen && (
                    <div className="border-t border-[#ebf1f0] px-5 py-3.5 text-sm leading-relaxed text-[#5b6e6b] dark:border-[#203035] dark:text-[#98b0ac]">
                      {faq.a}
                    </div>
                  )}
                </div>
              );
            })}
          </div>
        </div>
      </section>

      {/* Final CTA */}
      <section className="border-t border-[#e2eae8] bg-[#edf5f4] py-14 text-center dark:border-[#1f3136] dark:bg-[#101c1f]">
        <div className="mx-auto max-w-2xl px-4">
          <h2 className="text-2xl font-bold text-[#1e2d2b] sm:text-3xl dark:text-white">
            Ready to take five quiet minutes for yourself?
          </h2>
          <p className="mt-2 text-sm text-[#5b6e6b] dark:text-[#98b0ac]">
            Create a private account in seconds. No clinical labels, no judgment.
          </p>
          <div className="mt-6 flex justify-center gap-3">
            <Link to={isAuthenticated ? "/app" : "/register"}>
              <Button size="lg">
                {isAuthenticated ? "Open My Space" : "Start Your Free Check-In"}
                <ArrowRight className="h-4 w-4" />
              </Button>
            </Link>
          </div>
        </div>
      </section>
    </div>
  );
}
