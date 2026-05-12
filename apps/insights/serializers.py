from rest_framework import serializers

from .models import WATER_GOAL, WaterLog


class WaterLogSerializer(serializers.ModelSerializer):
    goal_reached = serializers.SerializerMethodField()
    percentage = serializers.SerializerMethodField()

    class Meta:
        model = WaterLog
        fields = ["date", "glasses", "goal_reached", "percentage"]
        read_only_fields = ["date", "goal_reached", "percentage"]

    def get_goal_reached(self, obj) -> bool:
        return obj.goal_reached

    def get_percentage(self, obj) -> int:
        return obj.percentage

    def validate_glasses(self, value):
        if value < 0 or value > WATER_GOAL:
            raise serializers.ValidationError(
                f"glasses must be between 0 and {WATER_GOAL}."
            )
        return value


# Response serializers — describe the JSON each endpoint actually returns
# so drf-spectacular can render exact shapes in /api/docs/. Wrapped in the
# project-wide {"data": …, "message": …} envelope.


class WeeklyDayInsightSerializer(serializers.Serializer):
    date = serializers.CharField(help_text="ISO date (YYYY-MM-DD).")
    kcal = serializers.IntegerField()
    protein_g = serializers.FloatField()
    carbs_g = serializers.FloatField()
    fiber_g = serializers.FloatField()
    skin_status = serializers.CharField(
        allow_null=True,
        required=False,
        help_text="Diabetic users only.",
    )
    glucose_mg_dl = serializers.FloatField(
        allow_null=True,
        required=False,
        help_text="Diabetic users only.",
    )


class WeeklyTotalsSerializer(serializers.Serializer):
    avg_kcal = serializers.IntegerField()
    avg_protein_g = serializers.FloatField()
    avg_carbs_g = serializers.FloatField()
    avg_fiber_g = serializers.FloatField()


class WeeklyAlertSerializer(serializers.Serializer):
    type = serializers.CharField(help_text="protein_low | fiber_low | skin_correlation")
    message = serializers.CharField()
    severity = serializers.CharField(help_text="warning | info")
    top_foods = serializers.ListField(
        child=serializers.CharField(),
        required=False,
        help_text="Only present on type=skin_correlation.",
    )


class WeeklyInsightsDataSerializer(serializers.Serializer):
    period = serializers.CharField(help_text='e.g. "2026-05-06 a 2026-05-12"')
    days = WeeklyDayInsightSerializer(many=True)
    summary = WeeklyTotalsSerializer()
    alerts = WeeklyAlertSerializer(many=True)


class WeeklyInsightsResponseSerializer(serializers.Serializer):
    data = WeeklyInsightsDataSerializer()
    message = serializers.CharField()


class StreakDataSerializer(serializers.Serializer):
    current_streak = serializers.IntegerField(min_value=0)
    last_entry_date = serializers.CharField(allow_null=True)
    message = serializers.CharField()


class StreakResponseSerializer(serializers.Serializer):
    data = StreakDataSerializer()
    message = serializers.CharField()


class GlycemicDaySerializer(serializers.Serializer):
    date = serializers.CharField()
    carbs_g = serializers.FloatField()
    estimated_gl = serializers.FloatField(help_text="(carbs_g * 60) / 100 — estimate")
    glucose_mg_dl = serializers.FloatField(allow_null=True)


class GlycemicTargetsSerializer(serializers.Serializer):
    daily_gl_low = serializers.CharField()
    daily_gl_medium = serializers.CharField()
    daily_gl_high = serializers.CharField()


class GlycemicDataSerializer(serializers.Serializer):
    period = serializers.CharField()
    days = GlycemicDaySerializer(many=True)
    weekly_avg_gl = serializers.FloatField()
    weekly_avg_glucose_mg_dl = serializers.FloatField(allow_null=True)
    targets = GlycemicTargetsSerializer()


class GlycemicResponseSerializer(serializers.Serializer):
    data = GlycemicDataSerializer()
    message = serializers.CharField()
