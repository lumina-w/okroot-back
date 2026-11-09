import { Button } from "@/shared/ui";
import type { CheckoutProvider } from "@/features/payments/types/payments";

const PROVIDER_LABEL: Record<CheckoutProvider, string> = {
  mercadopago: "Pagar con MercadoPago",
  stripe: "Pagar con tarjeta (Stripe)",
};

interface CheckoutButtonProps {
  provider: CheckoutProvider;
  onCheckout: (provider: CheckoutProvider) => void;
  loading?: boolean;
  disabled?: boolean;
}

/**
 * Single provider checkout CTA. Card data is never handled here — the click
 * asks the backend for a hosted-checkout URL and the browser is redirected out.
 */
export function CheckoutButton({
  provider,
  onCheckout,
  loading,
  disabled,
}: CheckoutButtonProps) {
  const label = PROVIDER_LABEL[provider];
  const primary = provider === "mercadopago";
  return (
    <Button
      variant={primary ? "primary" : "secondary"}
      size={primary ? "lg" : "md"}
      onClick={() => onCheckout(provider)}
      disabled={disabled || loading}
      className={primary ? undefined : "text-ink"}
      aria-label={label}
    >
      {loading ? "Redirigiendo…" : label}
    </Button>
  );
}
