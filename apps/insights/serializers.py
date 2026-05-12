from rest_framework import serializers

from .models import WaterLog


class WaterLogSerializer(serializers.ModelSerializer):
    goal_reached = serializers.SerializerMethodField()
    percentage = serializers.SerializerMethodField()

    class Meta:
        model = WaterLog
        fields = ["id", "date", "glasses", "goal_reached", "percentage"]
        read_only_fields = ["id", "date"]

    def get_goal_reached(self, obj):
        return obj.goal_reached

    def get_percentage(self, obj):
        return obj.percentage

    def validate_glasses(self, value):
        if value > 8:
            raise serializers.ValidationError("El máximo permitido es 8 vasos por día.")
        return value


class WeeklySummarySerializer(serializers.Serializer):
    date_from = serializers.DateField(read_only=True)
    date_to = serializers.DateField(read_only=True)
    avg_calories = serializers.FloatField(read_only=True)
    avg_protein = serializers.FloatField(read_only=True)
    avg_carbs = serializers.FloatField(read_only=True)
    avg_fat = serializers.FloatField(read_only=True)
    avg_fiber = serializers.FloatField(read_only=True)
    days_on_target_calories = serializers.IntegerField(read_only=True)
    days_on_target_protein = serializers.IntegerField(read_only=True)
    days_logged = serializers.IntegerField(read_only=True)
    current_streak = serializers.IntegerField(read_only=True)
    alerts = serializers.ListField(child=serializers.CharField(), read_only=True)


class GlycemicDaySerializer(serializers.Serializer):
    date = serializers.DateField(read_only=True)
    estimated_gl = serializers.FloatField(read_only=True)
    classification = serializers.ChoiceField(
        choices=["low", "medium", "high"], read_only=True
    )
    total_carbs_g = serializers.FloatField(read_only=True)
    has_recipe_data = serializers.BooleanField(read_only=True)
