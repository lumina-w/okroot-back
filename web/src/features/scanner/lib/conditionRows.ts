import type {
  ScanResultDomain,
  ScanRiskLevel,
} from "@/features/scanner/types/scanner";

/** Conditions the user has active; one row is rendered for each. */
export interface ActiveConditions {
  celiac?: boolean;
  diabetes?: boolean;
  lactose?: boolean;
}

const CONDITIONS: {
  key: keyof ActiveConditions;
  label: string;
  match: RegExp;
}[] = [
  { key: "celiac", label: "Celiaquía", match: /celi|gluten/i },
  { key: "diabetes", label: "Diabetes", match: /diab|az[uú]car|sugar|gluc/i },
  { key: "lactose", label: "Lactosa", match: /lact/i },
];

type RowState = "ok" | "caution" | "no";

export const ROW_MARK: Record<
  RowState,
  { mark: string; bg: string; fg: string }
> = {
  ok: { mark: "✓", bg: "var(--color-ok-bg)", fg: "var(--color-ok)" },
  caution: {
    mark: "!",
    bg: "var(--color-caution-bg)",
    fg: "var(--color-caution)",
  },
  no: { mark: "✕", bg: "var(--color-no-bg)", fg: "var(--color-no)" },
};

function rowDetail(
  triggered: boolean,
  state: RowState,
  riskLevel: ScanRiskLevel,
): string {
  if (!triggered) return "Sin problemas detectados";
  if (state === "no" || riskLevel === "contains")
    return "Contiene ingredientes que no te convienen";
  return "Posibles trazas o riesgo";
}

export function buildConditionRows(
  result: ScanResultDomain,
  active: ActiveConditions,
) {
  const rows = CONDITIONS.filter((c) => active[c.key]).map((c) => {
    const triggered = result.triggeredConditions.some((t) => c.match.test(t));
    const state: RowState = !triggered
      ? "ok"
      : result.verdict === "no"
        ? "no"
        : "caution";
    return {
      key: c.key,
      label: c.label,
      state,
      detail: rowDetail(triggered, state, result.riskLevel),
    };
  });
  if (rows.length > 0) return rows;
  // No active conditions known: still surface what the scan flagged.
  return result.triggeredConditions.map((t) => {
    const state: RowState = result.verdict === "no" ? "no" : "caution";
    return {
      key: t,
      label: t,
      state,
      detail: rowDetail(true, state, result.riskLevel),
    };
  });
}
