from decimal import Decimal

from django.utils import timezone
from rest_framework import serializers

from apps.recipes.models import Recipe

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
            "estimated_calories",
            "protein_g",
            "carbs_g",
            "fat_g",
            "fiber_g",
            "recipe",
            "notes",
        ]
        read_only_fields = fields


class MealEntryWriteSerializer(serializers.ModelSerializer):
    date = serializers.DateField(required=False)
    recipe = serializers.PrimaryKeyRelatedField(
        queryset=Recipe.objects.all(),
        allow_null=True,
        required=False,
    )

    class Meta:
        model = MealEntry
        fields = [
            "date",
            "meal_type",
            "food_name",
            "estimated_calories",
            "protein_g",
            "carbs_g",
            "fat_g",
            "fiber_g",
            "recipe",
            "notes",
        ]
        extra_kwargs = {
            "meal_type": {"required": False},
            "food_name": {"required": False},
            "estimated_calories": {"required": False, "allow_null": True, "min_value": 0},
            "protein_g": {"required": False, "allow_null": True, "min_value": Decimal("0.0")},
            "carbs_g": {"required": False, "allow_null": True, "min_value": Decimal("0.0")},
            "fat_g": {"required": False, "allow_null": True, "min_value": Decimal("0.0")},
            "fiber_g": {"required": False, "allow_null": True, "min_value": Decimal("0.0")},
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
    total_calories = serializers.SerializerMethodField()
    total_protein = serializers.SerializerMethodField()
    total_carbs = serializers.SerializerMethodField()
    total_fat = serializers.SerializerMethodField()
    total_fiber = serializers.SerializerMethodField()

    class Meta:
        model = DayLog
        fields = [
            "id",
            "date",
            "entries",
            "total_calories",
            "total_protein",
            "total_carbs",
            "total_fat",
            "total_fiber",
        ]
        read_only_fields = fields

    def get_total_calories(self, obj):
        return obj.total_calories

    def get_total_protein(self, obj):
        return obj.total_protein

    def get_total_carbs(self, obj):
        return obj.total_carbs

    def get_total_fat(self, obj):
        return obj.total_fat

    def get_total_fiber(self, obj):
        return obj.total_fiber


class WeekDaySerializer(serializers.Serializer):
    date = serializers.DateField()
    total_calories = serializers.IntegerField()
    total_protein = serializers.DecimalField(max_digits=8, decimal_places=1)
    total_carbs = serializers.DecimalField(max_digits=8, decimal_places=1)
    total_fat = serializers.DecimalField(max_digits=8, decimal_places=1)
    total_fiber = serializers.DecimalField(max_digits=8, decimal_places=1)
    entries_count = serializers.IntegerField()


class WeekSummarySerializer(serializers.Serializer):
    days = WeekDaySerializer(many=True)


class DateQuerySerializer(serializers.Serializer):
    date = serializers.DateField(required=False)


def get_requested_date(request):
    serializer = DateQuerySerializer(data=request.query_params)
    serializer.is_valid(raise_exception=True)
    return serializer.validated_data.get("date", timezone.localdate())
