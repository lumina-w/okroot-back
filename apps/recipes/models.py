from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models


class Recipe(models.Model):
    MEAL_BREAKFAST = "breakfast"
    MEAL_LUNCH = "lunch"
    MEAL_DINNER = "dinner"
    MEAL_SNACK = "snack"

    MEAL_TYPE_CHOICES = [
        (MEAL_BREAKFAST, "Breakfast"),
        (MEAL_LUNCH, "Lunch"),
        (MEAL_DINNER, "Dinner"),
        (MEAL_SNACK, "Snack"),
    ]

    DIFFICULTY_EASY = "easy"
    DIFFICULTY_MEDIUM = "medium"

    DIFFICULTY_CHOICES = [
        (DIFFICULTY_EASY, "Easy"),
        (DIFFICULTY_MEDIUM, "Medium"),
    ]

    name = models.CharField(max_length=255)
    description = models.TextField()
    meal_type = models.CharField(max_length=20, choices=MEAL_TYPE_CHOICES)
    prep_time_min = models.PositiveIntegerField()
    difficulty = models.CharField(max_length=20, choices=DIFFICULTY_CHOICES)
    calories = models.PositiveIntegerField()
    protein_g = models.DecimalField(max_digits=6, decimal_places=2)
    carbs_g = models.DecimalField(max_digits=6, decimal_places=2)
    fat_g = models.DecimalField(max_digits=6, decimal_places=2)
    fiber_g = models.DecimalField(max_digits=6, decimal_places=2)
    is_sin_tacc = models.BooleanField(default=True)
    is_sin_lactosa = models.BooleanField(default=True)
    is_sin_azucar = models.BooleanField(default=True)
    is_bajo_ig = models.BooleanField(default=False)
    ingredients = models.JSONField(default=list)
    steps = models.JSONField(default=list)
    image_url = models.URLField(blank=True)
    is_published = models.BooleanField(default=False)

    class Meta:
        ordering = ["name"]
        verbose_name = "Recipe"
        verbose_name_plural = "Recipes"

    def __str__(self):
        return self.name

    def clean(self):
        errors = {}

        if self.meal_type in {self.MEAL_LUNCH, self.MEAL_DINNER}:
            if self.protein_g < 35:
                errors["protein_g"] = (
                    "Lunch and dinner recipes need at least 35g protein."
                )
            if self.fiber_g < 5:
                errors["fiber_g"] = "Lunch and dinner recipes need at least 5g fiber."
        elif self.meal_type == self.MEAL_BREAKFAST and self.protein_g < 20:
            errors["protein_g"] = "Breakfast recipes need at least 20g protein."
        elif self.meal_type == self.MEAL_SNACK:
            if self.protein_g < 10:
                errors["protein_g"] = "Snack recipes need at least 10g protein."
            if self.calories > 250:
                errors["calories"] = "Snack recipes must be 250 kcal or less."

        if not self.is_sin_tacc:
            errors["is_sin_tacc"] = "Recipes must be sin TACC."
        if not self.is_sin_lactosa:
            errors["is_sin_lactosa"] = "Recipes must be lactose-free."
        if not self.is_sin_azucar:
            errors["is_sin_azucar"] = "Recipes must not include added sugar."

        dominant_macros = sum(
            [
                self.protein_g >= 30,
                self.carbs_g >= 50,
                self.fat_g >= 25,
            ]
        )
        if dominant_macros > 2:
            errors["macros"] = "Recipes can have at most 2 dominant macros."

        for field_name in ["ingredients", "steps"]:
            value = getattr(self, field_name)
            if not isinstance(value, list) or not value:
                errors[field_name] = "This field must be a non-empty list."

        if errors:
            raise ValidationError(errors)

    def save(self, *args, **kwargs):
        self.full_clean()
        return super().save(*args, **kwargs)


class RecipeFavorite(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="recipe_favorites",
    )
    recipe = models.ForeignKey(
        Recipe,
        on_delete=models.CASCADE,
        related_name="favorites",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("user", "recipe")
        ordering = ["-created_at"]
        verbose_name = "Recipe favorite"
        verbose_name_plural = "Recipe favorites"

    def __str__(self):
        return f"{self.user} - {self.recipe}"
