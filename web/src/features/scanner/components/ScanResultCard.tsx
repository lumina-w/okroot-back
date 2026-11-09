import { Button } from "@/shared/ui";
import { MacrosGrid } from "@/features/scanner/components/MacrosGrid";
import {
  buildConditionRows,
  ROW_MARK,
  type ActiveConditions,
} from "@/features/scanner/lib/conditionRows";
import type {
  ScanResultDomain,
  ScanVerdict,
} from "@/features/scanner/types/scanner";

/**
 * Shown when the verdict is `unknown` but the backend didn't return a concrete
 * reason. Always give the user actionable causes instead of a dead-end label.
 */
const UNKNOWN_FALLBACK =
  "No pudimos leer la etiqueta con claridad. Suele pasar por foto borrosa, poca luz, reflejos sobre el envase o texto cortado. Vuelve a intentar enfocando la lista de ingredientes con buena iluminación.";

interface VerdictStyle {
  bg: string;
  fg: string;
  eyebrow: string;
  big: string;
}

const VERDICT_STYLE: Record<ScanVerdict, VerdictStyle> = {
  ok: {
    bg: "var(--color-ok-bg)",
    fg: "var(--color-ok)",
    eyebrow: "Seguro para ti",
    big: "Sí",
  },
  caution: {
    bg: "var(--color-caution-bg)",
    fg: "var(--color-caution)",
    eyebrow: "Con cuidado",
    big: "Ojo",
  },
  no: {
    bg: "var(--color-no-bg)",
    fg: "var(--color-no)",
    eyebrow: "No apto para ti",
    big: "No",
  },
  needs_complement: {
    bg: "var(--color-caution-bg)",
    fg: "var(--color-caution)",
    eyebrow: "Con cuidado",
    big: "Ojo",
  },
  unknown: {
    bg: "var(--color-cream-deep)",
    fg: "var(--color-muted)",
    eyebrow: "Sin información",
    big: "?",
  },
};

interface ScanResultCardProps {
  result: ScanResultDomain;
  onRescan: () => void;
  /** The user's active conditions; drives the per-condition rows. */
  conditions?: ActiveConditions;
}

export function ScanResultCard({
  result,
  onRescan,
  conditions = {},
}: ScanResultCardProps) {
  const cfg = VERDICT_STYLE[result.verdict] ?? VERDICT_STYLE.unknown;
  const rows = buildConditionRows(result, conditions);
  const summary =
    result.analysisText?.trim() ||
    (result.verdict === "unknown" ? UNKNOWN_FALLBACK : "");
  const chips = result.hiddenIngredients ?? [];

  return (
    <article
      className="animate-verdict-in overflow-hidden rounded-hero border border-line bg-white shadow-feature"
      aria-label={`Resultado del análisis: ${result.productName ?? "producto"}`}
    >
      <div
        className="flex items-end justify-between gap-3 px-[22px] pb-5 pt-[22px]"
        style={{ background: cfg.bg }}
        role="status"
        aria-live="assertive"
      >
        <div className="flex min-w-0 flex-col gap-1.5">
          <span
            className="font-sans text-micro font-semibold uppercase leading-none tracking-[0.08em]"
            style={{ color: cfg.fg }}
          >
            {cfg.eyebrow}
          </span>
          <h2 className="m-0 font-display text-[26px] font-extrabold leading-[1.05] tracking-[-0.035em] text-ink">
            {result.productName ?? "Producto sin nombre"}
          </h2>
          {result.brand && (
            <p className="m-0 font-sans text-label text-muted">
              {result.brand}
            </p>
          )}
          {summary && (
            <p className="m-0 whitespace-pre-line font-sans text-body-sm text-ink-2">
              {summary}
            </p>
          )}
        </div>
        <span
          aria-hidden="true"
          className="font-display text-verdict font-extrabold"
          style={{ color: cfg.fg }}
        >
          {cfg.big}
        </span>
      </div>

      {rows.length > 0 && (
        <ul className="m-0 list-none px-[22px] pb-1 pt-2">
          {rows.map((row) => {
            const m = ROW_MARK[row.state];
            return (
              <li
                key={row.key}
                className="flex items-center gap-3 border-b border-cream-deep py-3"
              >
                <span
                  aria-hidden="true"
                  className="grid h-[30px] w-[30px] shrink-0 place-items-center rounded-full font-sans text-body-sm font-extrabold"
                  style={{ background: m.bg, color: m.fg }}
                >
                  {m.mark}
                </span>
                <span className="flex flex-1 flex-col gap-px">
                  <span className="font-sans text-body font-semibold text-ink">
                    {row.label}
                  </span>
                  <span className="font-sans text-label text-muted">
                    {row.detail}
                  </span>
                </span>
              </li>
            );
          })}
        </ul>
      )}

      <div className="flex flex-col gap-4 px-[22px] pb-[22px] pt-3.5">
        {result.crossContaminationWarning && (
          <p className="m-0 rounded-input bg-caution-bg px-4 py-3 font-sans text-label font-medium text-caution">
            Posible contaminación cruzada en la elaboración.
          </p>
        )}

        {chips.length > 0 && (
          <div className="flex flex-col gap-2">
            <span className="font-sans text-micro font-semibold uppercase leading-none tracking-[0.08em] text-muted">
              Lo que encontró la IA
            </span>
            <ul className="m-0 flex list-none flex-wrap gap-1.5 p-0">
              {chips.map((h) => (
                <li
                  key={h}
                  className="rounded-full px-3 py-[7px] font-sans text-label font-semibold"
                  style={{ background: cfg.bg, color: cfg.fg }}
                >
                  {h}
                </li>
              ))}
            </ul>
          </div>
        )}

        {result.suggestedComplements &&
          result.suggestedComplements.length > 0 && (
            <div className="flex flex-col gap-2">
              <span className="font-sans text-micro font-semibold uppercase leading-none tracking-[0.08em] text-muted">
                Complementos sugeridos
              </span>
              <ul className="m-0 flex list-none flex-wrap gap-1.5 p-0">
                {result.suggestedComplements.map((s) => (
                  <li
                    key={s}
                    className="rounded-full bg-ok-bg px-3 py-[7px] font-sans text-label font-semibold text-ok"
                  >
                    {s}
                  </li>
                ))}
              </ul>
            </div>
          )}

        <MacrosGrid macros={result.macros} />

        <Button variant="primary" onClick={onRescan}>
          Nuevo escaneo
        </Button>

        <p className="m-0 font-sans text-micro font-normal normal-case leading-normal tracking-normal text-faint">
          Es una ayuda para decidir, no reemplaza el criterio de tu médico.
        </p>
      </div>
    </article>
  );
}
