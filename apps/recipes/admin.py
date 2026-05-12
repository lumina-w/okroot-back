from django.contrib import admin

from .models import Recipe, RecipeFavorite, RecipeIngredient


class RecipeIngredientInline(admin.TabularInline):
    model = RecipeIngredient
    extra = 0


@admin.register(Recipe)
class RecipeAdmin(admin.ModelAdmin):
    list_display = ["id", "name", "requires_specialty_ingredients", "created_at"]
    list_filter = ["requires_specialty_ingredients"]
    search_fields = ["name", "slug"]
    prepopulated_fields = {"slug": ("name",)}
    inlines = [RecipeIngredientInline]


@admin.register(RecipeIngredient)
class RecipeIngredientAdmin(admin.ModelAdmin):
    list_display = ["id", "recipe", "name", "quantity", "unit", "category"]
    list_filter = ["category"]
    search_fields = ["name", "recipe__name"]


@admin.register(RecipeFavorite)
class RecipeFavoriteAdmin(admin.ModelAdmin):
    list_display = ["id", "user", "recipe", "created_at"]
    search_fields = ["user__email", "recipe__name"]
