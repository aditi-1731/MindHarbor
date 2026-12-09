import { Link } from "react-router-dom";
import {
  CheckCircle2,
  XCircle,
  ShieldCheck,
  Lock,
  PhoneCall,
  Cpu,
  ArrowRight,
} from "lucide-react";
import { Badge } from "../components/ui/Badge";
import { Card } from "../components/ui/Card";
import { Button } from "../components/ui/Button";

const CAN_DO = [
  "Offer warm, open-ended prompts for daily self-reflection",
  "Help you log mood, energy, sleep, and stress patterns over time",
  "Guide calming breathing exercises (Box Breathing, 4-7-8)",
  "Provide private journaling space with categorized prompts",
  "Share curated psychoeducational articles on stress, sleep, and exam pressure",
  "Connect you immediately to verified Indian crisis helplines (Tele-MANAS 14416, 112)",
];

const CANNOT_DO = [
  "Diagnose any mental health or medical condition",
  "Provide therapy, counseling, or psychological treatment",
  "Prescribe, suggest, or adjust psychiatric medications or dosages",
  "Act as an emergency response service during active crises",
  "Replace licensed psychologists, psychiatrists, or doctors",
];

const SAFETY_PIPELINE = [
  {
    step: "1. Input Safety Classifier",
    detail:
      "Every message is first evaluated by deterministic rule-based checks (supporting English and common Hinglish phrasing) into NORMAL, DISTRESS, CRISIS, or OUT_OF_SCOPE—before any AI call occurs.",
  },
  {
    step: "2. Policy Routing",
    detail:
      "CRISIS inputs bypass AI generation completely and trigger pre-written, empathetic crisis support cards. OUT_OF_SCOPE clinical or medication questions are politely redirected to qualified professionals.",
  },
  {
    step: "3. Versioned Non-Clinical Prompts",
    detail:
      "Allowed messages are paired with strict system prompts instructing the companion to stay warm, concise, reflective, and strictly non-diagnostic.",
  },
  {
    step: "4. Output Validation Guardrail",
    detail:
      "Before a reply reaches your screen, our output validator scans for accidental diagnostic phrasing, medication advice, or harmful suggestions and replaces any violation with a safe fallback.",
  },
];

