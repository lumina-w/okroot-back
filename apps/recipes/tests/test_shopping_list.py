from django.test import TestCase
from rest_framework import status
from rest_framework.test import APITestCase

from apps.recipes.models import Recipe, RecipeFavorite, RecipeIngredient
from apps.recipes.services import get_shopping_list
from apps.users.models import User


class GetShoppingListTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email="shop@example.com",
            name="Shop",
            password="testpass123",
        )

    def test_empty_when_no_favorites(self):
        result = get_shopping_list(self.user)
        self.assertEqual(result, {"recipes_included": [], "ingredients": {}})

    def test_aggregates_and_dedupes_by_name_unit(self):
        pasta = Recipe.objects.create(name="Pasta", slug="pasta")
        salad = Recipe.objects.create(name="Salad", slug="salad")
        RecipeFavorite.objects.create(user=self.user, recipe=pasta)
        RecipeFavorite.objects.create(user=self.user, recipe=salad)

        # Same name + same unit → quantities should sum.
        RecipeIngredient.objects.create(
            recipe=pasta, name="Tomato", quantity=2, unit="units", category="produce"
        )
        RecipeIngredient.objects.create(
            recipe=salad, name="Tomato", quantity=3, unit="units", category="produce"
        )
        # Different unit → stays separate.
        RecipeIngredient.objects.create(
            recipe=pasta, name="Olive Oil", quantity=50, unit="ml", category="pantry"
        )
        RecipeIngredient.objects.create(
            recipe=salad, name="Olive Oil", quantity=2, unit="tbsp", category="pantry"
        )
        # Different category, no duplicates.
        RecipeIngredient.objects.create(
            recipe=pasta, name="Pasta", quantity=200, unit="g", category="grains"
        )

        result = get_shopping_list(self.user)
        self.assertEqual(len(result["recipes_included"]), 2)
        produce = result["ingredients"]["produce"]
        self.assertEqual(len(produce), 1)
        self.assertEqual(produce[0]["name"], "Tomato")
        self.assertEqual(produce[0]["quantity"], 5)
        pantry = result["ingredients"]["pantry"]
        self.assertEqual(len(pantry), 2)
        units = {p["unit"] for p in pantry}
        self.assertEqual(units, {"ml", "tbsp"})
        self.assertIn("grains", result["ingredients"])

    def test_only_includes_own_favorites(self):
        other = User.objects.create_user(
            email="other@example.com",
            name="Other",
            password="testpass123",
        )
        recipe = Recipe.objects.create(name="Theirs", slug="theirs")
        RecipeFavorite.objects.create(user=other, recipe=recipe)
        RecipeIngredient.objects.create(recipe=recipe, name="Secret", quantity=1)

        result = get_shopping_list(self.user)
        self.assertEqual(result["recipes_included"], [])
        self.assertEqual(result["ingredients"], {})

    def test_ingredients_sorted_alphabetically_within_category(self):
        recipe = Recipe.objects.create(name="Mix", slug="mix")
        RecipeFavorite.objects.create(user=self.user, recipe=recipe)
        for name in ("Zucchini", "Apple", "Mango", "Banana"):
            RecipeIngredient.objects.create(
                recipe=recipe,
                name=name,
                quantity=1,
                unit="units",
                category="produce",
            )
        result = get_shopping_list(self.user)
        produce_names = [i["name"] for i in result["ingredients"]["produce"]]
        self.assertEqual(produce_names, ["Apple", "Banana", "Mango", "Zucchini"])


class ShoppingListViewTest(APITestCase):
    """GET /api/recipes/shopping-list/ — view-layer tests."""

    def setUp(self):
        self.user = User.objects.create_user(
            email="sl@example.com",
            name="SL",
            password="testpass123",
        )
        self.client.force_authenticate(user=self.user)

    def test_empty(self):
        response = self.client.get("/api/recipes/shopping-list/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["data"]["recipes_included"], [])
        self.assertEqual(response.data["data"]["ingredients"], {})

    def test_with_two_favorites_dedupes_ingredients(self):
        pasta = Recipe.objects.create(name="Pasta", slug="pasta")
        salad = Recipe.objects.create(name="Salad", slug="salad")
        RecipeFavorite.objects.create(user=self.user, recipe=pasta)
        RecipeFavorite.objects.create(user=self.user, recipe=salad)
        RecipeIngredient.objects.create(
            recipe=pasta, name="Tomato", quantity=2, unit="units", category="produce"
        )
        RecipeIngredient.objects.create(
            recipe=salad, name="Tomato", quantity=3, unit="units", category="produce"
        )
        RecipeIngredient.objects.create(
            recipe=pasta, name="Pasta", quantity=200, unit="g", category="grains"
        )

        response = self.client.get("/api/recipes/shopping-list/")
        data = response.data["data"]
        self.assertEqual(len(data["recipes_included"]), 2)
        self.assertEqual(len(data["ingredients"]["produce"]), 1)
        self.assertEqual(data["ingredients"]["produce"][0]["quantity"], 5)
        self.assertIn("grains", data["ingredients"])

    def test_unauthenticated(self):
        self.client.force_authenticate(user=None)
        response = self.client.get("/api/recipes/shopping-list/")
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
