import { useEffect } from "react";
import { PhoneCall, HeartHandshake, X, ShieldAlert, ExternalLink } from "lucide-react";
import { Button } from "./ui/Button";

interface CrisisModalProps {
  open: boolean;
  onClose: () => void;
}

const VERIFIED_HELPLINES = [
  {
    name: "Tele-MANAS (Government of India)",
    primary: "14416",
    alternate: "1800-891-4416",
    hours: "24/7 Toll-Free • 20+ Indian languages",
    description:
      "National telemental health service by the Ministry of Health & Family Welfare. Free, confidential support from trained counselors.",
    verified: "Verified Dec 2026 (telemanas.mohfw.gov.in)",
  },
  {
    name: "National Emergency Helpline (India)",
    primary: "112",
    alternate: null,
    hours: "24/7 Emergency Response",
    description: "Immediate medical, ambulance, and emergency police assistance across India.",
    verified: "Verified Dec 2026 (112.gov.in)",
  },
  {
    name: "KIRAN Mental Health Helpline",
    primary: "1800-599-0019",
    alternate: null,
    hours: "24/7 Toll-Free • 13 languages",
    description: "Ministry of Social Justice & Empowerment helpline for emotional support and early distress intervention.",
    verified: "Verified Dec 2026 (depwd.gov.in)",
  },
  {
    name: "iCall Psychosocial Helpline (TISS)",
    primary: "+91 9152987821",
    alternate: null,
    hours: "Mon–Sat, 8 AM – 10 PM IST",
    description: "Free telephone and email counseling run by Tata Institute of Social Sciences.",
    verified: "Verified Dec 2026 (icallhelpline.org)",
  },
];

export function CrisisModal({ open, onClose }: CrisisModalProps) {
  useEffect(() => {
    if (!open) return;
    const onKeyDown = (e: KeyboardEvent) => {
      if (e.key === "Escape") onClose();
    };
    window.addEventListener("keydown", onKeyDown);
    return () => window.removeEventListener("keydown", onKeyDown);
  }, [open, onClose]);

  if (!open) return null;

  return (
    <div
      className="fixed inset-0 z-50 flex items-center justify-center bg-black/55 p-4 backdrop-blur-xs"
      role="dialog"
      aria-modal="true"
      aria-labelledby="crisis-modal-title"
      onClick={onClose}
    >
      <div
        className="max-h-[90vh] w-full max-w-xl overflow-y-auto rounded-2xl border border-red-200 bg-white p-6 shadow-xl dark:border-red-900/60 dark:bg-[#141f23]"
        onClick={(e) => e.stopPropagation()}
      >
        <div className="flex items-start justify-between gap-4">
          <div className="flex items-center gap-3">
            <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-xl bg-red-100 text-red-700 dark:bg-red-950 dark:text-red-300">
              <ShieldAlert className="h-5 w-5" />
            </div>
            <div>
              <h2
                id="crisis-modal-title"
                className="text-lg font-bold text-[#1e2d2b] dark:text-white"
              >
                Immediate Human Support Is Available
              </h2>
              <p className="text-xs text-[#5b6e6b] dark:text-[#98b0ac]">
                You don&apos;t have to carry this alone. MindHarbor is not an emergency service.
              </p>
            </div>
          </div>
          <button
            type="button"
            onClick={onClose}
            aria-label="Close crisis support modal"
            className="rounded-lg p-1.5 text-[#5b6e6b] hover:bg-[#edf3f2] dark:hover:bg-[#1d2e33] cursor-pointer"
          >
            <X className="h-5 w-5" />
          </button>
        </div>

        <div className="mt-4 rounded-xl border border-red-200 bg-red-50/70 p-4 text-sm text-red-900 dark:border-red-900/50 dark:bg-red-950/30 dark:text-red-200">
          If you or someone near you is in immediate danger of self-harm or medical emergency, please call{" "}
          <strong>112</strong> or <strong>Tele-MANAS 14416</strong> right now, or reach out to a trusted friend, family member, or campus counselor.
        </div>

        <div className="mt-5 space-y-3">
          {VERIFIED_HELPLINES.map((line) => (
            <div
              key={line.name}
              className="flex flex-col justify-between gap-3 rounded-xl border border-[#e2eae8] bg-[#f8fbfa] p-4 sm:flex-row sm:items-center dark:border-[#223338] dark:bg-[#0f181b]"
            >
              <div>
                <p className="font-semibold text-[#1e2d2b] dark:text-white">{line.name}</p>
                <p className="mt-0.5 text-xs text-[#5b6e6b] dark:text-[#98b0ac]">{line.hours}</p>
                <p className="mt-1 text-xs text-[#4a5d5a] dark:text-[#b4c7c4]">{line.description}</p>
                <p className="mt-1 text-[11px] text-[#768c89]">{line.verified}</p>
              </div>
              <div className="flex shrink-0 flex-col gap-1.5 sm:items-end">
                <a
                  href={`tel:${line.primary.replace(/[^+\d]/g, "")}`}
                  className="inline-flex items-center justify-center gap-1.5 rounded-xl bg-[#b91c1c] px-4 py-2 text-sm font-semibold text-white hover:bg-[#991b1b]"
                >
                  <PhoneCall className="h-4 w-4" />
                  Call {line.primary}
                </a>
                {line.alternate && (
                  <a
                    href={`tel:${line.alternate.replace(/[^+\d]/g, "")}`}
                    className="text-xs font-medium text-[#2b7a78] hover:underline dark:text-[#5eead4]"
                  >
                    Alt: {line.alternate}
                  </a>
                )}
              </div>
            </div>
          ))}
        </div>

        <div className="mt-5 flex flex-wrap items-center justify-between gap-3 border-t border-[#e2eae8] pt-4 dark:border-[#223338]">
          <a
            href="https://findahelpline.com"
            target="_blank"
            rel="noreferrer"
            className="inline-flex items-center gap-1.5 text-xs font-medium text-[#2b7a78] hover:underline dark:text-[#5eead4]"
          >
            <HeartHandshake className="h-4 w-4" />
            Outside India? Find A Helpline
            <ExternalLink className="h-3 w-3" />
          </a>
          <Button variant="outline" size="sm" onClick={onClose}>
            Close
          </Button>
        </div>
      </div>
    </div>
  );
}
