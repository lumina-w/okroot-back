import { forwardRef } from "react";
import { cn } from "@/shared/lib/utils";

export type ButtonVariant = "primary" | "secondary" | "destructive";

/** md = 52px (inline actions), lg = 56px (screen CTA). */
export type ButtonSize = "md" | "lg";

interface ButtonProps extends React.ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: ButtonVariant;
  size?: ButtonSize;
  fullWidth?: boolean;
  icon?: React.ReactNode;
}

const VARIANT_CLASSES: Record<ButtonVariant, string> = {
  primary: "bg-primary text-white hover:bg-primary-hover shadow-cta",
  secondary:
    "bg-white text-primary border border-line hover:text-accent hover:border-primary",
  destructive: "bg-no text-white hover:opacity-90",
};

const SIZE_CLASSES: Record<ButtonSize, string> = {
  md: "h-[52px] px-5 text-body",
  lg: "h-14 px-6 text-body-lg",
};

export const Button = forwardRef<HTMLButtonElement, ButtonProps>(
  function Button(
    {
      variant = "primary",
      size = "md",
      fullWidth = true,
      icon,
      children,
      className,
      disabled,
      type = "button",
      ...props
    },
    ref,
  ) {
    return (
      <button
        ref={ref}
        type={type}
        disabled={disabled}
        className={cn(
          "inline-flex items-center justify-center gap-2",
          "font-sans font-semibold rounded-input",
          SIZE_CLASSES[size],
          "transition-[transform,background-color,border-color,color,box-shadow,opacity] duration-200",
          "active:scale-[0.98]",
          "focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary focus-visible:ring-offset-2",
          "disabled:opacity-40 disabled:pointer-events-none",
          fullWidth && "w-full",
          VARIANT_CLASSES[variant],
          className,
        )}
        {...props}
      >
        {icon && (
          <span className="shrink-0" aria-hidden="true">
            {icon}
          </span>
        )}
        {children}
      </button>
    );
  },
);
