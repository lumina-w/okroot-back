from django.contrib import admin

from .models import WaterLog


@admin.register(WaterLog)
class WaterLogAdmin(admin.ModelAdmin):
    list_display = ["id", "user", "date", "glasses", "goal_reached"]
    list_filter = ["date"]
    search_fields = ["user__email"]
    ordering = ["-date"]
