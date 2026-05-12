from django.db import IntegrityError
from django.test import TestCase

from apps.recipes.models import Recipe, RecipeFavorite, RecipeIngredient
from apps.users.models import User


class RecipeModelTest(TestCase):
    def test_create_and_str(self):
        recipe = Recipe.objects.create(name="Quinoa Bowl", slug="quinoa-bowl")
        self.assertFalse(recipe.requires_specialty_ingredients)
        self.assertEqual(str(recipe), "Quinoa Bowl")

    def test_slug_unique(self):
        Recipe.objects.create(name="A", slug="same-slug")
        with self.assertRaises(IntegrityError):
            Recipe.objects.create(name="B", slug="same-slug")


class RecipeIngredientTest(TestCase):
    def test_create(self):
        recipe = Recipe.objects.create(name="Salad", slug="salad")
        ing = RecipeIngredient.objects.create(
            recipe=recipe,
            name="Tomato",
            quantity=2,
            unit="units",
            category="produce",
        )
        self.assertEqual(ing.recipe, recipe)
        self.assertIn("Tomato", str(ing))


class RecipeFavoriteTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email="fav@example.com",
            name="Fav",
            password="testpass123",
        )
        self.recipe = Recipe.objects.create(name="Pasta", slug="pasta")

    def test_create(self):
        fav = RecipeFavorite.objects.create(user=self.user, recipe=self.recipe)
        self.assertEqual(fav.user, self.user)
        self.assertEqual(fav.recipe, self.recipe)

    def test_unique_together_user_recipe(self):
        RecipeFavorite.objects.create(user=self.user, recipe=self.recipe)
        with self.assertRaises(IntegrityError):
            RecipeFavorite.objects.create(user=self.user, recipe=self.recipe)
