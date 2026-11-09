import { Trash2, ScanLine, ChevronLeft, ChevronRight } from "lucide-react";
import { Link } from "react-router-dom";

import { MainLayout } from "@/shared/layout/MainLayout";
import { Skeleton, Button, Alert } from "@/shared/ui";
import { useScanHistory } from "@/features/scanner/hooks/useScanHistory";
import { formatRecentDate } from "@/features/scanner/lib/formatRecentDate";
import { usePageTitle } from "@/shared/lib/usePageTitle";
import type { ScanVerdict } from "@/features/scanner/types/scanner";

interface VerdictStyle {
  bg: string;
  fg: string;
  mark: string;
  label: string;
}

const VERDICT_STYLE: Record<ScanVerdict, VerdictStyle> = {
  ok: {
    bg: "var(--color-ok-bg)",
    fg: "var(--color-ok)",
    mark: "✓",
    label: "Apto",
  },
  caution: {
    bg: "var(--color-caution-bg)",
    fg: "var(--color-caution)",
    mark: "!",
    label: "Cuidado",
  },
  no: {
    bg: "var(--color-no-bg)",
    fg: "var(--color-no)",
    mark: "✕",
    label: "No apto",
  },
  needs_complement: {
    bg: "var(--color-caution-bg)",
    fg: "var(--color-caution)",
    mark: "!",
    label: "Cuidado",
  },
  unknown: {
    bg: "var(--color-cream-deep)",
    fg: "var(--color-muted)",
    mark: "?",
    label: "Sin datos",
  },
};

export default function ScanHistoryPage() {
  usePageTitle("Historial de escaneos");
  const {
    scans,
    isLoading,
    isError,
    remove,
    isRemoving,
    hasNextPage,
    isFetchingNextPage,
    loadMore,
  } = useScanHistory();

  return (
    <MainLayout>
      <header className="flex flex-col items-start gap-3 px-5 pt-7">
        <Link
          to="/scanner"
          className="inline-flex h-8 items-center gap-0.5 rounded-full border border-line bg-white pl-1.5 pr-3 font-sans text-micro font-semibold leading-none tracking-normal text-violet-deep focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary"
        >
          <ChevronLeft size={16} strokeWidth={1.8} aria-hidden="true" />
          Escáner{scans.length > 0 ? ` · ${scans.length}` : ""}
        </Link>
        <h1 className="m-0 font-display text-title font-extrabold text-ink">
          Historial
        </h1>
      </header>

      <div className="flex flex-col gap-4 px-5 pb-6 pt-4">
        {isLoading && (
          <div
            className="flex flex-col gap-2.5"
            role="status"
            aria-label="Cargando historial"
          >
            {Array.from({ length: 4 }).map((_, i) => (
              <Skeleton key={i} className="h-[68px] w-full rounded-card" />
            ))}
          </div>
        )}

        {!isLoading && isError && (
          <Alert variant="destructive">
            No pudimos cargar tu historial. Revisa tu conexión e intenta de
            nuevo.
          </Alert>
        )}

        {!isLoading && !isError && scans.length === 0 && (
          <div className="flex flex-col items-center gap-3 rounded-card border border-line bg-white px-5 py-9 text-center">
            <span
              className="grid h-[52px] w-[52px] place-items-center rounded-input bg-violet-soft text-primary"
              aria-hidden="true"
            >
              <ScanLine size={24} strokeWidth={1.8} />
            </span>
            <p className="m-0 font-display text-[19px] font-bold text-ink">
              Todavía no escaneas nada
            </p>
            <p className="m-0 font-sans text-body-sm text-muted">
              Tus escaneos aparecerán aquí.
            </p>
            <Link
              to="/scanner"
              className="inline-flex h-12 items-center rounded-full bg-primary px-[22px] font-sans text-body font-semibold text-white transition-colors duration-200 hover:bg-primary-hover focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary focus-visible:ring-offset-2"
            >
              Escanear ahora
            </Link>
          </div>
        )}

        <div className="flex flex-col gap-2.5">
          {scans.map((s) => {
            const cfg = VERDICT_STYLE[s.verdict] ?? VERDICT_STYLE.unknown;
            const name = s.productName?.trim() || "Producto sin nombre";
            return (
              <article
                key={s.id}
                className="flex items-center gap-1 rounded-card border border-line bg-white py-1.5 pl-3.5 pr-1.5"
              >
                <Link
                  to={`/scanner/history/${s.id}`}
                  className="flex min-w-0 flex-1 items-center gap-3 rounded-input py-2 text-left focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary"
                >
                  <span
                    aria-hidden="true"
                    className="grid h-11 w-11 shrink-0 place-items-center rounded-tile font-sans text-[16px] font-extrabold"
                    style={{ background: cfg.bg, color: cfg.fg }}
                  >
                    {cfg.mark}
                  </span>
                  <span className="flex min-w-0 flex-1 flex-col gap-[5px]">
                    <span className="truncate font-sans text-body font-semibold text-ink">
                      {name}
                    </span>
                    <span className="flex items-center gap-2">
                      <span
                        className="rounded-full px-[9px] py-[3px] font-sans text-micro font-semibold leading-none tracking-normal"
                        style={{ background: cfg.bg, color: cfg.fg }}
                      >
                        {cfg.label}
                      </span>
                      <span className="font-sans text-[12.5px] text-muted">
                        {formatRecentDate(s.createdAt ?? s.scannedAt)}
                      </span>
                    </span>
                  </span>
                  <ChevronRight
                    size={18}
                    strokeWidth={1.8}
                    className="shrink-0 text-line-strong"
                    aria-hidden="true"
                  />
                </Link>
                <button
                  type="button"
                  onClick={() => void remove(s.id)}
                  disabled={isRemoving}
                  aria-label={`Eliminar escaneo de ${s.productName?.trim() || "producto"}`}
                  className="grid h-11 w-11 shrink-0 place-items-center rounded-full text-line-strong transition-colors duration-150 hover:bg-no-bg hover:text-no focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary disabled:opacity-50"
                >
                  <Trash2 size={17} strokeWidth={1.8} aria-hidden="true" />
                </button>
              </article>
            );
          })}
        </div>

        {hasNextPage && (
          <Button
            variant="secondary"
            onClick={loadMore}
            disabled={isFetchingNextPage}
          >
            {isFetchingNextPage ? "Cargando…" : "Cargar más"}
          </Button>
        )}
      </div>
    </MainLayout>
  );
}
