import type { ScanVerdict } from "@/features/scanner/types/scanner";

interface VerdictStyle {
  bg: string;
  fg: string;
  label: string;
  mark: string;
}

const VERDICT_STYLE: Record<ScanVerdict, VerdictStyle> = {
  ok: {
    bg: "var(--color-ok-bg)",
    fg: "var(--color-ok)",
    label: "Apto",
    mark: "✓",
  },
  caution: {
    bg: "var(--color-caution-bg)",
    fg: "var(--color-caution)",
    label: "Cuidado",
    mark: "!",
  },
  no: {
    bg: "var(--color-no-bg)",
    fg: "var(--color-no)",
    label: "No apto",
    mark: "✕",
  },
  needs_complement: {
    bg: "var(--color-caution-bg)",
    fg: "var(--color-caution)",
    label: "Cuidado",
    mark: "!",
  },
  unknown: {
    bg: "var(--color-cream-deep)",
    fg: "var(--color-muted)",
    label: "Sin datos",
    mark: "?",
  },
};

interface VerdictBadgeProps {
  verdict: ScanVerdict;
}

/** Small state pill (mark + label). Owns the verdict→style mapping. */
export function VerdictBadge({ verdict }: VerdictBadgeProps) {
  const cfg = VERDICT_STYLE[verdict];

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
