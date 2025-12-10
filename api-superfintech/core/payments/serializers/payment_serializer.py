from rest_framework import serializers
from core.payments.models import Payment
from .merchant_serializer import MerchantSerializer


class PaymentSerializer(serializers.ModelSerializer):
    """Serializer para listar y ver detalles de pagos"""
    merchant = MerchantSerializer(read_only=True)
    voucher_code_display = serializers.SerializerMethodField()
    
    class Meta:
        model = Payment
        fields = [
            'id',
            'merchant',
            'order_id',
            'order_value',
            'voucher_code_display',
            'status',
            'error_message',
            'created_at',
            'updated_at',
            'ip_address',
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']
    
    def get_voucher_code_display(self, obj):
        """Oculta parcialmente el voucher code por seguridad"""
        if obj.voucher_code:
            code = obj.voucher_code
            if len(code) > 8:
                return f"{code[:8]}***"
            return "***"
        return None


class PaymentCreateSerializer(serializers.Serializer):
    """Serializer para crear un nuevo pago desde el widget"""
    voucher = serializers.CharField(max_length=100, required=True)
    code = serializers.CharField(max_length=20, required=True)
    order_id = serializers.CharField(max_length=255, required=True)
    order_value = serializers.DecimalField(max_digits=10, decimal_places=2, required=True)
    
    def validate_order_value(self, value):
        """Validar que el valor del pedido sea positivo"""
        if value <= 0:
            raise serializers.ValidationError("El valor del pedido debe ser mayor a 0")
        return value

