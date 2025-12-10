from rest_framework import viewsets, filters
from rest_framework.permissions import IsAdminUser
from django_filters.rest_framework import DjangoFilterBackend
from django.utils import timezone
from datetime import datetime
from core.payments.models import Payment
from ..serializers.payment_serializer import PaymentSerializer


class PaymentViewSet(viewsets.ReadOnlyModelViewSet):
    """
    ViewSet para listar y ver detalles de pagos.
    Requiere autenticación de admin.
    GET /api/v1/payments/ - Listar pagos
    GET /api/v1/payments/{id}/ - Ver detalle de pago
    """
    queryset = Payment.objects.all()
    serializer_class = PaymentSerializer
    permission_classes = [IsAdminUser]  # Solo admins pueden ver
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['merchant', 'status']
    search_fields = ['order_id', 'voucher_code']
    ordering_fields = ['created_at', 'order_value']
    ordering = ['-created_at']
    
    def get_queryset(self):
        """
        Obtiene el queryset de pagos con optimizaciones y filtros aplicados.
        """
        # Base queryset con optimizaciones (select_related para evitar N+1 queries)
        queryset = Payment.objects.select_related('merchant').all()
        
        # Filtro por merchant_id
        merchant_id = self.request.query_params.get('merchant_id')
        if merchant_id:
            queryset = queryset.filter(merchant_id=merchant_id)
        
        # Filtro por fecha desde
        date_from = self.request.query_params.get('date_from')
        if date_from:
            try:
                date_from_parsed = datetime.strptime(date_from, '%Y-%m-%d').date()
                queryset = queryset.filter(created_at__date__gte=date_from_parsed)
            except ValueError:
                # Si la fecha es inválida, ignorar el filtro
                pass
        
        # Filtro por fecha hasta
        date_to = self.request.query_params.get('date_to')
        if date_to:
            try:
                date_to_parsed = datetime.strptime(date_to, '%Y-%m-%d').date()
                queryset = queryset.filter(created_at__date__lte=date_to_parsed)
            except ValueError:
                # Si la fecha es inválida, ignorar el filtro
                pass
        
        return queryset

