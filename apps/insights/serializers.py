from rest_framework import serializers

from .models import WATER_GOAL, WaterLog


class WaterLogSerializer(serializers.ModelSerializer):
    goal_reached = serializers.SerializerMethodField()
    percentage = serializers.SerializerMethodField()

    class Meta:
        model = WaterLog
        fields = ["date", "glasses", "goal_reached", "percentage"]
        read_only_fields = ["date", "goal_reached", "percentage"]

    def get_goal_reached(self, obj):
        return obj.goal_reached

    def get_percentage(self, obj):
        return obj.percentage

    def validate_glasses(self, value):
        if value < 0 or value > WATER_GOAL:
            raise serializers.ValidationError(
                f"glasses must be between 0 and {WATER_GOAL}."
            )
        return value
