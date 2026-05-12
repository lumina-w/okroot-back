from django.test import TestCase
from rest_framework import status
from rest_framework.test import APITestCase

from apps.recipes.models import Recipe, RecipeIngredient
from apps.recipes.services import find_recipes_from_fridge
from apps.users.models import User


def _make_recipe(name, slug, ingredients, **flags):
    recipe = Recipe.objects.create(name=name, slug=slug, **flags)
    for ing_name in ingredients:
        RecipeIngredient.objects.create(recipe=recipe, name=ing_name)
    return recipe


class FindRecipesFromFridgeServiceTest(TestCase):
    def test_returns_empty_when_fridge_empty(self):
        _make_recipe("Pasta", "pasta", ["tomato", "pasta"])
        self.assertEqual(find_recipes_from_fridge([]), [])

    def test_matches_when_all_ingredients_present(self):
        _make_recipe("Tomato Pasta", "tomato-pasta", ["tomato", "pasta"])
        result = find_recipes_from_fridge(["tomato", "pasta", "salt"])
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["name"], "Tomato Pasta")

    def test_skips_when_one_ingredient_missing(self):
        _make_recipe("Tomato Pasta", "tomato-pasta", ["tomato", "pasta", "basil"])
        result = find_recipes_from_fridge(["tomato", "pasta"])
        self.assertEqual(result, [])

    def test_case_insensitive_substring(self):
        _make_recipe("Salad", "salad", ["tomato", "lettuce"])
        result = find_recipes_from_fridge(
            ["Cherry TOMATOES", "Romaine Lettuce", "Olive Oil"]
        )
        self.assertEqual(len(result), 1)

    def test_skips_recipes_without_ingredients(self):
        Recipe.objects.create(name="Mystery", slug="mystery")
        result = find_recipes_from_fridge(["anything"])
        self.assertEqual(result, [])

    def test_local_only_excludes_specialty(self):
        _make_recipe("Local Stew", "local-stew", ["potato"])
        _make_recipe(
            "Truffle Risotto",
            "truffle-risotto",
            ["truffle", "rice"],
            requires_specialty_ingredients=True,
        )
        all_matches = find_recipes_from_fridge(["potato", "truffle", "rice"])
        self.assertEqual(len(all_matches), 2)
        local_only = find_recipes_from_fridge(
            ["potato", "truffle", "rice"], local_only=True
        )
        self.assertEqual(len(local_only), 1)
        self.assertEqual(local_only[0]["name"], "Local Stew")


class RecipesFromFridgeViewTest(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email="fridge@example.com", name="F", password="testpass123"
        )
        self.client.force_authenticate(user=self.user)
        _make_recipe("Pasta", "pasta", ["tomato", "pasta"])
        _make_recipe(
            "Truffle Bowl",
            "truffle",
            ["truffle"],
            requires_specialty_ingredients=True,
        )

    def test_unauthenticated(self):
        self.client.force_authenticate(user=None)
        response = self.client.post(
            "/api/recipes/from-fridge/",
            {"ingredients": ["tomato"]},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_empty_ingredients_returns_400(self):
        response = self.client.post(
            "/api/recipes/from-fridge/",
            {"ingredients": []},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_missing_ingredients_key_returns_400(self):
        response = self.client.post(
            "/api/recipes/from-fridge/", {}, format="json"
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_match_count_and_names(self):
        response = self.client.post(
            "/api/recipes/from-fridge/",
            {"ingredients": ["tomato", "pasta", "salt"]},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        data = response.data["data"]
        self.assertEqual(data["match_count"], 1)
        self.assertEqual(data["recipes"][0]["name"], "Pasta")

    def test_prefer_local_applies_silently(self):
        self.user.prefer_local_ingredients = True
        self.user.save()
        response = self.client.post(
            "/api/recipes/from-fridge/",
            {"ingredients": ["truffle"]},
            format="json",
        )
        # Truffle Bowl is specialty → excluded silently.
        self.assertEqual(response.data["data"]["match_count"], 0)

    def test_local_only_false_overrides_preference(self):
        self.user.prefer_local_ingredients = True
        self.user.save()
        response = self.client.post(
            "/api/recipes/from-fridge/?local_only=false",
            {"ingredients": ["truffle"]},
            format="json",
        )
        self.assertEqual(response.data["data"]["match_count"], 1)
