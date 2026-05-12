from django.contrib import admin

from .models import ScanEntry


@admin.register(ScanEntry)
class ScanEntryAdmin(admin.ModelAdmin):
    list_display = ['id', 'user', 'product_name', 'brand', 'kcal', 'created_at']
    list_filter = ['contains_gluten', 'contains_lactose', 'created_at']
    search_fields = ['product_name', 'brand', 'user__email']
    readonly_fields = ['created_at', 'raw_response']
    ordering = ['-created_at']
