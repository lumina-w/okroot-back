import { forwardRef } from "react";
import { cn } from "@/shared/lib/utils";

export type ButtonVariant =
  | "primary"
  | "secondary"
  | "soft"
  | "dark"
  | "danger-outline"
  /** @deprecated alias of `secondary`. */
  | "ghost"
  /** @deprecated alias of `dark`. */
  | "accent"
  /** @deprecated alias of `danger-outline`. */
  | "destructive";

/** md = 52px (inline actions), lg = 56px (screen CTA). */
export type ButtonSize = "md" | "lg";

interface ButtonProps extends React.ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: ButtonVariant;
  size?: ButtonSize;
  fullWidth?: boolean;
  icon?: React.ReactNode;
  /** Where the icon sits relative to the label (default: start). */
  iconPosition?: "start" | "end";
}

const SECONDARY =
  "bg-white text-primary border border-line hover:text-accent hover:border-primary";
const DARK = "bg-ink text-white hover:bg-ink-2";
const DANGER_OUTLINE = "bg-white text-no border border-line hover:border-no";

const VARIANT_CLASSES: Record<ButtonVariant, string> = {
  primary: "bg-primary text-white hover:bg-primary-hover shadow-cta",
  secondary: SECONDARY,
  soft: "bg-violet-soft text-primary hover:text-accent",
  dark: DARK,
  "danger-outline": DANGER_OUTLINE,
  ghost: SECONDARY,
  accent: DARK,
  destructive: DANGER_OUTLINE,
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
      iconPosition = "start",
      children,
      className,
      disabled,
      type = "button",
      ...props
    },
    ref,
  ) {
    const iconNode = (
      <span className="shrink-0" aria-hidden="true">
        {icon}
      </span>
    );

    return (
      <button
        ref={ref}
        type={type}
        disabled={disabled}
        className={cn(
          "inline-flex items-center justify-center gap-2",
          "font-sans font-semibold rounded-full",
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
        {icon && iconPosition === "start" && iconNode}
        {children}
        {icon && iconPosition === "end" && iconNode}
      </button>
    );
  },
);
