from rest_framework import serializers

from apps.scanner.models import ScanEntry

from .models import DailyHealthLog, MealEntry

COPYABLE_FROM_SCAN = ("kcal", "protein_g", "carbs_g", "fat_g", "fiber_g", "sugar_g")


class MealEntrySerializer(serializers.ModelSerializer):
    class Meta:
        model = MealEntry
        fields = [
            "id",
            "name",
            "meal_type",
            "date",
            "kcal",
            "protein_g",
            "carbs_g",
            "fat_g",
            "fiber_g",
            "sugar_g",
            "scan_entry",
            "created_at",
        ]
        read_only_fields = ["id", "created_at"]


class MealEntryCreateSerializer(serializers.ModelSerializer):
    scan_entry = serializers.PrimaryKeyRelatedField(
        queryset=ScanEntry.objects.all(),
        required=False,
        allow_null=True,
    )
    name = serializers.CharField(max_length=200, required=False, allow_blank=True)

    class Meta:
        model = MealEntry
        fields = [
            "name",
            "meal_type",
            "date",
            "kcal",
            "protein_g",
            "carbs_g",
            "fat_g",
            "fiber_g",
            "sugar_g",
            "scan_entry",
        ]

    def validate(self, attrs):
        if not attrs.get("name") and not attrs.get("scan_entry"):
            raise serializers.ValidationError(
                {"name": "This field is required when no scan_entry is provided."}
            )
        return attrs

    def validate_scan_entry(self, value):
        if value is None:
            return value
        request = self.context.get("request")
        if request and value.user_id != request.user.id:
            raise serializers.ValidationError(
                "Scan entry does not belong to current user."
            )
        return value

    def create(self, validated_data):
        scan = validated_data.get("scan_entry")
        if scan is not None:
            for field in COPYABLE_FROM_SCAN:
                if validated_data.get(field) is None:
                    scan_value = getattr(scan, field)
                    if scan_value is not None:
                        validated_data[field] = scan_value
            if not validated_data.get("name"):
                validated_data["name"] = scan.product_name or f"Scan #{scan.pk}"
        return super().create(validated_data)


class MealEntryUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = MealEntry
        fields = [
            "name",
            "meal_type",
            "date",
            "kcal",
            "protein_g",
            "carbs_g",
            "fat_g",
            "fiber_g",
            "sugar_g",
        ]


class DailySummarySerializer(serializers.Serializer):
    date = serializers.DateField()
    totals = serializers.DictField()
    daily_calorie_target = serializers.IntegerField(allow_null=True)
    by_meal_type = serializers.DictField()


class WeeklySummarySerializer(serializers.Serializer):
    start_date = serializers.DateField()
    end_date = serializers.DateField()
    totals = serializers.DictField()
    daily_calorie_target = serializers.IntegerField(allow_null=True)
    days = serializers.ListField(child=serializers.DictField())


class DailyHealthLogSerializer(serializers.ModelSerializer):
    class Meta:
        model = DailyHealthLog
        fields = [
            "id",
            "user",
            "date",
            "skin_status",
            "glucose_mg_dl",
            "energy_level",
            "notes",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "user", "created_at", "updated_at"]

    def validate_energy_level(self, value):
        if value is not None and not (1 <= value <= 5):
            raise serializers.ValidationError("Must be between 1 and 5.")
        return value
