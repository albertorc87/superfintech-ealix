from django.contrib import admin
from .models import Payment


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = [
        'id', 
        'merchant', 
        'order_id', 
        'order_value', 
        'voucher_code_short', 
        'status', 
        'created_at'
    ]
    list_filter = ['status', 'merchant', 'created_at']
    search_fields = ['order_id', 'voucher_code', 'merchant__name']
    readonly_fields = ['created_at', 'updated_at']
    date_hierarchy = 'created_at'
    fieldsets = (
        ('Información del Pago', {
            'fields': ('merchant', 'order_id', 'order_value', 'voucher_code', 'status')
        }),
        ('Detalles', {
            'fields': ('error_message', 'ip_address', 'user_agent'),
            'classes': ('collapse',)
        }),
        ('Fechas', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def voucher_code_short(self, obj):
        """Muestra el voucher code parcialmente oculto"""
        if obj.voucher_code:
            if len(obj.voucher_code) > 8:
                return f"{obj.voucher_code[:8]}***"
            return "***"
        return "-"
    voucher_code_short.short_description = "Voucher"
    
    def get_queryset(self, request):
        """Optimizar consultas"""
        return super().get_queryset(request).select_related('merchant')
