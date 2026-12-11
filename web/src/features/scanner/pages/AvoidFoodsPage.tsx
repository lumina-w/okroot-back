import { useMemo, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import {
  ChevronDown,
  ChevronRight,
  Crown,
  RotateCcw,
  Search,
  ShieldAlert,
} from "lucide-react";

import { useScanHistory } from "@/features/scanner/hooks/useScanHistory";
import { VerdictBadge } from "@/features/scanner/components/VerdictBadge";
import { formatRecentDate } from "@/features/scanner/lib/formatRecentDate";
import { useScanQuota } from "@/shared/hooks/useScanQuota";
import { formatApiError } from "@/shared/api";
import { purchasesEnabled } from "@/shared/lib/platform";
import { usePageTitle } from "@/shared/lib/usePageTitle";
import { getVerdictTheme } from "@/shared/lib/verdictTheme";
import {
  Alert,
  BackButton,
  Button,
  Input,
  Skeleton,
  StickyBar,
} from "@/shared/ui";

type AvoidFilter = "all" | "no" | "caution";

const FILTER_OPTIONS: { id: AvoidFilter; label: string }[] = [
  { id: "all", label: "Todos" },
  { id: "no", label: "Evitar" },
  { id: "caution", label: "Precaución" },
];

export default function AvoidFoodsPage() {
  usePageTitle("Alimentos a evitar");
  const navigate = useNavigate();
  const { isPro } = useScanQuota();
  const {
    scans,
    isLoading,
    isError,
    error,
    refetch,
    hasNextPage,
    isFetchingNextPage,
    loadMore,
  } = useScanHistory();

  const [filter, setFilter] = useState<AvoidFilter>("all");
  const [query, setQuery] = useState("");

  const avoidScans = useMemo(
    () =>
      scans.filter((s) => s.verdict === "no" || s.verdict === "caution"),
    [scans],
  );

  const filteredScans = useMemo(() => {
    const q = query.trim().toLowerCase();
    return avoidScans.filter((s) => {
      if (filter !== "all" && s.verdict !== filter) return false;
      if (!q) return true;
      const haystack = [
        s.productName ?? "",
        s.brand ?? "",
        ...(s.triggeredConditions ?? []),
        ...(s.hiddenIngredients ?? []),
      ]
        .join(" ")
        .toLowerCase();
      return haystack.includes(q);
    });
  }, [avoidScans, filter, query]);

  return (
    <div className="screen min-h-dvh pb-8">
      <StickyBar
        left={<BackButton to="/scanner" label="Escáner" />}
        right={
          !isPro ? (
            <span className="inline-flex items-center gap-1 rounded-input bg-primary px-2.5 py-1 font-sans text-micro font-bold text-white shadow-sm">
              <Crown size={11} strokeWidth={2.2} aria-hidden="true" />
              Plan Pro
            </span>
          ) : undefined
        }
      />

      <header className="flex flex-col items-start gap-2 px-5 pt-4">
        <h1 className="m-0 font-display text-title font-extrabold text-ink">
          Alimentos a evitar
        </h1>
        <p className="m-0 font-sans text-body-sm text-muted">
          Productos que ya escaneaste y no te convienen, para recordar qué no
          comer cuando compres.
        </p>
      </header>

      <div className="flex flex-col gap-4 px-5 pb-6 pt-4">
        {!isPro ? (
          <div className="flex flex-col items-start gap-4 rounded-card border border-violet-line bg-gradient-to-br from-violet-soft via-white to-violet-mist/60 p-5 shadow-card">
            <span
              className="grid h-12 w-12 place-items-center rounded-input bg-primary text-white shadow-sm"
              aria-hidden="true"
            >
              <Crown size={22} strokeWidth={1.8} />
            </span>
            <div className="flex flex-col gap-1.5">
              <h2 className="m-0 font-display text-card font-bold text-ink">
                Función exclusiva de Plan Pro
              </h2>
              <p className="m-0 font-sans text-body-sm text-muted">
                Pásate a Pro para tener siempre a mano la lista filtrada y
                buscable de todos los alimentos con riesgo o ingredientes que te
                afectan.
              </p>
            </div>
            {purchasesEnabled() && (
              <Button
                variant="primary"
                onClick={() => navigate("/upgrade")}
                icon={<Crown size={18} strokeWidth={1.8} aria-hidden="true" />}
              >
                Mejorar a Pro
              </Button>
            )}
          </div>
        ) : (
          <>
            <div className="flex flex-col gap-3">
              <div className="relative">
                <Search
                  size={16}
                  strokeWidth={1.8}
                  aria-hidden="true"
                  className="pointer-events-none absolute left-3.5 top-1/2 z-10 -translate-y-1/2 text-muted"
                />
                <Input
                  type="search"
                  value={query}
                  onChange={(e) => setQuery(e.target.value)}
                  placeholder="Buscar producto, marca o ingrediente..."
                  aria-label="Buscar en alimentos a evitar"
                  className="pl-10"
                />
              </div>

              <div
                role="group"
                aria-label="Filtrar por nivel"
                className="flex flex-wrap gap-2"
              >
                {FILTER_OPTIONS.map(({ id, label }) => {
                  const active = filter === id;
                  const count =
                    id === "all"
                      ? avoidScans.length
                      : avoidScans.filter((s) => s.verdict === id).length;
                  return (
                    <button
                      key={id}
                      type="button"
                      aria-pressed={active}
                      onClick={() => setFilter(id)}
                      className={[
                        "inline-flex h-9 items-center gap-1.5 rounded-input border-2 px-3.5 font-sans text-label font-semibold transition-colors duration-150 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary",
                        active
                          ? "border-primary bg-violet-soft text-accent"
                          : "border-line bg-white text-ink",
                      ].join(" ")}
                    >
                      <span>{label}</span>
                      <span className="font-sans text-micro opacity-80">
                        {count}
                      </span>
                    </button>
                  );
                })}
              </div>
            </div>

            {isLoading && (
              <div
                className="flex flex-col gap-2.5"
                role="status"
                aria-label="Cargando alimentos a evitar"
              >
                {Array.from({ length: 4 }).map((_, i) => (
                  <Skeleton key={i} className="h-[74px] w-full rounded-card" />
                ))}
              </div>
            )}

            {!isLoading && isError && (
              <div className="flex flex-col gap-3">
                <Alert variant="destructive">
                  {formatApiError(error, "No pudimos cargar tu lista.")}
                </Alert>
                <Button
                  variant="secondary"
                  onClick={refetch}
                  icon={
                    <RotateCcw
                      size={16}
                      strokeWidth={1.8}
                      aria-hidden="true"
                    />
                  }
                >
                  Reintentar
                </Button>
              </div>
            )}

            {!isLoading && !isError && filteredScans.length === 0 && (
              <div className="flex flex-col items-center gap-3 rounded-card border border-line bg-white px-5 py-9 text-center">
                <span
                  className="grid h-[52px] w-[52px] place-items-center rounded-input bg-violet-soft text-primary"
                  aria-hidden="true"
                >
                  <ShieldAlert size={24} strokeWidth={1.8} />
                </span>
                <p className="m-0 font-display text-[19px] font-bold text-ink">
                  {avoidScans.length === 0
                    ? "Aún no tienes alimentos por evitar"
                    : "Sin resultados para tu búsqueda"}
                </p>
                <p className="m-0 font-sans text-body-sm text-muted">
                  {avoidScans.length === 0
                    ? "Cuando escanees un producto no apto o con precaución, aparecerá aquí automáticamente."
                    : "Prueba con otro nombre, marca o filtro."}
                </p>
                {avoidScans.length === 0 && (
                  <Link
                    to="/scanner"
                    className="inline-flex h-12 items-center rounded-full bg-primary px-[22px] font-sans text-body font-semibold text-white transition-colors duration-200 hover:bg-primary-hover focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary focus-visible:ring-offset-2"
                  >
                    Ir al escáner
                  </Link>
                )}
              </div>
            )}

            <ul className="m-0 flex list-none flex-col gap-2.5 p-0">
              {filteredScans.map((s) => {
                const tile = getVerdictTheme(s.verdict);
                const details = [
                  ...(s.triggeredConditions ?? []),
                  ...(s.hiddenIngredients ?? []),
                ].slice(0, 3);

                return (
                  <li key={s.id}>
                    <Link
                      to={`/scanner/history/${s.id}`}
                      className="flex items-center gap-3 rounded-card border border-line bg-white px-4 py-3.5 text-left transition-colors duration-150 hover:bg-cream focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary"
                    >
                      <span
                        aria-hidden="true"
                        className="grid h-10 w-10 shrink-0 place-items-center rounded-tile font-sans text-[16px] font-extrabold"
                        style={{ background: tile.bg, color: tile.fg }}
                      >
                        {tile.mark}
                      </span>
                      <span className="flex min-w-0 flex-1 flex-col gap-0.5">
                        <span className="truncate font-sans text-body font-semibold text-ink">
                          {s.productName?.trim() || "Producto sin nombre"}
                        </span>
                        <span className="truncate font-sans text-label text-muted">
                          {s.brand ? `${s.brand} · ` : ""}
                          {formatRecentDate(s.createdAt ?? s.scannedAt)}
                        </span>
                        {details.length > 0 && (
                          <span className="truncate font-sans text-micro font-medium normal-case tracking-normal text-no">
                            {details.join(" · ")}
                          </span>
                        )}
                      </span>
                      <VerdictBadge verdict={s.verdict} />
                      <ChevronRight
                        size={16}
                        strokeWidth={1.8}
                        aria-hidden="true"
                        className="shrink-0 text-muted"
                      />
                    </Link>
                  </li>
                );
              })}
            </ul>

            {hasNextPage && (
              <Button
                variant="secondary"
                onClick={loadMore}
                disabled={isFetchingNextPage}
                icon={
                  <ChevronDown size={18} strokeWidth={1.8} aria-hidden="true" />
                }
              >
                {isFetchingNextPage ? "Cargando…" : "Cargar más"}
              </Button>
            )}
          </>
        )}
      </div>
    </div>
  );
}
