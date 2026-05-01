from rest_framework import serializers

from .models import ScanEntry


class ScanEntrySerializer(serializers.ModelSerializer):
    class Meta:
        model = ScanEntry
        fields = [
            "id",
            "product_name",
            "verdict",
            "analysis_text",
            "thumbnail_url",
            "created_at",
        ]
        read_only_fields = fields


class ScanEntryCreateSerializer(serializers.Serializer):
    image_base64 = serializers.CharField(write_only=True, trim_whitespace=False)

    def validate_image_base64(self, value):
        if not value.strip():
            raise serializers.ValidationError("Image data is required.")
        return value