export default function AboutSafetyPage() {
  return (
    <div className="mx-auto max-w-5xl px-4 py-12 sm:px-6 sm:py-16">
      <div className="max-w-3xl">
        <Badge variant="teal">Transparency &amp; Safety</Badge>
        <h1 className="mt-3 text-3xl font-bold text-[#1e2d2b] sm:text-4xl dark:text-white">
          How MindHarbor Works &amp; Keeps You Safe
        </h1>
        <p className="mt-3 text-base leading-relaxed text-[#5b6e6b] dark:text-[#98b0ac]">
          MindHarbor is built around a simple principle: AI can be a gentle mirror for self-reflection, but human wellbeing requires clear boundaries, deterministic safety checks, and fast access to real human care.
        </p>
      </div>

      {/* Can vs Cannot Do */}
      <div className="mt-10 grid gap-6 md:grid-cols-2">
        <Card className="border-emerald-200/80 dark:border-emerald-900/50">
          <h2 className="flex items-center gap-2 text-lg font-semibold text-emerald-800 dark:text-emerald-300">
            <CheckCircle2 className="h-5 w-5" />
            What MindHarbor Can Do
          </h2>
          <ul className="mt-4 space-y-2.5 text-sm text-[#394d4a] dark:text-[#b4c7c4]">
            {CAN_DO.map((item) => (
              <li key={item} className="flex items-start gap-2.5">
                <CheckCircle2 className="mt-0.5 h-4 w-4 shrink-0 text-emerald-600 dark:text-emerald-400" />
                <span>{item}</span>
              </li>
            ))}
          </ul>
        </Card>

        <Card className="border-red-200/80 dark:border-red-900/50">
          <h2 className="flex items-center gap-2 text-lg font-semibold text-red-800 dark:text-red-300">
            <XCircle className="h-5 w-5" />
            What MindHarbor Never Does
          </h2>
          <ul className="mt-4 space-y-2.5 text-sm text-[#394d4a] dark:text-[#b4c7c4]">
            {CANNOT_DO.map((item) => (
              <li key={item} className="flex items-start gap-2.5">
                <XCircle className="mt-0.5 h-4 w-4 shrink-0 text-red-600 dark:text-red-400" />
                <span>{item}</span>
              </li>
            ))}
          </ul>
        </Card>
      </div>

      {/* Safety Engine Pipeline */}
      <section className="mt-12">
        <div className="flex items-center gap-2.5">
          <Cpu className="h-5 w-5 text-[#2b7a78] dark:text-[#5eead4]" />
          <h2 className="text-2xl font-bold text-[#1e2d2b] dark:text-white">
            Independent 4-Layer Safety Architecture
          </h2>
        </div>
        <div className="mt-6 grid gap-4 sm:grid-cols-2">
          {SAFETY_PIPELINE.map((layer) => (
            <Card key={layer.step}>
              <h3 className="text-base font-semibold text-[#2b7a78] dark:text-[#5eead4]">
                {layer.step}
              </h3>
              <p className="mt-2 text-sm leading-relaxed text-[#5b6e6b] dark:text-[#98b0ac]">
                {layer.detail}
              </p>
            </Card>
          ))}
        </div>
      </section>

      {/* Privacy & Data Handling */}
      <section className="mt-12">
        <Card className="bg-[#f2f8f7] dark:bg-[#132024]">
          <div className="flex items-start gap-3">
            <Lock className="mt-1 h-5 w-5 shrink-0 text-[#2b7a78] dark:text-[#5eead4]" />
            <div>
              <h2 className="text-lg font-semibold text-[#1e2d2b] dark:text-white">
                How Your Data &amp; Privacy Are Handled
              </h2>
              <ul className="mt-3 space-y-2 text-sm text-[#4a5d5a] dark:text-[#b4c7c4]">
                <li>
                  • <strong>Passwords:</strong> Hashed with Argon2 before storage; never stored in plaintext.
                </li>
                <li>
                  • <strong>AI Context Isolation:</strong> Your email, name, and account ID are stripped before sending trimmed conversation context to Gemini.
                </li>
                <li>
                  • <strong>Safety Auditing Without Surveillance:</strong> When a crisis guardrail triggers, we log the event category for reliability without storing unnecessary sensitive content.
                </li>
                <li>
                  • <strong>Full Control:</strong> From Settings, you can export your entire wellness dataset (JSON) or permanently delete your account and all associated records at any time.
                </li>
              </ul>
            </div>
          </div>
        </Card>
      </section>

      {/* Crisis Callout */}
      <section className="mt-10 flex flex-col items-start justify-between gap-4 rounded-2xl border border-red-200 bg-red-50/70 p-6 sm:flex-row sm:items-center dark:border-red-900/60 dark:bg-red-950/25">
        <div className="flex items-start gap-3">
          <PhoneCall className="mt-0.5 h-5 w-5 shrink-0 text-red-700 dark:text-red-400" />
          <div>
            <h3 className="font-semibold text-red-900 dark:text-red-200">
              24/7 Free Support in India: Tele-MANAS (14416)
            </h3>
            <p className="mt-1 text-xs text-red-800 dark:text-red-300">
              Toll-free across India at <strong>14416</strong> or <strong>1800-891-4416</strong>. For immediate emergencies, dial <strong>112</strong>.
            </p>
          </div>
        </div>
        <Link to="/register">
          <Button>
            Get Started
            <ArrowRight className="h-4 w-4" />
          </Button>
        </Link>
      </section>

      <div className="mt-8 flex items-center gap-2 text-xs text-[#6d827e]">
        <ShieldCheck className="h-4 w-4" />
        Last reviewed &amp; verified: December 2026
      </div>
    </div>
  );
}
