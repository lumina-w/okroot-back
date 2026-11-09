import { useParams } from "react-router-dom";

import { BackButton, Spinner } from "@/shared/ui";
import { MacrosGrid } from "@/features/scanner/components/MacrosGrid";
import { VerdictBadge } from "@/features/scanner/components/VerdictBadge";
import { useScanDetail } from "@/features/scanner/hooks/useScanDetail";
import {
  buildConditionRows,
  ROW_MARK,
} from "@/features/scanner/lib/conditionRows";
import { useAuthStore } from "@/features/auth/stores/auth";
import { usePageTitle } from "@/shared/lib/usePageTitle";
import type {
  ScanRiskLevel,
  ScanVerdict,
} from "@/features/scanner/types/scanner";

const RISK_LABEL: Record<ScanRiskLevel, string> = {
  safe: "Seguro",
  trace_risk: "Trazas posibles",
  contains: "Contiene",
  needs_complement: "Requiere complemento",
  unknown: "Sin determinar",
};

const CHIP_TONE: Record<ScanVerdict, { bg: string; fg: string }> = {
  ok: { bg: "var(--color-ok-bg)", fg: "var(--color-ok)" },
  caution: { bg: "var(--color-caution-bg)", fg: "var(--color-caution)" },
  no: { bg: "var(--color-no-bg)", fg: "var(--color-no)" },
  needs_complement: {
    bg: "var(--color-caution-bg)",
    fg: "var(--color-caution)",
  },
  unknown: { bg: "var(--color-cream-deep)", fg: "var(--color-muted)" },
};

function formatDate(iso?: string): string {
  if (!iso) return "";
  try {
    return new Intl.DateTimeFormat("es-CO", {
      day: "numeric",
      month: "long",
      year: "numeric",
      hour: "2-digit",
      minute: "2-digit",
    }).format(new Date(iso));
  } catch {
    return "";
  }
}

const MICRO_LABEL =
  "font-sans text-micro font-semibold uppercase leading-none tracking-[0.08em] text-muted";

export default function ScanDetailPage() {
  const { id } = useParams<{ id: string }>();
  const { scan, isLoading, isError } = useScanDetail(id);
  const user = useAuthStore((s) => s.user);

  usePageTitle(scan?.productName ?? "Detalle del escaneo");

  if (isLoading) {
    return (
      <div className="screen flex min-h-dvh items-center justify-center">
        <Spinner size={36} />
      </div>
    );
  }

  if (isError || !scan) {
    return (
      <div className="screen flex min-h-dvh flex-col items-center justify-center gap-4 px-6">
        <p className="m-0 text-center font-display text-section font-extrabold text-ink">
          No pudimos cargar este escaneo
        </p>
        <BackButton to="/scanner/history" label="Historial" />
      </div>
    );
  }

  const tone = CHIP_TONE[scan.verdict] ?? CHIP_TONE.unknown;
  const rows = buildConditionRows(scan, {
    celiac: user?.isCeliaca,
    diabetes: user?.isDiabetica,
    lactose: user?.isLactosa,
  });

  return (
    <div className="screen min-h-dvh pb-[120px]">
      <article
        aria-labelledby="scan-title"
        className="flex flex-col gap-[18px] px-5 pt-14"
      >
        <BackButton
          to="/scanner/history"
          label="Historial"
          className="self-start"
        />

        <div className="flex flex-col gap-2.5">
          <div className="flex items-center gap-2">
            <VerdictBadge verdict={scan.verdict} />
            <span className="ml-auto font-sans text-label text-muted">
              {RISK_LABEL[scan.riskLevel]}
            </span>
          </div>
          <h1
            id="scan-title"
            className="m-0 font-display text-title-detail font-extrabold text-ink"
          >
            {scan.productName?.trim() || "Producto sin nombre"}
          </h1>
          {scan.brand && (
            <p className="m-0 font-sans text-label text-muted">{scan.brand}</p>
          )}
          <span className="font-sans text-body-sm text-muted">
            {formatDate(scan.createdAt ?? scan.scannedAt)}
          </span>
        </div>

        {scan.analysisText?.trim() && (
          <p className="m-0 whitespace-pre-line rounded-card border border-line bg-white px-[18px] py-4 font-sans text-body leading-[1.6] text-ink-2">
            {scan.analysisText}
          </p>
        )}

        {rows.length > 0 && (
          <ul
            className="m-0 list-none rounded-card border border-line bg-white px-[18px] py-1"
            aria-label="Condiciones"
          >
            {rows.map((row) => {
              const m = ROW_MARK[row.state];
              return (
                <li
                  key={row.key}
                  className="flex items-center gap-3 border-b border-cream-deep py-3 last:border-b-0"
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

        {scan.crossContaminationWarning && (
          <p className="m-0 rounded-input bg-caution-bg px-4 py-3 font-sans text-body-sm font-medium text-caution">
            Posible contaminación cruzada en la elaboración.
          </p>
        )}

        <MacrosGrid macros={scan.macros} tone="white" />

        {scan.hiddenIngredients && scan.hiddenIngredients.length > 0 && (
          <div className="flex flex-col gap-2">
            <span className={MICRO_LABEL}>Ingredientes ocultos</span>
            <ul className="m-0 flex list-none flex-wrap gap-1.5 p-0">
              {scan.hiddenIngredients.map((h) => (
                <li
                  key={h}
                  className="rounded-full px-3 py-[7px] font-sans text-label font-semibold"
                  style={{ background: tone.bg, color: tone.fg }}
                >
                  {h}
                </li>
              ))}
            </ul>
          </div>
        )}

        {scan.suggestedComplements && scan.suggestedComplements.length > 0 && (
          <div className="flex flex-col gap-2">
            <span className={MICRO_LABEL}>Complementos sugeridos</span>
            <ul className="m-0 flex list-none flex-wrap gap-1.5 p-0">
              {scan.suggestedComplements.map((s) => (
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
      </article>
    </div>
  );
}
