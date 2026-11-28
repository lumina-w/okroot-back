import { cn } from "@/shared/lib/utils";

interface StepperProps {
  value: number | string;
  onDecrement: () => void;
  onIncrement: () => void;
  decrementLabel?: string;
  incrementLabel?: string;
  className?: string;
}

const STEP_BUTTON =
  "w-[34px] h-[34px] rounded-input grid place-items-center text-[18px] leading-none text-ink transition-colors duration-150 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary";

/** Pill with border: `−` · value · `+`. */
export function Stepper({
  value,
  onDecrement,
  onIncrement,
  decrementLabel = "Menos",
  incrementLabel = "Más",
  className,
}: StepperProps) {
  return (
    <span
      className={cn(
        "inline-flex items-center h-9 rounded-input border border-line bg-white",
        className,
      )}
    >
      <button
        type="button"
        onClick={onDecrement}
        aria-label={decrementLabel}
        className={STEP_BUTTON}
      >
        −
      </button>
      <span className="min-w-[22px] text-center font-display font-bold text-[15px] text-ink">
        {value}
      </span>
      <button
        type="button"
        onClick={onIncrement}
        aria-label={incrementLabel}
        className={STEP_BUTTON}
      >
        +
      </button>
    </span>
  );
}
