import { Link } from "react-router-dom";
import { ArrowLeft, Clock } from "lucide-react";

interface ComingSoonPageProps {
  title: string;
  description: string;
}

export default function ComingSoonPage({ title, description }: ComingSoonPageProps) {
  return (
    <section
      aria-labelledby="coming-soon-heading"
      className="mx-auto max-w-2xl rounded-3xl border border-[#DCE9DF] bg-white p-8 text-center shadow-2xs sm:p-10 dark:border-[#243A32] dark:bg-[#15221D]"
    >
      <div className="mx-auto flex h-12 w-12 items-center justify-center rounded-2xl bg-[#DCE9DF] text-[#243A32] dark:bg-[#243A32] dark:text-[#DCE9DF]">
        <Clock className="h-6 w-6" aria-hidden="true" />
      </div>
      <h1
        id="coming-soon-heading"
        className="mt-5 text-2xl font-bold tracking-tight text-[#243A32] dark:text-[#F7F6F0]"
      >
        {title}
      </h1>
      <p className="mt-2 inline-flex rounded-full bg-[#DCE9DF] px-3 py-0.5 text-xs font-semibold text-[#243A32] dark:bg-[#243A32] dark:text-[#DCE9DF]">
        Coming soon
      </p>
      <p className="mx-auto mt-4 max-w-md text-sm leading-relaxed text-[#496358] dark:text-[#B1C4BA]">
        {description}
      </p>
      <div className="mt-7">
        <Link
          to="/app"
          className="inline-flex items-center gap-2 rounded-2xl border border-[#779786] bg-[#F7F6F0] px-4 py-2 text-sm font-semibold text-[#243A32] transition-colors hover:bg-[#DCE9DF] focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-[#243A32] dark:bg-[#101916] dark:text-[#F7F6F0] dark:hover:bg-[#243A32] dark:focus-visible:outline-[#DCE9DF]"
        >
          <ArrowLeft className="h-4 w-4" aria-hidden="true" />
          Back to Overview
        </Link>
      </div>
    </section>
  );
}
