from rest_framework import serializers

from .models import Recipe


class RecipeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Recipe
        fields = [
            "id",
            "name",
            "slug",
            "instructions",
            "requires_specialty_ingredients",
            "created_at",
        ]
        read_only_fields = fields


class FromFridgeRequestSerializer(serializers.Serializer):
    ingredients = serializers.ListField(
        child=serializers.CharField(max_length=100, allow_blank=False),
        min_length=1,
        max_length=50,
        help_text="List of ingredients available in the user's fridge/pantry.",
    )
