from rest_framework import status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny
from django.conf import settings
from ..serializers.payment_serializer import PaymentCreateSerializer, PaymentSerializer
from core.payments.models import Payment
from core.merchants.models import Merchant
from ..validators.voucher_validator import validate_voucher_code, check_voucher_balance


class PaymentCreateView(APIView):
    """
    Endpoint para procesar pagos desde el widget.
    POST /api/v1/payments/
    """
    permission_classes = [AllowAny]  # La autenticación se hace por API key
    
    def post(self, request):
        serializer = PaymentCreateSerializer(data=request.data)
        
        if not serializer.is_valid():
            return Response(
                {
                    'success': False,
                    'error': 'Datos inválidos',
                    'details': serializer.errors
                },
                status=status.HTTP_400_BAD_REQUEST
            )
        
        data = serializer.validated_data
        voucher = data['voucher']
        code = data['code']
        order_id = data['order_id']
        order_value = data['order_value']
        
        # DOBLE VALIDACIÓN: API Key + Dominio
        
        # 1. Validar API Key (obligatoria)
        merchant = None
        if hasattr(request, 'user') and isinstance(request.user, Merchant):
            merchant = request.user
        else:
            return Response(
                {
                    'success': False,
                    'error': 'API Key requerida. Envía la API key en el header X-API-Key',
                    'status': 'rejected'
                },
                status=status.HTTP_401_UNAUTHORIZED
            )
        
        # 2. Validar Dominio (obligatorio) - Doble validación de seguridad
        domain_from_request = self.extract_domain_from_request(request)
        
        if not domain_from_request:
            return Response(
                {
                    'success': False,
                    'error': 'No se pudo determinar el dominio de origen de la petición.',
                    'status': 'rejected'
                },
                status=status.HTTP_403_FORBIDDEN
            )
        
        # Normalizar dominios para comparación
        domain_from_request = domain_from_request.lower().strip()
        merchant_domain = merchant.domain.lower().strip()
        
        # Obtener dominios adicionales permitidos desde configuración
        allowed_testing_domains = [
            domain.lower().strip() 
            for domain in getattr(settings, 'ALLOWED_DOMAINS_FOR_TESTING', [])
            if domain.strip()
        ]
        
        # Validar que el dominio coincida con el registrado o esté en la lista de permitidos
        is_merchant_domain = domain_from_request == merchant_domain
        is_allowed_testing_domain = domain_from_request in allowed_testing_domains
        
        if not is_merchant_domain and not is_allowed_testing_domain:
            # Log del intento fallido (para seguridad)
            self.log_security_event(request, merchant, domain_from_request, 'domain_mismatch')
            
            return Response(
                {
                    'success': False,
                    'error': 'Dominio no autorizado',
                    'status': 'rejected'
                },
                status=status.HTTP_403_FORBIDDEN
            )
        
        # Validar voucher y code
        is_valid, error_msg, voucher_obj = validate_voucher_code(voucher, code)
        
        if not is_valid:
            # Crear registro de pago rechazado
            payment = Payment.objects.create(
                merchant=merchant,
                order_id=order_id,
                order_value=order_value,
                voucher_code=voucher,
                status='rejected',
                error_message=error_msg,
                ip_address=self.get_client_ip(request),
                user_agent=request.META.get('HTTP_USER_AGENT', '')
            )
            
            return Response(
                {
                    'success': False,
                    'error': error_msg,
                    'status': 'rejected',
                    'payment_id': payment.id
                },
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Si hay voucher_obj, verificar saldo
        if voucher_obj:
            has_balance, balance_error = check_voucher_balance(voucher_obj, order_value)
            if not has_balance:
                payment = Payment.objects.create(
                    merchant=merchant,
                    order_id=order_id,
                    order_value=order_value,
                    voucher_code=voucher,
                    status='rejected',
                    error_message=balance_error,
                    ip_address=self.get_client_ip(request),
                    user_agent=request.META.get('HTTP_USER_AGENT', '')
                )
                
                return Response(
                    {
                        'success': False,
                        'error': balance_error,
                        'status': 'rejected',
                        'payment_id': payment.id
                    },
                    status=status.HTTP_400_BAD_REQUEST
                )
        
        # Crear pago aprobado
        try:
            payment = Payment.objects.create(
                merchant=merchant,
                order_id=order_id,
                order_value=order_value,
                voucher_code=voucher,
                status='approved',
                ip_address=self.get_client_ip(request),
                user_agent=request.META.get('HTTP_USER_AGENT', '')
            )
            
            # Descontar el saldo del voucher
            if voucher_obj:
                voucher_obj.balance -= order_value
                voucher_obj.save()
            
            return Response(
                {
                    'success': True,
                    'payment_id': payment.id,
                    'order_id': order_id,
                    'order_value': str(order_value),
                    'status': 'approved',
                    'message': 'Pago procesado exitosamente'
                },
                status=status.HTTP_201_CREATED
            )
            
        except Exception as e:
            payment = Payment.objects.create(
                merchant=merchant,
                order_id=order_id,
                order_value=order_value,
                voucher_code=voucher,
                status='failed',
                error_message=str(e),
                ip_address=self.get_client_ip(request),
                user_agent=request.META.get('HTTP_USER_AGENT', '')
            )
            
            return Response(
                {
                    'success': False,
                    'error': 'Error al procesar el pago',
                    'status': 'failed',
                    'payment_id': payment.id
                },
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
    
    def extract_domain_from_request(self, request):
        """
        Extrae el dominio del request desde Origin o Referer headers.
        Retorna el dominio en formato 'hostname:port' o 'hostname'
        """
        from urllib.parse import urlparse
        
        # Prioridad 1: HTTP_ORIGIN (más confiable para CORS)
        origin = request.META.get('HTTP_ORIGIN')
        if origin:
            try:
                parsed = urlparse(origin)
                if parsed.hostname:
                    if parsed.port:
                        return f"{parsed.hostname}:{parsed.port}"
                    return parsed.hostname
            except Exception:
                pass
        
        # Prioridad 2: HTTP_REFERER (fallback)
        referer = request.META.get('HTTP_REFERER')
        if referer:
            try:
                parsed = urlparse(referer)
                if parsed.hostname:
                    if parsed.port:
                        return f"{parsed.hostname}:{parsed.port}"
                    return parsed.hostname
            except Exception:
                pass
        
        return None
    
    def log_security_event(self, request, merchant, received_domain, event_type):
        """
        Registra eventos de seguridad para auditoría.
        En producción, esto debería ir a un sistema de logging.
        """
        import logging
        logger = logging.getLogger('security')
        logger.warning(
            f"Security event: {event_type} | "
            f"Merchant: {merchant.name} ({merchant.domain}) | "
            f"Received domain: {received_domain} | "
            f"IP: {self.get_client_ip(request)}"
        )
    
    def get_client_ip(self, request):
        """Obtiene la IP del cliente"""
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip

