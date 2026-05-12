from django.contrib import admin

from .models import Recipe, RecipeFavorite


@admin.register(Recipe)
class RecipeAdmin(admin.ModelAdmin):
    list_display = [
        "name",
        "meal_type",
        "difficulty",
        "protein_g",
        "calories",
        "is_sin_tacc",
        "is_sin_lactosa",
        "is_sin_azucar",
        "requires_specialty_ingredients",
        "is_published",
    ]
    list_filter = [
        "meal_type",
        "difficulty",
        "is_sin_tacc",
        "is_sin_lactosa",
        "is_sin_azucar",
        "is_bajo_ig",
        "requires_specialty_ingredients",
        "is_published",
    ]
    search_fields = ["name"]


@admin.register(RecipeFavorite)
class RecipeFavoriteAdmin(admin.ModelAdmin):
    list_display = ["user", "recipe"]
    search_fields = ["user__email", "recipe__name"]
