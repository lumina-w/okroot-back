from decimal import Decimal

from drf_spectacular.utils import extend_schema_field
from rest_framework import serializers

from .models import Recipe, RecipeFavorite


class RecipeFavoriteSerializer(serializers.ModelSerializer):
    class Meta:
        model = RecipeFavorite
        fields = ["id", "recipe", "idempotency_key", "synced_at"]
        read_only_fields = fields


class RecipeFavoriteCreateSerializer(serializers.Serializer):
    idempotency_key = serializers.UUIDField(required=False, allow_null=True)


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
            "ingredients",
            "steps",
            "image_url",
            "requires_specialty_ingredients",
            "is_favorited",
        ]
        read_only_fields = fields

    @extend_schema_field(serializers.BooleanField())
    def get_is_favorited(self, obj: Recipe) -> bool:
        request = self.context.get("request")
        if request and request.user.is_authenticated:
            favorite_ids = self.context.get("favorite_recipe_ids")
            if favorite_ids is not None:
                return obj.id in favorite_ids
            return RecipeFavorite.objects.filter(user=request.user, recipe=obj).exists()
        return False


class RecipeFavoriteResponseSerializer(serializers.Serializer):
    data = RecipeFavoriteSerializer()
    message = serializers.CharField()


class RecipeShoppingListItemSerializer(serializers.Serializer):
    name = serializers.CharField()
    quantity = serializers.CharField(required=False, allow_blank=True)
    source = serializers.CharField(required=False, allow_blank=True)


class RecipeShoppingListDataSerializer(serializers.Serializer):
    ingredients = serializers.ListField(child=serializers.CharField())
    recipes_included = serializers.ListField(child=serializers.DictField())


class RecipeShoppingListResponseSerializer(serializers.Serializer):
    data = RecipeShoppingListDataSerializer()
    message = serializers.CharField()


class RecipeFilterSerializer(serializers.Serializer):
    meal_type = serializers.ChoiceField(
        choices=[choice[0] for choice in Recipe.MEAL_TYPES],
        required=False,
    )
    min_protein = serializers.DecimalField(
        max_digits=6,
        decimal_places=1,
        min_value=Decimal("0"),
        required=False,
    )
    max_prep = serializers.IntegerField(min_value=1, required=False)
    difficulty = serializers.ChoiceField(
        choices=[choice[0] for choice in Recipe.DIFFICULTY],
        required=False,
    )
    bajo_ig = serializers.BooleanField(required=False)
    favorites = serializers.BooleanField(required=False)
    local_only = serializers.BooleanField(required=False)
