import type { Verdict } from "@/shared/types";

export interface VerdictThemeEntry {
  bg: string;
  fg: string;
  eyebrow: string;
  big: string;
  label: string;
  mark: string;
}

/**
 * Single source of truth for verdict colors, marks, and copy across the app
 * (DESIGN-SYSTEM §2).
 */
export const VERDICT_THEME: Record<Verdict, VerdictThemeEntry> = {
  ok: {
    bg: "var(--color-ok-bg)",
    fg: "var(--color-ok)",
    eyebrow: "Seguro para ti",
    big: "Sí",
    label: "Apto",
    mark: "✓",
  },
  caution: {
    bg: "var(--color-caution-bg)",
    fg: "var(--color-caution)",
    eyebrow: "Con cuidado",
    big: "Ojo",
    label: "Cuidado",
    mark: "!",
  },
  no: {
    bg: "var(--color-no-bg)",
    fg: "var(--color-no)",
    eyebrow: "No apto para ti",
    big: "No",
    label: "No apto",
    mark: "✕",
  },
  needs_complement: {
    bg: "var(--color-caution-bg)",
    fg: "var(--color-caution)",
    eyebrow: "Con cuidado",
    big: "Ojo",
    label: "Cuidado",
    mark: "!",
  },
  unknown: {
    bg: "var(--color-cream-deep)",
    fg: "var(--color-muted)",
    eyebrow: "Sin información",
    big: "?",
    label: "Sin datos",
    mark: "?",
  },
};

export function getVerdictTheme(verdict: Verdict): VerdictThemeEntry {
  return VERDICT_THEME[verdict] ?? VERDICT_THEME.unknown;
}
