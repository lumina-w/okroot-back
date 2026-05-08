from decimal import Decimal

from django.db import IntegrityError
from django.test import TestCase
from rest_framework import status
from rest_framework.test import APITestCase

from apps.recipes.models import Recipe, RecipeFavorite
from apps.users.models import User

LIST_URL = "/api/recipes/"
DETAIL_URL = "/api/recipes/{}/"
FAVORITE_URL = "/api/recipes/{}/favorite/"


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def make_user(email, **kwargs):
    return User.objects.create_user(
        email=email,
        name=kwargs.pop("name", "Test User"),
        password="testpass123",
        **kwargs,
    )


def make_recipe(**overrides):
    index = Recipe.objects.count() + 1
    base = {
        "name": f"Receta {index}",
        "description": "Receta de prueba.",
        "meal_type": Recipe.MEAL_LUNCH,
        "prep_time_min": 20,
        "difficulty": Recipe.DIFFICULTY_EASY,
        "calories": 500,
        "protein_g": "40.0",
        "carbs_g": "45.0",
        "fat_g": "15.0",
        "fiber_g": "8.0",
        "is_sin_tacc": True,
        "is_sin_lactosa": True,
        "is_sin_azucar": True,
        "is_bajo_ig": True,
        "ingredients": ["pollo", "arroz", "espinacas"],
        "steps": ["Cocinar arroz.", "Cocinar pollo.", "Servir."],
        "is_published": True,
    }
    base.update(overrides)
    if base.get("is_sin_tacc", True) is False or base.get("is_sin_lactosa", True) is False or base.get("is_sin_azucar", True) is False:
        # Bypass full_clean for recipes that would fail business rule validation
        obj = Recipe(**base)
        Recipe.objects.bulk_create([obj])
        return Recipe.objects.get(name=base["name"])
    return Recipe.objects.create(**base)


# ---------------------------------------------------------------------------
# Model tests
# ---------------------------------------------------------------------------

class RecipeModelTests(TestCase):
    def test_recipe_creation_with_all_fields(self):
        recipe = make_recipe(name="Pollo con Quinua")
        self.assertEqual(recipe.name, "Pollo con Quinua")
        self.assertEqual(recipe.meal_type, Recipe.MEAL_LUNCH)
        self.assertTrue(recipe.is_published)
        self.assertIsNone(recipe.image_url)

    def test_recipe_favorite_unique_together(self):
        user = make_user("model@test.com")
        recipe = make_recipe()
        RecipeFavorite.objects.create(user=user, recipe=recipe)
        with self.assertRaises(IntegrityError):
            RecipeFavorite.objects.create(user=user, recipe=recipe)

    def test_str_includes_meal_type(self):
        recipe = make_recipe(name="Salmón")
        self.assertIn("Salmón", str(recipe))
        self.assertIn(recipe.meal_type, str(recipe))


# ---------------------------------------------------------------------------
# List endpoint tests
# ---------------------------------------------------------------------------

