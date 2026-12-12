import { Link } from "react-router-dom";
import { ChevronRight, Crown, ShieldAlert } from "lucide-react";

import type { ScanResultDomain } from "@/features/scanner/types/scanner";

interface AvoidFoodsBannerProps {
  isPro: boolean;
  scans: ScanResultDomain[];
}

/** Entry card on ScannerPage leading to the Pro-only list of avoided foods. */
export function AvoidFoodsBanner({ isPro, scans }: AvoidFoodsBannerProps) {
  const avoidCount = scans.filter(
    (s) => s.verdict === "no" || s.verdict === "caution",
  ).length;

  return (
    <Link
      to="/scanner/avoid"
      className="flex items-center gap-3 rounded-card border border-line bg-gradient-to-br from-violet-soft via-white to-violet-mist/50 p-4 text-left shadow-card transition-colors duration-150 hover:border-primary focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary"
    >
      <span
        aria-hidden="true"
        className="grid h-11 w-11 shrink-0 place-items-center rounded-input bg-no-bg text-no"
      >
        <ShieldAlert size={20} strokeWidth={1.8} />
      </span>

      <span className="flex min-w-0 flex-1 flex-col gap-0.5">
        <span className="flex items-center gap-2">
          <span className="truncate font-display text-card font-bold text-ink">
            Alimentos a evitar
          </span>
          {!isPro && (
            <span className="inline-flex shrink-0 items-center gap-1 rounded-input bg-primary px-2 py-0.5 font-sans text-micro font-bold text-white">
              <Crown size={10} strokeWidth={2.2} aria-hidden="true" />
              Pro
            </span>
          )}
        </span>
        <span className="font-sans text-label text-muted">
          {isPro
            ? avoidCount > 0
              ? `${avoidCount} producto${avoidCount === 1 ? "" : "s"} escaneado${avoidCount === 1 ? "" : "s"} que no te convienen`
              : "Consulta rápida de productos que no debes comer"
            : "Guarda y busca lo que debes evitar cuando vayas a comprar"}
        </span>
      </span>

      <ChevronRight
        size={18}
        strokeWidth={1.8}
        aria-hidden="true"
        className="shrink-0 text-muted"
      />
    </Link>
  );
}
