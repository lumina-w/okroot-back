import { useEffect } from "react";
import { cn } from "@/shared/lib/utils";

export type ToastVariant = "success" | "error" | "info";

export interface ToastMessage {
  message: string;
  variant?: ToastVariant;
}

interface ToastProps extends ToastMessage {
  onDismiss: () => void;
  /** Auto-dismiss delay in ms (default 2200). */
  duration?: number;
}

/**
 * Transient feedback: an `ink` pill centered above the nav. Auto-dismisses
 * and is dismissible. `variant` is kept for API compatibility; the design
 * uses a single style.
 */
export function Toast({ message, onDismiss, duration = 2200 }: ToastProps) {
  useEffect(() => {
    const t = setTimeout(onDismiss, duration);
    return () => clearTimeout(t);
  }, [onDismiss, duration, message]);

  return (
    <div
      role="status"
      aria-live="polite"
      className="fixed inset-x-0 bottom-[120px] z-[70] mx-auto flex max-w-md justify-center px-6"
    >
      <button
        type="button"
        onClick={onDismiss}
        className={cn(
          "rounded-full bg-ink px-[18px] py-3 text-center",
          "font-sans text-body-sm font-medium text-[#f2f2f2]",
          "animate-fade-in focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary",
        )}
      >
        {message}
      </button>
    </div>
  );
}
