import { useEffect, useRef, useState } from "react";
import { Link, useNavigate, useSearchParams } from "react-router-dom";
import { BookOpen, Check, ShoppingBag } from "lucide-react";

import { MainLayout } from "@/shared/layout/MainLayout";
import { Button } from "@/shared/ui";
import { paymentsApi } from "@/features/payments/api/paymentsApi";
import { useAuthStore } from "@/features/auth/stores/auth";
import { useSubscriptionStore } from "@/features/payments/stores/subscription";
import { usePageTitle } from "@/shared/lib/usePageTitle";

/** Poll the subscription endpoint while the webhook is still being processed. */
const POLL_INTERVAL_MS = 2500;
const MAX_ATTEMPTS = 12; // ~30s

type Phase = "verifying" | "pro" | "timeout";

export default function PaymentSuccess() {
  usePageTitle("Pago confirmado");
  const [params] = useSearchParams();
  const navigate = useNavigate();
  const [phase, setPhase] = useState<Phase>("verifying");
  const attemptsRef = useRef(0);
  const setSubscription = useSubscriptionStore((s) => s.setSubscription);

  // Stripe returns the Checkout Session id.
  const reference = params.get("session_id");

  useEffect(() => {
    let cancelled = false;
    let timer: ReturnType<typeof setTimeout> | null = null;

    const applyPro = (periodEnd: string | null) => {
      setSubscription({
        plan: "pro",
        status: "active",
        isPro: true,
        periodEnd,
        scansUsed: 0,
        scansLimit: null,
        scansRemaining: null,
        resetsAt: null,
      });
      const store = useAuthStore.getState();
      if (store.user && !store.user.isPro) store.updateUser({ isPro: true });
      setPhase("pro");
    };

    const poll = async () => {
      attemptsRef.current += 1;
      try {
        const sub = await paymentsApi.getSubscription();
        if (cancelled) return;
        if (sub.plan === "pro") {
          applyPro(sub.periodEnd);
          return;
        }
      } catch {
        /* ignore — webhook may not have landed yet, keep polling */
      }
      if (cancelled) return;
      if (attemptsRef.current >= MAX_ATTEMPTS) {
        setPhase("timeout");
        return;
      }
      timer = setTimeout(poll, POLL_INTERVAL_MS);
    };

    void poll();
    return () => {
      cancelled = true;
      if (timer) clearTimeout(timer);
    };
  }, [setSubscription]);

  const TITLE = "m-0 font-display text-title font-extrabold text-ink";
  const TEXT = "m-0 max-w-[30ch] font-sans text-body text-muted";

  return (
    <MainLayout>
      <div className="flex flex-col items-center gap-5 px-6 pb-6 pt-16 text-center">
        {phase === "verifying" && (
          <>
            <div
              className="h-16 w-16 animate-spin rounded-full border-4 border-violet-mist border-t-primary"
              aria-hidden="true"
            />
            <div
              role="status"
              aria-live="polite"
              className="flex flex-col items-center gap-5"
            >
              <h1 className="m-0 font-display text-title-detail font-extrabold text-ink">
                Procesando tu pago…
              </h1>
              <p className={TEXT}>
                Estamos confirmando tu suscripción. Tarda unos segundos.
              </p>
            </div>
          </>
        )}

        {phase === "pro" && (
          <>
            <span
              className="grid h-20 w-20 animate-verdict-in place-items-center rounded-full bg-feature text-white shadow-feature"
              aria-hidden="true"
            >
              <Check size={36} strokeWidth={2.2} />
            </span>
            <div
              role="status"
              aria-live="polite"
              className="flex flex-col items-center gap-5"
            >
              <h1 className={TITLE}>Listo. Ya eres Pro.</h1>
              <p className={TEXT}>
                Tu suscripción OKroot Pro está activa. Disfruta de escaneos
                ilimitados y más.
              </p>
            </div>
            <div className="flex w-full flex-col gap-2.5">
              <Button
                size="lg"
                onClick={() => navigate("/diary")}
                icon={<BookOpen size={18} strokeWidth={1.8} aria-hidden="true" />}
              >
                Ir al diario
              </Button>
              <Button
                size="lg"
                variant="secondary"
                onClick={() => navigate("/market")}
                icon={<ShoppingBag size={18} strokeWidth={1.8} aria-hidden="true" />}
              >
                Ver mi mercado
              </Button>
            </div>
          </>
        )}

        {phase === "timeout" && (
          <>
            <div
              className="h-16 w-16 rounded-full border-4 border-violet-mist"
              aria-hidden="true"
            />
            <div
              role="status"
              aria-live="polite"
              className="flex flex-col items-center gap-5"
            >
              <h1 className="m-0 font-display text-title-detail font-extrabold text-ink">
                Tu pago se está procesando
              </h1>
              <p className={TEXT}>
                A veces tarda unos minutos. Tu plan se actualizará
                automáticamente cuando se confirme. Puedes volver y seguir
                usando OKroot.
              </p>
            </div>
            <Link
              to="/diary"
              className="font-sans text-body font-semibold text-primary hover:text-accent focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary rounded-full px-2"
            >
              Volver al diario
            </Link>
          </>
        )}

        {reference && (
          <p className="m-0 font-mono text-micro font-normal normal-case tracking-normal text-faint">
            Ref: {reference}
          </p>
        )}
      </div>
    </MainLayout>
  );
}
