import type { ButtonHTMLAttributes } from "react";
import { forwardRef } from "react";
import { cva, type VariantProps } from "class-variance-authority";
import { cn } from "../../lib/utils";

const buttonVariants = cva(
  "inline-flex items-center justify-center gap-2 rounded-xl text-sm font-semibold transition-all duration-150 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-[#2b7a78] disabled:pointer-events-none disabled:opacity-50 cursor-pointer",
  {
    variants: {
      variant: {
        primary:
          "bg-[#2b7a78] text-white shadow-sm hover:bg-[#226260] active:scale-[0.99] dark:bg-[#3aaea9] dark:text-[#0b1517] dark:hover:bg-[#52c4bf]",
        secondary:
          "bg-[#def2f1] text-[#1e4e4c] hover:bg-[#cbe9e7] dark:bg-[#193538] dark:text-[#a8e1de] dark:hover:bg-[#204549]",
        outline:
          "border border-[#cbd8d6] bg-white text-[#1e2d2b] hover:bg-[#f0f5f4] dark:border-[#2a3f44] dark:bg-[#152226] dark:text-[#e6efed] dark:hover:bg-[#1c2d32]",
        ghost:
          "text-[#4a615e] hover:bg-[#eaf1f0] hover:text-[#1e2d2b] dark:text-[#9cb5b1] dark:hover:bg-[#1a2b2f] dark:hover:text-white",
        crisis:
          "bg-[#b91c1c] text-white shadow-sm hover:bg-[#991b1b] dark:bg-[#dc2626] dark:hover:bg-[#b91c1c]",
        danger:
          "bg-red-50 text-red-700 border border-red-200 hover:bg-red-100 dark:bg-red-950/50 dark:text-red-300 dark:border-red-900",
      },
      size: {
        sm: "h-9 px-3.5 text-xs",
        md: "h-10.5 px-5 text-sm",
        lg: "h-12 px-6 text-base",
        icon: "h-10 w-10 p-0",
      },
    },
    defaultVariants: {
      variant: "primary",
      size: "md",
    },
  }
);

export interface ButtonProps
  extends ButtonHTMLAttributes<HTMLButtonElement>,
    VariantProps<typeof buttonVariants> {}

export const Button = forwardRef<HTMLButtonElement, ButtonProps>(
  ({ className, variant, size, ...props }, ref) => (
    <button
      ref={ref}
      className={cn(buttonVariants({ variant, size }), className)}
      {...props}
    />
  )
);
Button.displayName = "Button";
