from rest_framework import serializers

from .models import ScanEntry


class ScanEntrySerializer(serializers.ModelSerializer):
    image = serializers.ImageField(read_only=True)
    image_url = serializers.SerializerMethodField()

    class Meta:
        model = ScanEntry
        fields = [
            "id",
            "image",
            "image_url",
            "product_name",
            "brand",
            "serving_size",
            "kcal",
            "protein_g",
            "carbs_g",
            "fat_g",
            "fiber_g",
            "sugar_g",
            "ingredients",
            "contains_gluten",
            "contains_lactose",
            "risk_level",
            "cross_contamination_warning",
            "triggered_conditions",
            "hidden_ingredients",
            "created_at",
        ]
        read_only_fields = fields

    def get_image_url(self, obj) -> str | None:
        try:
            return obj.image.url
        except (ValueError, AttributeError):
            return None


class ScanCreateSerializer(serializers.Serializer):
    image = serializers.ImageField()
