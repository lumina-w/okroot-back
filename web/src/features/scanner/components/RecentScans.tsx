import { Link } from "react-router-dom";

import { formatRecentDate } from "@/features/scanner/lib/formatRecentDate";
import { VerdictBadge } from "@/features/scanner/components/VerdictBadge";
import type {
  ScanResultDomain,
  ScanVerdict,
} from "@/features/scanner/types/scanner";

interface TileStyle {
  bg: string;
  fg: string;
  mark: string;
}

const TILE: Record<ScanVerdict, TileStyle> = {
  ok: { bg: "var(--color-ok-bg)", fg: "var(--color-ok)", mark: "✓" },
  caution: {
    bg: "var(--color-caution-bg)",
    fg: "var(--color-caution)",
    mark: "!",
  },
  no: { bg: "var(--color-no-bg)", fg: "var(--color-no)", mark: "✕" },
  needs_complement: {
    bg: "var(--color-caution-bg)",
    fg: "var(--color-caution)",
    mark: "!",
  },
  unknown: {
    bg: "var(--color-cream-deep)",
    fg: "var(--color-muted)",
    mark: "?",
  },
};

interface RecentScansProps {
  scans: ScanResultDomain[];
}

/** "Escaneos recientes" list shown under the capture card. */
export function RecentScans({ scans }: RecentScansProps) {
  if (scans.length === 0) return null;

  return (
    <section
      className="flex flex-col gap-2.5"
      aria-labelledby="recent-scans-title"
    >
      <div className="flex items-baseline justify-between">
        <h2
          id="recent-scans-title"
          className="m-0 font-display text-section font-extrabold text-ink"
        >
          Escaneos recientes
        </h2>
        <Link
          to="/scanner/history"
          className="rounded-full font-sans text-label font-semibold text-primary hover:text-accent focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary"
        >
          Ver historial
        </Link>
      </div>
      <ul className="m-0 list-none overflow-hidden rounded-card border border-line bg-white p-0">
        {scans.map((s, i) => {
          const tile = TILE[s.verdict] ?? TILE.unknown;
          return (
            <li key={s.id}>
              <Link
                to={`/scanner/history/${s.id}`}
                className={`flex items-center gap-3 bg-white px-4 py-3.5 text-left transition-colors duration-150 hover:bg-cream focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-inset focus-visible:ring-primary ${
                  i < scans.length - 1 ? "border-b border-cream-deep" : ""
                }`}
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
                  <span className="font-sans text-[12.5px] text-muted">
                    {formatRecentDate(s.createdAt ?? s.scannedAt)}
                  </span>
                </span>
                <VerdictBadge verdict={s.verdict} />
              </Link>
            </li>
          );
        })}
      </ul>
    </section>
  );
}
