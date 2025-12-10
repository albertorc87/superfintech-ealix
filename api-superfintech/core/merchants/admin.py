from django.contrib import admin
from .models import Merchant


@admin.register(Merchant)
class MerchantAdmin(admin.ModelAdmin):
    list_display = ['name', 'domain', 'api_key_short', 'is_active', 'created_at']
    list_filter = ['is_active', 'created_at']
    search_fields = ['name', 'domain', 'api_key']
    readonly_fields = ['api_key', 'created_at', 'updated_at']
    fieldsets = (
        ('Información Básica', {
            'fields': ('name', 'domain', 'api_key')
        }),
        ('Estado', {
            'fields': ('is_active',)
        }),
        ('Fechas', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def api_key_short(self, obj):
        """Muestra solo los primeros caracteres de la API key"""
        if obj.api_key:
            return f"{obj.api_key[:8]}..."
        return "-"
    api_key_short.short_description = "API Key"
