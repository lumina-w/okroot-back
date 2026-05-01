from decimal import Decimal

from django.utils import timezone
from rest_framework import serializers

from .models import DayLog, MealEntry


class MealEntrySerializer(serializers.ModelSerializer):
    date = serializers.DateField(source="day_log.date", read_only=True)

    class Meta:
        model = MealEntry
        fields = [
            "id",
            "date",
            "meal_type",
            "food_name",
            "calories",
            "protein",
            "carbs",
            "fat",
            "fiber",
            "notes",
            "created_at",
        ]
        read_only_fields = fields


class MealEntryWriteSerializer(serializers.ModelSerializer):
    date = serializers.DateField(required=False)

    class Meta:
        model = MealEntry
        fields = [
            "date",
            "meal_type",
            "food_name",
            "calories",
            "protein",
            "carbs",
            "fat",
            "fiber",
            "notes",
        ]
        extra_kwargs = {
            "meal_type": {"required": False},
            "food_name": {"required": False},
            "calories": {"required": False, "allow_null": True, "min_value": 0},
            "protein": {
                "required": False,
                "allow_null": True,
                "min_value": Decimal("0.00"),
            },
            "carbs": {
                "required": False,
                "allow_null": True,
                "min_value": Decimal("0.00"),
            },
            "fat": {
                "required": False,
                "allow_null": True,
                "min_value": Decimal("0.00"),
            },
            "fiber": {
                "required": False,
                "allow_null": True,
                "min_value": Decimal("0.00"),
            },
            "notes": {"required": False, "allow_blank": True},
        }

    def validate_food_name(self, value):
        value = value.strip()
        if not value:
            raise serializers.ValidationError("Food name is required.")
        return value

    def validate_notes(self, value):
        return value.strip()

    def validate(self, attrs):
        if self.instance is None:
            missing_fields = [
                field for field in ["meal_type", "food_name"] if field not in attrs
            ]
            if missing_fields:
                raise serializers.ValidationError(
                    {field: "This field is required." for field in missing_fields}
                )
        return attrs

    def update(self, instance, validated_data):
        date = validated_data.pop("date", None)
        if date is not None:
            day_log, _ = DayLog.objects.get_or_create(
                user=instance.day_log.user,
                date=date,
            )
            instance.day_log = day_log

        for field, value in validated_data.items():
            setattr(instance, field, value)

        instance.save()
        return instance


class DayLogSerializer(serializers.ModelSerializer):
    entries = MealEntrySerializer(many=True, read_only=True)

    class Meta:
        model = DayLog
        fields = ["id", "date", "entries"]
        read_only_fields = fields


class EmptyDayLogSerializer(serializers.Serializer):
    date = serializers.DateField()
    entries = serializers.ListField(child=serializers.DictField())


class WeekDaySerializer(serializers.Serializer):
    date = serializers.DateField()
    calories = serializers.IntegerField()
    protein = serializers.DecimalField(max_digits=8, decimal_places=2)
    carbs = serializers.DecimalField(max_digits=8, decimal_places=2)
    fat = serializers.DecimalField(max_digits=8, decimal_places=2)
    fiber = serializers.DecimalField(max_digits=8, decimal_places=2)
    entries_count = serializers.IntegerField()


class WeekSummarySerializer(serializers.Serializer):
    days = WeekDaySerializer(many=True)


class DateQuerySerializer(serializers.Serializer):
    date = serializers.DateField(required=False)


def get_requested_date(request):
    serializer = DateQuerySerializer(data=request.query_params)
    serializer.is_valid(raise_exception=True)
    return serializer.validated_data.get("date", timezone.localdate())
