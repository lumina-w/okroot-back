from django.conf import settings
from django.db import models

from .constants import INGREDIENT_CATEGORIES


class Recipe(models.Model):
    name = models.CharField(max_length=200)
    slug = models.SlugField(max_length=220, unique=True)
    instructions = models.TextField(blank=True)
    requires_specialty_ingredients = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class RecipeIngredient(models.Model):
    recipe = models.ForeignKey(
        Recipe,
        on_delete=models.CASCADE,
        related_name="ingredients",
    )
    name = models.CharField(max_length=200)
    quantity = models.FloatField(null=True, blank=True)
    unit = models.CharField(max_length=20, blank=True)
    category = models.CharField(
        max_length=20,
        choices=INGREDIENT_CATEGORIES,
        default="other",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["recipe", "category", "name"]

    def __str__(self):
        return f"{self.name} ({self.recipe.name})"


class RecipeFavorite(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="recipe_favorites",
    )
    recipe = models.ForeignKey(
        Recipe,
        on_delete=models.CASCADE,
        related_name="favorited_by",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ["user", "recipe"]
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.user.email} ♥ {self.recipe.name}"
