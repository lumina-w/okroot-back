from rest_framework import serializers

from .models import Subscription


class SubscriptionSerializer(serializers.ModelSerializer):
    """Read-only view of a user's plan, for GET /api/payments/subscription/."""

    class Meta:
        model = Subscription
        fields = ["plan", "status", "current_period_end", "payment_method"]
        read_only_fields = fields


class CheckoutRequestSerializer(serializers.Serializer):
    """Body for both checkout endpoints. Only the Pro plan is purchasable."""

    plan = serializers.ChoiceField(choices=[Subscription.PLAN_PRO])


class CheckoutResponseSerializer(serializers.Serializer):
    checkout_url = serializers.URLField()


class SubscriptionResponseSerializer(serializers.Serializer):
    data = SubscriptionSerializer()
    message = serializers.CharField()


class PaymentErrorResponseSerializer(serializers.Serializer):
    error = serializers.CharField()
    detail = serializers.JSONField()
