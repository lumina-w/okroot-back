from django.contrib import admin

from .models import DailyHealthLog, MealEntry


@admin.register(MealEntry)
class MealEntryAdmin(admin.ModelAdmin):
    list_display = ["id", "user", "name", "meal_type", "date", "kcal"]
    list_filter = ["meal_type", "date"]
    search_fields = ["name", "user__email"]
    readonly_fields = ["created_at"]
    ordering = ["-date", "meal_type"]


@admin.register(DailyHealthLog)
class DailyHealthLogAdmin(admin.ModelAdmin):
    list_display = [
        "id",
        "user",
        "date",
        "skin_status",
        "glucose_mg_dl",
        "energy_level",
    ]
    list_filter = ["skin_status", "date"]
    search_fields = ["user__email"]
    readonly_fields = ["created_at", "updated_at"]
    ordering = ["-date"]
