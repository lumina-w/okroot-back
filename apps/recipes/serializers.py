from decimal import Decimal

from rest_framework import serializers

from .models import Recipe, RecipeFavorite


class RecipeSerializer(serializers.ModelSerializer):
    is_favorited = serializers.SerializerMethodField()

    class Meta:
        model = Recipe
        fields = [
            "id",
            "name",
            "description",
            "meal_type",
            "prep_time_min",
            "difficulty",
            "calories",
            "protein_g",
            "carbs_g",
            "fat_g",
            "fiber_g",
            "is_sin_tacc",
            "is_sin_lactosa",
            "is_sin_azucar",
            "is_bajo_ig",
            "image_url",
            "is_favorited",
        ]
        read_only_fields = fields

    def get_is_favorited(self, obj):
        favorite_ids = self.context.get("favorite_recipe_ids", set())
        return obj.id in favorite_ids


class RecipeDetailSerializer(RecipeSerializer):
    class Meta(RecipeSerializer.Meta):
        fields = RecipeSerializer.Meta.fields + [
            "ingredients",
            "steps",
        ]


class RecipeFavoriteSerializer(serializers.ModelSerializer):
    class Meta:
        model = RecipeFavorite
        fields = ["id", "recipe", "created_at"]
        read_only_fields = fields


class RecipeFilterSerializer(serializers.Serializer):
    meal_type = serializers.ChoiceField(
        choices=[choice[0] for choice in Recipe.MEAL_TYPE_CHOICES],
        required=False,
    )
    min_protein = serializers.DecimalField(
        max_digits=6,
        decimal_places=2,
        min_value=Decimal("0.00"),
        required=False,
    )
    max_prep = serializers.IntegerField(min_value=1, required=False)
    difficulty = serializers.ChoiceField(
        choices=[choice[0] for choice in Recipe.DIFFICULTY_CHOICES],
        required=False,
    )
    bajo_ig = serializers.BooleanField(required=False)
    favorites = serializers.BooleanField(required=False)
