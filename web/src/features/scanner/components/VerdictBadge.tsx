import { getVerdictTheme } from "@/shared/lib/verdictTheme";
import type { ScanVerdict } from "@/features/scanner/types/scanner";

interface VerdictBadgeProps {
  verdict: ScanVerdict;
}

/** Small state pill (mark + label). */
export function VerdictBadge({ verdict }: VerdictBadgeProps) {
  const cfg = getVerdictTheme(verdict);

  return (
    <span
      className="inline-flex items-center gap-1 rounded-full px-3 py-[5px] font-sans text-label font-bold"
      style={{ background: cfg.bg, color: cfg.fg }}
    >
      <span aria-hidden="true">{cfg.mark}</span>
      {cfg.label}
    </span>
  );
}
