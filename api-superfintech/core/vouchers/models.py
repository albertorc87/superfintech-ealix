from django.db import models
from django.utils import timezone
from django.core.validators import MinValueValidator
from decimal import Decimal


class Voucher(models.Model):
    """Modelo para almacenar y validar vouchers"""
    
    voucher_code = models.CharField(
        max_length=100, 
        unique=True, 
        db_index=True,
        help_text="Código del voucher (ej: VCH-2024-ABC123)"
    )
    security_code = models.CharField(
        max_length=20,
        help_text="Code asociado (hasheado para seguridad)"
    )
    balance = models.DecimalField(
        max_digits=10, 
        decimal_places=2, 
        default=Decimal('0.00'),
        validators=[MinValueValidator(Decimal('0.00'))],
        help_text="Saldo disponible en el voucher"
    )
    is_active = models.BooleanField(default=True, help_text="Indica si el voucher está activo")
    expires_at = models.DateTimeField(
        null=True, 
        blank=True,
        help_text="Fecha de expiración del voucher (opcional)"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Voucher"
        verbose_name_plural = "Vouchers"
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['voucher_code', 'is_active']),
            models.Index(fields=['expires_at']),
        ]
    
    def __str__(self):
        return f"{self.voucher_code} - Balance: €{self.balance}"
    
    def is_expired(self):
        """Verifica si el voucher ha expirado"""
        if self.expires_at:
            return timezone.now() > self.expires_at
        return False
    
    def has_sufficient_balance(self, amount):
        """Verifica si el voucher tiene saldo suficiente"""
        return self.balance >= Decimal(str(amount))
    
    def is_valid(self):
        """Verifica si el voucher es válido (activo y no expirado)"""
        return self.is_active and not self.is_expired()
