from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin

from .models import User, UserTrigger


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ["email", "name", "is_staff", "is_active", "date_joined"]
    list_filter = [
        "is_staff",
        "is_active",
        "is_celiaca",
        "is_diabetica",
        "is_lactosa",
        "is_pro",
    ]
    search_fields = ["email", "name"]
    ordering = ["email"]

    fieldsets = (
        (None, {"fields": ("email", "password")}),
        ("Personal info", {"fields": ("name",)}),
        (
            "Dietary conditions",
            {"fields": ("is_celiaca", "is_diabetica", "is_lactosa")},
        ),
        (
            "TDEE",
            {
                "fields": (
                    "weight_kg",
                    "height_cm",
                    "age",
                    "activity_level",
                    "fit_goal",
                    "tdee_kcal",
                    "daily_calorie_target",
                )
            },
        ),
        ("Preferences", {"fields": ("prefer_local_ingredients",)}),
        ("Plan", {"fields": ("is_pro",)}),
        (
            "Permissions",
            {
                "fields": (
                    "is_active",
                    "is_staff",
                    "is_superuser",
                    "groups",
                    "user_permissions",
                )
            },
        ),
        ("Metadata", {"fields": ("date_joined", "onboarding_complete")}),
    )

    add_fieldsets = (
        (
            None,
            {
                "classes": ("wide",),
                "fields": ("email", "name", "password1", "password2"),
            },
        ),
    )

    readonly_fields = ["date_joined"]


@admin.register(UserTrigger)
class UserTriggerAdmin(admin.ModelAdmin):
    list_display = [
        "id",
        "user",
        "ingredient_name",
        "condition",
        "confirmed",
        "created_at",
    ]
    list_filter = ["condition", "confirmed"]
    search_fields = ["user__email", "ingredient_name"]
    readonly_fields = ["created_at"]
