import { useNavigate } from "react-router-dom";
import { Crown } from "lucide-react";

import { Button } from "@/shared/ui";
import { purchasesEnabled } from "@/shared/lib/platform";

interface UpgradePromptProps {
  open: boolean;
  onClose: () => void;
  /** Body copy — defaults to the scan-limit message. */
  message?: string;
  title?: string;
}

const DEFAULT_TITLE = "Llegaste al límite";
const DEFAULT_MESSAGE =
  "Alcanzaste los 30 escaneos mensuales del plan Free. Mejora a Pro para escaneos ilimitados.";
// Native app: no purchase flow, so no call to upgrade.
const NATIVE_MESSAGE =
  "Alcanzaste los 30 escaneos mensuales del plan Free. Tu cupo se renueva el próximo mes.";

/**
 * Modal nudging non-Pro users to upgrade (e.g. after the monthly scan limit).
 * Routes to /upgrade; never blocks the rest of the app once dismissed. In the
 * native app it only informs: there is no purchase flow there.
 */
export function UpgradePrompt({
  open,
  onClose,
  message,
  title,
}: UpgradePromptProps) {
  const navigate = useNavigate();
  if (!open) return null;
  const canPurchase = purchasesEnabled();

  return (
    <div
      className="fixed inset-0 z-[80] flex items-end justify-center px-4 pb-[110px] sm:items-center sm:pb-0"
      style={{ background: "rgb(20 20 20 / 0.4)" }}
      role="dialog"
      aria-modal="true"
      aria-labelledby="upgrade-prompt-title"
      onClick={onClose}
    >
      <div
        className="flex w-full max-w-md animate-sheet-in flex-col gap-3.5 rounded-hero bg-white p-[22px] shadow-feature"
        onClick={(e) => e.stopPropagation()}
      >
        <div className="flex items-start gap-3">
          <span
            className="grid h-11 w-11 shrink-0 place-items-center rounded-tile bg-violet-soft text-primary"
            aria-hidden="true"
          >
            <Crown size={22} strokeWidth={1.8} />
          </span>
          <div className="flex flex-1 flex-col gap-1">
            <h2
              id="upgrade-prompt-title"
              className="m-0 font-display text-section font-extrabold text-ink"
            >
              {title ?? DEFAULT_TITLE}
            </h2>
            <p className="m-0 font-sans text-body-sm text-muted">
              {message ?? (canPurchase ? DEFAULT_MESSAGE : NATIVE_MESSAGE)}
            </p>
          </div>
        </div>

        {canPurchase ? (
          <>
            <Button
              variant="primary"
              onClick={() => {
                onClose();
                navigate("/upgrade");
              }}
            >
              Mejorar a Pro
            </Button>
            <button
              type="button"
              onClick={onClose}
              className="h-11 rounded-full font-sans text-body font-semibold text-muted focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary"
            >
              Ahora no
            </button>
          </>
        ) : (
          <Button variant="primary" onClick={onClose}>
            Entendido
          </Button>
        )}
      </div>
    </div>
  );
}
