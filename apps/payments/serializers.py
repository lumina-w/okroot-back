from rest_framework import serializers

from . import services
from .constants import SCAN_QUOTA_PERIOD
from .models import Subscription


class SubscriptionSerializer(serializers.ModelSerializer):
    """Read-only view of a user's plan, for GET /api/payments/subscription/.

    Quota fields reflect the monthly free-tier allowance. ``scans_limit`` and
    ``scans_remaining`` are ``null`` for Pro (unlimited). The view applies the
    lazy monthly reset before serializing, so ``scans_used`` is current.
    """

    scans_limit = serializers.SerializerMethodField()
    scans_remaining = serializers.SerializerMethodField()
    period = serializers.SerializerMethodField()
    resets_at = serializers.SerializerMethodField()

    class Meta:
        model = Subscription
        fields = [
            "plan",
            "status",
            "current_period_end",
            "payment_method",
            "scans_used",
            "scans_limit",
            "scans_remaining",
            "period",
            "resets_at",
        ]
        read_only_fields = fields

    def get_scans_limit(self, obj):
        return services.monthly_scan_limit(obj)

    def get_scans_remaining(self, obj):
        return services.scans_remaining(obj)

    def get_period(self, obj):
        return SCAN_QUOTA_PERIOD

    def get_resets_at(self, obj):
        return services.scan_period_resets_at()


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
