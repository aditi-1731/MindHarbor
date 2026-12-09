import type { InputHTMLAttributes, TextareaHTMLAttributes } from "react";
import { forwardRef } from "react";
import { cn } from "../../lib/utils";

export const Input = forwardRef<HTMLInputElement, InputHTMLAttributes<HTMLInputElement>>(
  ({ className, ...props }, ref) => (
    <input
      ref={ref}
      className={cn(
        "flex h-11 w-full rounded-xl border border-[#cbd8d6] bg-white px-3.5 py-2 text-sm text-[#1e2d2b] placeholder:text-[#849996] focus:border-[#2b7a78] focus:outline-none focus:ring-2 focus:ring-[#2b7a78]/20 disabled:cursor-not-allowed disabled:opacity-50 dark:border-[#2a3f44] dark:bg-[#0f191c] dark:text-[#eef5f4] dark:placeholder:text-[#657d7a] dark:focus:border-[#5eead4] dark:focus:ring-[#5eead4]/20",
        className
      )}
      {...props}
    />
  )
);
Input.displayName = "Input";

export const Textarea = forwardRef<
  HTMLTextAreaElement,
  TextareaHTMLAttributes<HTMLTextAreaElement>
>(({ className, ...props }, ref) => (
  <textarea
    ref={ref}
    className={cn(
      "flex min-h-[100px] w-full rounded-xl border border-[#cbd8d6] bg-white px-3.5 py-2.5 text-sm text-[#1e2d2b] placeholder:text-[#849996] focus:border-[#2b7a78] focus:outline-none focus:ring-2 focus:ring-[#2b7a78]/20 disabled:cursor-not-allowed disabled:opacity-50 dark:border-[#2a3f44] dark:bg-[#0f191c] dark:text-[#eef5f4] dark:placeholder:text-[#657d7a] dark:focus:border-[#5eead4] dark:focus:ring-[#5eead4]/20",
      className
    )}
    {...props}
  />
));
Textarea.displayName = "Textarea";
