from django.contrib import admin
from .models import Voucher


@admin.register(Voucher)
class VoucherAdmin(admin.ModelAdmin):
    list_display = [
        'voucher_code', 
        'balance', 
        'is_active', 
        'expires_at', 
        'created_at'
    ]
    list_filter = ['is_active', 'expires_at', 'created_at']
    search_fields = ['voucher_code']
    readonly_fields = ['created_at', 'updated_at']
    fieldsets = (
        ('Información del Voucher', {
            'fields': ('voucher_code', 'security_code', 'balance')
        }),
        ('Estado', {
            'fields': ('is_active', 'expires_at')
        }),
        ('Fechas', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
