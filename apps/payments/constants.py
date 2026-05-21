"""Constants for the payments app.

Pricing and the Pro period length live here so services, the expiry command,
and tests all read the same source of truth.
"""

# Length of a paid Pro period. The spec says "now + 1 month"; we use a fixed
# 30-day window so renewal math is deterministic and timezone-agnostic.
PRO_PERIOD_DAYS = 30

# Payment provider identifiers, also stored in Subscription.payment_method.
PROVIDER_MERCADOPAGO = "mercadopago"
PROVIDER_STRIPE = "stripe"

# Currency per provider. MercadoPago bills LATAM (ARS by default here);
# Stripe bills in USD.
MERCADOPAGO_CURRENCY = "ARS"
STRIPE_CURRENCY = "usd"
