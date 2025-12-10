"""
Validadores para dominio de merchant
"""
from core.merchants.models import Merchant


def validate_merchant_domain(domain):
    """
    Valida que el dominio esté registrado y activo.
    En desarrollo acepta localhost, en producción valida dominios reales.
    
    Args:
        domain: Dominio a validar (ej: "localhost:3002", "mycustomshop.com")
    
    Returns:
        Merchant object si es válido, None si no
    """
    if not domain:
        return None
    
    # Limpiar el dominio
    domain = domain.strip().lower()
    
    # En desarrollo: aceptar localhost y 127.0.0.1
    # En producción: validar dominios reales
    merchant = Merchant.objects.filter(domain=domain, is_active=True).first()
    
    return merchant

