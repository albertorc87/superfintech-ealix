from django.db import models
from django.core.validators import MinValueValidator
from decimal import Decimal
from core.merchants.models import Merchant


class Payment(models.Model):
    """Modelo principal para almacenar todas las transacciones"""
    
    STATUS_CHOICES = [
        ('pending', 'Pendiente'),
        ('approved', 'Aprobado'),
        ('rejected', 'Rechazado'),
        ('failed', 'Fallido'),
    ]
    
    merchant = models.ForeignKey(
        Merchant, 
        on_delete=models.PROTECT, 
        related_name='payments',
        help_text="Comerciante que procesa el pago"
    )
    order_id = models.CharField(
        max_length=255, 
        db_index=True,
        help_text="ID del pedido del e-commerce"
    )
    order_value = models.DecimalField(
        max_digits=10, 
        decimal_places=2,
        validators=[MinValueValidator(Decimal('0.01'))],
        help_text="Valor del pedido"
    )
    voucher_code = models.CharField(
        max_length=100,
        help_text="Voucher usado (sin el code por seguridad)"
    )
    status = models.CharField(
        max_length=20, 
        choices=STATUS_CHOICES, 
        default='pending',
        db_index=True,
        help_text="Estado del pago"
    )
    error_message = models.TextField(
        null=True, 
        blank=True,
        help_text="Mensaje de error si el pago falla"
    )
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    # Metadata adicional
    ip_address = models.GenericIPAddressField(
        null=True, 
        blank=True,
        help_text="IP del cliente"
    )
    user_agent = models.TextField(
        null=True, 
        blank=True,
        help_text="User agent del navegador"
    )
    
    class Meta:
        verbose_name = "Payment"
        verbose_name_plural = "Payments"
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['merchant', 'status', '-created_at']),
            models.Index(fields=['order_id']),
            models.Index(fields=['created_at']),
        ]
    
    def __str__(self):
        return f"Payment {self.id} - {self.order_id} - {self.status} - €{self.order_value}"
