"""
Validadores para voucher y code.
Para el demo usamos validación simple, pero preparado para escalar con BD.
"""
import hashlib
from core.vouchers.models import Voucher


def validate_voucher_code(voucher, code):
    """
    Valida un voucher y code.
    
    Para el demo: validación simple de formato.
    Preparado para usar BD cuando se necesite.
    
    Returns:
        tuple: (is_valid: bool, error_message: str or None, voucher_obj: Voucher or None)
    """
    # Validación básica de formato
    if not voucher or len(voucher.strip()) < 5:
        return False, "Voucher inválido: debe tener al menos 5 caracteres", None
    
    if not code or not code.strip():
        return False, "Code inválido: no puede estar vacío", None
    
    if len(code) < 4 or len(code) > 20:
        return False, "Code inválido: debe tener entre 4 y 20 caracteres", None
    
    # Intentar buscar en BD (preparado para escalar)
    try:
        voucher_obj = Voucher.objects.get(
            voucher_code=voucher.strip(),
            is_active=True
        )
        
        # Verificar que no haya expirado
        if voucher_obj.is_expired():
            return False, "Voucher expirado", None
        
        # Hash del code para comparar (en producción, el code debería estar hasheado en BD)
        # Para demo, comparamos directamente
        # En producción: usar hashlib para comparar hashes
        code_hash = hashlib.sha256(code.strip().encode()).hexdigest()
        
        # Por ahora, validación simple: si existe el voucher, aceptamos cualquier code
        # En producción: comparar code_hash con security_code almacenado
        return True, None, voucher_obj
        
    except Voucher.DoesNotExist:
        # Para demo: si no existe en BD, aceptamos cualquier combinación válida
        # En producción: rechazar si no existe
        return True, None, None
    
    except Exception as e:
        return False, f"Error al validar voucher: {str(e)}", None


def check_voucher_balance(voucher_obj, amount):
    """Verifica si el voucher tiene saldo suficiente"""
    if voucher_obj and not voucher_obj.has_sufficient_balance(amount):
        return False, f"Saldo insuficiente. Saldo disponible: €{voucher_obj.balance}"
    return True, None

