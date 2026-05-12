from django.contrib import admin

from .models import MealEntry


@admin.register(MealEntry)
class MealEntryAdmin(admin.ModelAdmin):
    list_display = ['id', 'user', 'name', 'meal_type', 'date', 'kcal']
    list_filter = ['meal_type', 'date']
    search_fields = ['name', 'user__email']
    readonly_fields = ['created_at']
    ordering = ['-date', 'meal_type']
