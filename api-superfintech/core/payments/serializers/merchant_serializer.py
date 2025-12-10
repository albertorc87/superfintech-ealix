from rest_framework import serializers
from core.merchants.models import Merchant


class MerchantSerializer(serializers.ModelSerializer):
    """Serializer para Merchant"""
    
    class Meta:
        model = Merchant
        fields = [
            'id',
            'name',
            'domain',
            'is_active',
            'created_at',
        ]
        read_only_fields = ['id', 'created_at']

