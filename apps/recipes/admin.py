from django.contrib import admin

from .models import Recipe, RecipeFavorite


@admin.register(Recipe)
class RecipeAdmin(admin.ModelAdmin):
    list_display = [
        "name",
        "meal_type",
        "difficulty",
        "prep_time_min",
        "is_published",
    ]
    list_filter = [
        "meal_type",
        "difficulty",
        "is_sin_tacc",
        "is_sin_lactosa",
        "is_sin_azucar",
        "is_bajo_ig",
        "is_published",
    ]
    search_fields = ["name", "description"]


@admin.register(RecipeFavorite)
class RecipeFavoriteAdmin(admin.ModelAdmin):
    list_display = ["user", "recipe", "created_at"]
    search_fields = ["user__email", "recipe__name"]
    readonly_fields = ["created_at"]
