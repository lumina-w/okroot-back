from django.contrib import admin

from .models import DayLog, MealEntry


class MealEntryInline(admin.TabularInline):
    model = MealEntry
    extra = 0


@admin.register(DayLog)
class DayLogAdmin(admin.ModelAdmin):
    list_display = ["user", "date", "total_calories"]
    list_filter = ["date"]
    search_fields = ["user__email", "user__name"]
    inlines = [MealEntryInline]


@admin.register(MealEntry)
class MealEntryAdmin(admin.ModelAdmin):
    list_display = ["food_name", "meal_type", "day_log", "estimated_calories"]
    list_filter = ["meal_type"]
    search_fields = ["food_name", "notes", "day_log__user__email"]
