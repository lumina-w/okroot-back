import { forwardRef, useId } from "react";
import { cn } from "@/shared/lib/utils";

interface InputProps extends React.InputHTMLAttributes<HTMLInputElement> {
  label?: string;
  error?: string;
  suffix?: React.ReactNode;
  /** 46px field with a 12px label, for dense grids. */
  compact?: boolean;
}

export const Input = forwardRef<HTMLInputElement, InputProps>(function Input(
  { label, error, suffix, compact, className, id, ...props },
  ref,
) {
  const generatedId = useId();
  const inputId = id ?? generatedId;
  const errorId = `${inputId}-error`;
  const suffixId = `${inputId}-suffix`;

  const describedBy =
    [error ? errorId : null, suffix ? suffixId : null]
      .filter(Boolean)
      .join(" ") || undefined;

  return (
    <div className="flex flex-col gap-1.5 w-full">
      {label && (
        <label
          htmlFor={inputId}
          className={cn(
            "font-sans font-semibold text-ink-2",
            compact ? "text-micro tracking-normal" : "text-label",
          )}
        >
          {label}
        </label>
      )}

      <div className="relative">
        <input
          ref={ref}
          id={inputId}
          aria-invalid={error ? true : undefined}
          aria-describedby={describedBy}
          className={cn(
            compact
              ? "w-full h-[46px] px-2.5 rounded-[14px] bg-white"
              : "w-full h-[52px] px-4 rounded-input bg-white",
            "font-sans text-body text-ink",
            "border-2 border-line-strong outline-none",
            "placeholder:text-faint",
            "transition-[border-color] duration-150",
            "focus:border-primary",
            suffix && "pr-[52px]",
            error && "border-no focus:border-no",
            className,
          )}
          {...props}
        />
        {suffix && (
          <div
            id={suffixId}
            className="absolute right-[14px] top-1/2 -translate-y-1/2 font-sans text-label text-muted font-medium pointer-events-none select-none"
          >
            {suffix}
          </div>
        )}
      </div>

      {error && (
        <p
          id={errorId}
          role="alert"
          aria-live="polite"
          className="font-sans text-label font-medium text-no"
        >
          {error}
        </p>
      )}
    </div>
  );
});
