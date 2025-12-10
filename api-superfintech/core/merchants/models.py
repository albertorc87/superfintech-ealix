from django.db import models
import secrets


class Merchant(models.Model):
    """Modelo para registrar y validar los hosts/comerciantes que pueden usar SuperPayment"""
    
    name = models.CharField(max_length=255, help_text="Nombre del comerciante (ej: MyCustomShop)")
    domain = models.CharField(
        max_length=255, 
        unique=True,
        help_text="Dominio del comerciante (ej: localhost:3002, mycustomshop.com)"
    )
    api_key = models.CharField(
        max_length=64, 
        unique=True,
        help_text="Clave API para autenticación"
    )
    is_active = models.BooleanField(default=True, help_text="Indica si el merchant está activo")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Merchant"
        verbose_name_plural = "Merchants"
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['domain', 'is_active']),
            models.Index(fields=['api_key']),
        ]
    
    def __str__(self):
        return f"{self.name} ({self.domain})"
    
    def save(self, *args, **kwargs):
        # Generar API key automáticamente si no existe
        if not self.api_key:
            self.api_key = self.generate_api_key()
        super().save(*args, **kwargs)
    
    @staticmethod
    def generate_api_key():
        """Genera una API key única"""
        while True:
            api_key = secrets.token_urlsafe(32)
            if not Merchant.objects.filter(api_key=api_key).exists():
                return api_key
    
    @classmethod
    def validate_domain(cls, domain):
        """
        Valida que el dominio esté registrado y activo.
        En desarrollo acepta localhost, en producción valida dominios reales.
        """
        return cls.objects.filter(domain=domain, is_active=True).first()
