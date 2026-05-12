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


# Response serializers — wrapped in the project's {"data": …, "message": …}
# envelope so /api/docs/ shows exact shapes.


class RecipeRefSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    name = serializers.CharField()


class ShoppingIngredientItemSerializer(serializers.Serializer):
    name = serializers.CharField()
    quantity = serializers.FloatField(allow_null=True)
    unit = serializers.CharField(allow_blank=True)


class ShoppingListDataSerializer(serializers.Serializer):
    recipes_included = RecipeRefSerializer(many=True)
    ingredients = serializers.DictField(
        child=ShoppingIngredientItemSerializer(many=True),
        help_text=(
            "Keys are category slugs (produce, dairy, bakery, grains, meat, "
            "pantry, other). Each value is the list of merged ingredients."
        ),
    )


class ShoppingListResponseSerializer(serializers.Serializer):
    data = ShoppingListDataSerializer()
    message = serializers.CharField()


class FromFridgeMatchedRecipeSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    name = serializers.CharField()
    slug = serializers.CharField()
    requires_specialty_ingredients = serializers.BooleanField()
    matched_ingredients = serializers.ListField(child=serializers.CharField())


class FromFridgeDataSerializer(serializers.Serializer):
    recipes = FromFridgeMatchedRecipeSerializer(many=True)
    match_count = serializers.IntegerField(min_value=0)


class FromFridgeResponseSerializer(serializers.Serializer):
    data = FromFridgeDataSerializer()
    message = serializers.CharField()