class RecipeListTests(APITestCase):
    def setUp(self):
        self.user = make_user("list@test.com")

    def test_unauthenticated_returns_401(self):
        response = self.client.get(LIST_URL)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_only_published_recipes_returned(self):
        make_recipe(name="Publicada")
        make_recipe(name="Borrador", is_published=False)
        self.client.force_authenticate(user=self.user)
        response = self.client.get(LIST_URL)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        names = [r["name"] for r in response.data["results"]]
        self.assertIn("Publicada", names)
        self.assertNotIn("Borrador", names)

    def test_celiac_user_never_sees_gluten_recipes(self):
        self.user.is_celiaca = True
        self.user.save()
        make_recipe(name="Sin TACC")
        gluten = Recipe(
            name="Con Gluten", description="test", meal_type="lunch", prep_time_min=20,
            difficulty="easy", calories=500, protein_g="40.0", carbs_g="45.0",
            fat_g="15.0", fiber_g="8.0", is_sin_tacc=False, is_sin_lactosa=True,
            is_sin_azucar=True, is_bajo_ig=True,
            ingredients=["trigo"], steps=["Cocinar."], is_published=True,
        )
        Recipe.objects.bulk_create([gluten])
        self.client.force_authenticate(user=self.user)
        response = self.client.get(LIST_URL)
        names = [r["name"] for r in response.data["results"]]
        self.assertNotIn("Con Gluten", names)
        self.assertIn("Sin TACC", names)

    def test_meal_type_filter(self):
        make_recipe(name="Desayuno", meal_type="breakfast", protein_g="22.0", fiber_g="3.0", calories=350)
        make_recipe(name="Almuerzo", meal_type="lunch")
        self.client.force_authenticate(user=self.user)
        response = self.client.get(LIST_URL, {"meal_type": "breakfast"})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        names = [r["name"] for r in response.data["results"]]
        self.assertIn("Desayuno", names)
        self.assertNotIn("Almuerzo", names)

    def test_min_protein_filter(self):
        make_recipe(name="Alta Proteína", protein_g="45.0")
        make_recipe(name="Baja Proteína", protein_g="20.0", meal_type="breakfast", fiber_g="3.0", calories=350)
        self.client.force_authenticate(user=self.user)
        response = self.client.get(LIST_URL, {"min_protein": "40"})
        names = [r["name"] for r in response.data["results"]]
        self.assertIn("Alta Proteína", names)
        self.assertNotIn("Baja Proteína", names)

    def test_max_prep_filter(self):
        make_recipe(name="Rápida", prep_time_min=15)
        make_recipe(name="Lenta", prep_time_min=60)
        self.client.force_authenticate(user=self.user)
        response = self.client.get(LIST_URL, {"max_prep": "20"})
        names = [r["name"] for r in response.data["results"]]
        self.assertIn("Rápida", names)
        self.assertNotIn("Lenta", names)

    def test_difficulty_filter(self):
        make_recipe(name="Fácil", difficulty="easy")
        make_recipe(name="Media", difficulty="medium")
        self.client.force_authenticate(user=self.user)
        response = self.client.get(LIST_URL, {"difficulty": "easy"})
        names = [r["name"] for r in response.data["results"]]
        self.assertIn("Fácil", names)
        self.assertNotIn("Media", names)

    def test_favorites_filter(self):
        fav = make_recipe(name="Favorita")
        make_recipe(name="No Favorita")
        RecipeFavorite.objects.create(user=self.user, recipe=fav)
        self.client.force_authenticate(user=self.user)
        response = self.client.get(LIST_URL, {"favorites": "true"})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        names = [r["name"] for r in response.data["results"]]
        self.assertIn("Favorita", names)
        self.assertNotIn("No Favorita", names)
        self.assertTrue(response.data["results"][0]["is_favorited"])

    def test_invalid_filter_returns_400(self):
        self.client.force_authenticate(user=self.user)
        response = self.client.get(LIST_URL, {"meal_type": "brunch"})
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)


# ---------------------------------------------------------------------------
# Detail endpoint tests
# ---------------------------------------------------------------------------

class RecipeDetailTests(APITestCase):
    def setUp(self):
        self.user = make_user("detail@test.com")
        self.recipe = make_recipe(name="Pollo al horno")

    def test_detail_returns_is_favorited_false(self):
        self.client.force_authenticate(user=self.user)
        response = self.client.get(DETAIL_URL.format(self.recipe.pk))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertFalse(response.data["data"]["is_favorited"])
        self.assertIn("ingredients", response.data["data"])

    def test_detail_returns_is_favorited_true(self):
        RecipeFavorite.objects.create(user=self.user, recipe=self.recipe)
        self.client.force_authenticate(user=self.user)
        response = self.client.get(DETAIL_URL.format(self.recipe.pk))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data["data"]["is_favorited"])

    def test_unpublished_recipe_returns_404(self):
        self.recipe.is_published = False
        self.recipe.save()
        self.client.force_authenticate(user=self.user)
        response = self.client.get(DETAIL_URL.format(self.recipe.pk))
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)


# ---------------------------------------------------------------------------
# Favorite endpoint tests
# ---------------------------------------------------------------------------

class RecipeFavoriteTests(APITestCase):
    def setUp(self):
        self.user = make_user("fav@test.com")
        self.recipe = make_recipe(name="Receta Favorita")

    def test_post_favorite_returns_201(self):
        self.client.force_authenticate(user=self.user)
        response = self.client.post(FAVORITE_URL.format(self.recipe.pk))
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(RecipeFavorite.objects.count(), 1)

    def test_post_existing_favorite_returns_200(self):
        RecipeFavorite.objects.create(user=self.user, recipe=self.recipe)
        self.client.force_authenticate(user=self.user)
        response = self.client.post(FAVORITE_URL.format(self.recipe.pk))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(RecipeFavorite.objects.count(), 1)

    def test_delete_favorite_returns_204(self):
        RecipeFavorite.objects.create(user=self.user, recipe=self.recipe)
        self.client.force_authenticate(user=self.user)
        response = self.client.delete(FAVORITE_URL.format(self.recipe.pk))
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(RecipeFavorite.objects.count(), 0)

    def test_delete_nonexistent_favorite_returns_404(self):
        self.client.force_authenticate(user=self.user)
        response = self.client.delete(FAVORITE_URL.format(self.recipe.pk))
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_favorites_filter_shows_added_recipe(self):
        self.client.force_authenticate(user=self.user)
        self.client.post(FAVORITE_URL.format(self.recipe.pk))
        response = self.client.get(LIST_URL, {"favorites": "true"})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        ids = [r["id"] for r in response.data["results"]]
        self.assertIn(self.recipe.pk, ids)
