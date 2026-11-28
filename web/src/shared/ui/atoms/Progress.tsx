import { cn } from "@/shared/lib/utils";

export type ProgressVariant = "normal" | "caution" | "exceeded";

interface ProgressProps {
  value: number; // 0–100
  variant?: ProgressVariant;
  height?: number;
  label?: string;
  className?: string;
}

const FILL_COLORS: Record<ProgressVariant, string> = {
  normal: "var(--color-primary)",
  caution: "var(--color-caution-bar)",
  exceeded: "var(--color-no)",
};

export function Progress({
  value,
  variant = "normal",
  height = 8,
  label,
  className,
}: ProgressProps) {
  const clamped = Math.min(Math.max(value, 0), 100);

  return (
    <div
      role="progressbar"
      aria-valuenow={Math.round(clamped)}
      aria-valuemin={0}
      aria-valuemax={100}
      aria-label={label}
      className={cn("rounded-full overflow-hidden", className)}
      style={{ height, background: "var(--color-violet-mist)" }}
    >
      <div
        style={{
          height: "100%",
          width: `${clamped}%`,
          background: FILL_COLORS[variant],
          borderRadius: 9999,
          transition: "width 500ms ease",
        }}
      />
    </div>
  );
}
