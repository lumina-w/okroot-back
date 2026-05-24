import json
import logging

from drf_spectacular.utils import extend_schema
from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from .serializers import (
    CheckoutRequestSerializer,
    CheckoutResponseSerializer,
    PaymentErrorResponseSerializer,
    SubscriptionResponseSerializer,
    SubscriptionSerializer,
)
from .services import (
    create_mercadopago_checkout,
    create_stripe_checkout,
    get_subscription,
    process_mercadopago_webhook,
    process_stripe_webhook,
    reset_scan_period_if_needed,
    verify_and_parse_stripe_event,
    verify_mercadopago_signature,
)

logger = logging.getLogger("apps.payments.services")


_CHECKOUT_SCHEMA = {
    "request": CheckoutRequestSerializer,
    "responses": {
        200: CheckoutResponseSerializer,
        400: PaymentErrorResponseSerializer,
        502: PaymentErrorResponseSerializer,
    },
}


class _CheckoutView(APIView):
    """Shared checkout flow; subclasses plug in the provider's service fn."""

    checkout_fn = None
    provider = ""

    def post(self, request):
        serializer = CheckoutRequestSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(
                {"error": "Datos inválidos.", "detail": serializer.errors},
                status=status.HTTP_400_BAD_REQUEST,
            )
        try:
            checkout_url = self.checkout_fn(
                user=request.user, plan=serializer.validated_data["plan"]
            )
        except Exception as exc:
            logger.error(
                "payments.checkout.%s.failed user=%s error=%s",
                self.provider,
                request.user.pk,
                exc,
            )
            return Response(
                {
                    "error": "No se pudo iniciar el checkout.",
                    "detail": "El proveedor de pagos no está disponible.",
                },
                status=status.HTTP_502_BAD_GATEWAY,
            )
        return Response(
            {"data": {"checkout_url": checkout_url}, "message": "Checkout creado."}
        )


class MercadoPagoCheckoutView(_CheckoutView):
    provider = "mercadopago"
    checkout_fn = staticmethod(create_mercadopago_checkout)

    @extend_schema(summary="Create a MercadoPago Pro checkout", **_CHECKOUT_SCHEMA)
    def post(self, request):
        return super().post(request)


class StripeCheckoutView(_CheckoutView):
    provider = "stripe"
    checkout_fn = staticmethod(create_stripe_checkout)

    @extend_schema(summary="Create a Stripe Pro checkout", **_CHECKOUT_SCHEMA)
    def post(self, request):
        return super().post(request)


class MercadoPagoWebhookView(APIView):
    """MercadoPago payment notifications. Public; verified by HMAC signature."""

    permission_classes = [AllowAny]
    authentication_classes = []

    @extend_schema(
        summary="MercadoPago webhook", request=None, responses={200: None, 400: None}
    )
    def post(self, request):
        raw = request.body
        try:
            body = json.loads(raw) if raw else {}
        except (ValueError, TypeError):
            body = {}

        data_id = request.query_params.get("data.id") or (
            body.get("data", {}) or {}
        ).get("id")

        if not verify_mercadopago_signature(
            x_signature=request.headers.get("x-signature"),
            x_request_id=request.headers.get("x-request-id"),
            data_id=data_id,
        ):
            logger.warning("payments.webhook.mercadopago.invalid_signature")
            return Response(
                {"error": "Firma inválida."}, status=status.HTTP_400_BAD_REQUEST
            )

        logger.info("payments.webhook.mercadopago.received data_id=%s", data_id)
        topic = (
            body.get("type") or body.get("topic") or request.query_params.get("type")
        )
        if topic == "payment" and data_id:
            try:
                process_mercadopago_webhook(payment_id=data_id)
            except Exception as exc:
                # Acknowledge anyway so MercadoPago doesn't hammer retries; the
                # client/cron reconciles on the next cycle.
                logger.error("payments.webhook.mercadopago.process_error error=%s", exc)

        return Response({"received": True}, status=status.HTTP_200_OK)


class StripeWebhookView(APIView):
    """Stripe events. Public; verified by the endpoint signing secret."""

    permission_classes = [AllowAny]
    authentication_classes = []

    @extend_schema(
        summary="Stripe webhook", request=None, responses={200: None, 400: None}
    )
    def post(self, request):
        event = verify_and_parse_stripe_event(
            payload=request.body,
            sig_header=request.headers.get("stripe-signature"),
        )
        if event is None:
            return Response(
                {"error": "Firma inválida."}, status=status.HTTP_400_BAD_REQUEST
            )

        event_type = event.get("type") if isinstance(event, dict) else event["type"]
        logger.info("payments.webhook.stripe.received event=%s", event_type)
        try:
            process_stripe_webhook(event=event)
        except Exception as exc:
            logger.error("payments.webhook.stripe.process_error error=%s", exc)

        return Response({"received": True}, status=status.HTTP_200_OK)


class SubscriptionView(APIView):
    @extend_schema(
        summary="Get current user's subscription",
        responses={200: SubscriptionResponseSerializer},
    )
    def get(self, request):
        subscription = get_subscription(request.user)
        # Roll the monthly counter over before reporting remaining quota.
        reset_scan_period_if_needed(subscription)
        return Response(
            {
                "data": SubscriptionSerializer(subscription).data,
                "message": "Suscripción obtenida.",
            }
        )
