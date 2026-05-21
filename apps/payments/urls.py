from django.urls import path

from . import views

urlpatterns = [
    path(
        "checkout/mercadopago/",
        views.MercadoPagoCheckoutView.as_view(),
        name="payments-checkout-mercadopago",
    ),
    path(
        "checkout/stripe/",
        views.StripeCheckoutView.as_view(),
        name="payments-checkout-stripe",
    ),
    path(
        "webhook/mercadopago/",
        views.MercadoPagoWebhookView.as_view(),
        name="payments-webhook-mercadopago",
    ),
    path(
        "webhook/stripe/",
        views.StripeWebhookView.as_view(),
        name="payments-webhook-stripe",
    ),
    path(
        "subscription/",
        views.SubscriptionView.as_view(),
        name="payments-subscription",
    ),
]
