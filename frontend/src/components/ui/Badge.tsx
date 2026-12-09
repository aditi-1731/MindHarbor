import type { HTMLAttributes } from "react";
import { cn } from "../../lib/utils";

type BadgeVariant = "teal" | "blue" | "lavender" | "amber" | "crisis" | "neutral";

const variantStyles: Record<BadgeVariant, string> = {
  teal: "bg-[#def2f1] text-[#1d5e5c] dark:bg-[#19383a] dark:text-[#7ee2dc]",
  blue: "bg-[#e3eff6] text-[#2c5c7a] dark:bg-[#182e3d] dark:text-[#8cc6e8]",
  lavender: "bg-[#eeecf6] text-[#554a78] dark:bg-[#262238] dark:text-[#c5bce8]",
  amber: "bg-amber-50 text-amber-800 dark:bg-amber-950/60 dark:text-amber-300",
  crisis: "bg-red-50 text-red-700 dark:bg-red-950/60 dark:text-red-300",
  neutral: "bg-[#eaf0ef] text-[#4c5e5b] dark:bg-[#1e2d30] dark:text-[#a8bdb9]",
};

export function Badge({
  className,
  variant = "teal",
  ...props
}: HTMLAttributes<HTMLSpanElement> & { variant?: BadgeVariant }) {
  return (
    <span
      className={cn(
        "inline-flex items-center gap-1.5 rounded-full px-3 py-1 text-xs font-medium",
        variantStyles[variant],
        className
      )}
      {...props}
    />
  );
}

export function Skeleton({ className }: { className?: string }) {
  return (
    <div
      className={cn(
        "animate-pulse rounded-xl bg-[#e3ecea] dark:bg-[#1d2e33]",
        className
      )}
      aria-hidden="true"
    />
  );
}
