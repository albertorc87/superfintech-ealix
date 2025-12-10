from rest_framework import serializers
from core.vouchers.models import Voucher


class VoucherSerializer(serializers.ModelSerializer):
    """Serializer para Voucher"""
    
    class Meta:
        model = Voucher
        fields = [
            'id',
            'voucher_code',
            'balance',
            'is_active',
            'expires_at',
            'created_at',
        ]
        read_only_fields = ['id', 'created_at']

