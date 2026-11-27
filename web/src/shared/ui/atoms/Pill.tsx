import { cn } from "@/shared/lib/utils";

export type PillVariant =
  | "condition"
  | "warning"
  | "ok"
  | "caution"
  | "no"
  | "onDeep"
  | "eyebrow"
  | "filter"
  | "filterActive";

const VARIANT_CLASSES: Record<PillVariant, string> = {
  condition: "bg-violet-soft text-accent",
  warning: "bg-cream-warm text-faint",
  ok: "bg-ok-bg text-ok-text",
  caution: "bg-caution-bg text-caution",
  no: "bg-no-bg text-no-text",
  onDeep: "bg-violet-20 text-violet-on",
  eyebrow: "bg-white text-violet-deep border border-line",
  filter: "bg-white text-ink border border-line",
  filterActive: "bg-ink text-white border border-ink",
};

interface PillProps {
  children: React.ReactNode;
  variant?: PillVariant;
  icon?: React.ReactNode;
  className?: string;
}

export function Pill({
  children,
  variant = "condition",
  icon,
  className,
}: PillProps) {
  return (
    <span
      className={cn(
        "inline-flex items-center gap-1 rounded-full whitespace-nowrap",
        "font-sans font-semibold text-[12px] leading-none",
        "px-3 py-1.5",
        VARIANT_CLASSES[variant],
        className,
      )}
    >
      {icon && <span aria-hidden="true">{icon}</span>}
      {children}
    </span>
  );
}
