from rest_framework import authentication, exceptions
from core.merchants.models import Merchant


class APIKeyAuthentication(authentication.BaseAuthentication):
    """
    Autenticación basada en API Key.
    El cliente debe enviar la API key en el header: X-API-Key
    """
    
    def authenticate(self, request):
        api_key = request.META.get('HTTP_X_API_KEY')
        
        if not api_key:
            return None
        
        try:
            merchant = Merchant.objects.get(api_key=api_key, is_active=True)
        except Merchant.DoesNotExist:
            raise exceptions.AuthenticationFailed('API Key inválida o merchant inactivo')
        
        return (merchant, None)

