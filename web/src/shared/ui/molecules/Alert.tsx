import { cn } from "@/shared/lib/utils";

export type AlertVariant = "destructive" | "info" | "success";

const VARIANT_CLASSES: Record<AlertVariant, string> = {
  destructive: "bg-no-bg text-no",
  info: "bg-violet-soft text-accent",
  success: "bg-ok-bg text-ok",
};

interface AlertProps {
  children: React.ReactNode;
  variant?: AlertVariant;
  className?: string;
}

export function Alert({
  children,
  variant = "destructive",
  className,
}: AlertProps) {
  return (
    <div
      role="alert"
      aria-live="polite"
      className={cn(
        "rounded-input px-4 py-3",
        "font-sans font-medium text-body-sm leading-snug",
        VARIANT_CLASSES[variant],
        className,
      )}
    >
      {children}
    </div>
  );
}
