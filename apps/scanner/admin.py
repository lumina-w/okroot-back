from django.contrib import admin

from .models import ScanEntry


@admin.register(ScanEntry)
class ScanEntryAdmin(admin.ModelAdmin):
    list_display = ["product_name", "user", "verdict", "created_at"]
    list_filter = ["verdict", "created_at"]
    search_fields = ["product_name", "analysis_text", "user__email"]
    readonly_fields = ["created_at"]
