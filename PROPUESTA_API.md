# Propuesta de Implementación - API SuperPayment

## Objetivo
Implementar la API Django que recibe pagos del widget, valida vouchers/codes, almacena transacciones y proporciona endpoints para el back office.

## Modelos de Datos

### 1. Merchant (Comerciante/Host)
Modelo para registrar y validar los hosts/comerciantes que pueden usar SuperPayment.

```python
class Merchant(models.Model):
    name = models.CharField(max_length=255)  # Ej: "MyCustomShop"
    domain = models.CharField(max_length=255, unique=True)  # Ej: "localhost:3002", "mycustomshop.com"
    api_key = models.CharField(max_length=64, unique=True)  # Clave API para autenticación
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
```

**Validación de dominio:**
- En desarrollo: aceptar `localhost:3002`, `127.0.0.1:3002`
- En producción: validar dominio real del host
- El widget debe enviar el dominio desde el que se hace la petición
- La API valida que el dominio esté registrado y activo

### 2. Voucher
Modelo para almacenar y validar vouchers (opcional pero recomendado para escalabilidad).

```python
class Voucher(models.Model):
    voucher_code = models.CharField(max_length=100, unique=True, db_index=True)  # Código del voucher
    security_code = models.CharField(max_length=20)  # Code asociado (hasheado para seguridad)
    balance = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)  # Saldo disponible
    is_active = models.BooleanField(default=True)
    expires_at = models.DateTimeField(null=True, blank=True)  # Fecha de expiración (opcional)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        indexes = [
            models.Index(fields=['voucher_code', 'is_active']),
        ]
```

**Nota:** Para el demo, podemos simplificar la validación, pero este modelo permite escalar.

### 3. Payment (Transacción/Pago)
Modelo principal para almacenar todas las transacciones.

```python
class Payment(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pendiente'),
        ('approved', 'Aprobado'),
        ('rejected', 'Rechazado'),
        ('failed', 'Fallido'),
    ]
    
    merchant = models.ForeignKey(Merchant, on_delete=models.PROTECT, related_name='payments')
    order_id = models.CharField(max_length=255, db_index=True)  # ID del pedido del e-commerce
    order_value = models.DecimalField(max_digits=10, decimal_places=2)  # Valor del pedido
    voucher_code = models.CharField(max_length=100)  # Voucher usado (sin el code por seguridad)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    error_message = models.TextField(null=True, blank=True)  # Mensaje de error si falla
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    # Metadata adicional
    ip_address = models.GenericIPAddressField(null=True, blank=True)  # IP del cliente
    user_agent = models.TextField(null=True, blank=True)  # User agent del navegador
    
    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['merchant', 'status', '-created_at']),
            models.Index(fields=['order_id']),
        ]
```

## Endpoints API

### 1. POST `/api/payments/` - Procesar Pago
Endpoint que recibe los datos del widget.

**Request:**
```json
{
    "voucher": "VCH-2024-ABC123",
    "code": "1234",
    "order_id": "ORD-2024-001",
    "order_value": 104.99,
    "merchant_domain": "localhost:3002"  // Dominio desde el que se hace la petición
}
```

**Headers:**
```
X-API-Key: <api_key_del_merchant>  // Opcional pero recomendado
```

**Response (éxito):**
```json
{
    "success": true,
    "payment_id": 1,
    "order_id": "ORD-2024-001",
    "order_value": "104.99",
    "status": "approved",
    "message": "Pago procesado exitosamente"
}
```

**Response (error):**
```json
{
    "success": false,
    "error": "Voucher o código inválido",
    "status": "rejected"
}
```

**Validaciones:**
1. Verificar que el `merchant_domain` existe y está activo
2. Validar API key si se proporciona
3. Validar voucher y code
4. Verificar que el voucher tiene saldo suficiente
5. Crear registro de Payment
6. Retornar respuesta

### 2. GET `/api/payments/` - Listar Transacciones (Back Office)
Endpoint para listar todas las transacciones (requiere autenticación de admin).

**Query Parameters:**
- `merchant_id` (opcional): Filtrar por comerciante
- `status` (opcional): Filtrar por estado
- `date_from` (opcional): Fecha desde (YYYY-MM-DD)
- `date_to` (opcional): Fecha hasta (YYYY-MM-DD)
- `page` (opcional): Número de página para paginación
- `page_size` (opcional): Tamaño de página (default: 50)

**Response:**
```json
{
    "count": 150,
    "next": "http://api/payments/?page=2",
    "previous": null,
    "results": [
        {
            "id": 1,
            "merchant": {
                "id": 1,
                "name": "MyCustomShop",
                "domain": "localhost:3002"
            },
            "order_id": "ORD-2024-001",
            "order_value": "104.99",
            "voucher_code": "VCH-2024-ABC***",  // Parcialmente oculto
            "status": "approved",
            "created_at": "2024-12-10T10:30:00Z",
            "updated_at": "2024-12-10T10:30:01Z"
        },
        ...
    ]
}
```

**Autenticación:**
- Usar Django Admin authentication o token
- Solo usuarios con permisos de staff pueden acceder

### 3. GET `/api/payments/{id}/` - Detalle de Transacción
Obtener detalles de una transacción específica.

## Validación de Voucher/Code

### Opción 1: Validación Simple (Para Demo)
Para el demo, podemos usar una validación básica:
- Voucher debe tener formato válido (ej: alfanumérico, longitud mínima)
- Code debe tener formato válido (ej: numérico, 4-6 dígitos)
- Combinación voucher+code debe ser única y válida

**Ejemplo de validación simple:**
```python
def validate_voucher_code(voucher, code):
    # Validación básica para demo
    if not voucher or len(voucher) < 5:
        return False, "Voucher inválido"
    
    if not code or not code.isdigit() or len(code) < 4:
        return False, "Code inválido"
    
    # Para demo: aceptar cualquier combinación válida
    # En producción: consultar base de datos
    return True, None
```

### Opción 2: Validación con Base de Datos (Recomendado)
Usar el modelo Voucher para validar:
- Buscar voucher en BD
- Verificar que está activo
- Verificar que no ha expirado
- Comparar code (hasheado) con el almacenado
- Verificar saldo suficiente

## Seguridad

### 1. Validación de Dominio
```python
def validate_merchant_domain(domain):
    """
    Valida que el dominio esté registrado y activo.
    En desarrollo acepta localhost, en producción valida dominios reales.
    """
    # En desarrollo
    if domain.startswith('localhost') or domain.startswith('127.0.0.1'):
        merchant = Merchant.objects.filter(domain=domain, is_active=True).first()
        return merchant
    
    # En producción: validar dominio real
    merchant = Merchant.objects.filter(domain=domain, is_active=True).first()
    return merchant
```

### 2. API Keys
- Cada merchant tiene una API key única
- El widget puede enviar la API key en el header `X-API-Key`
- Validar que la API key corresponda al dominio

### 3. Rate Limiting
- Implementar rate limiting por IP y por merchant
- Prevenir ataques de fuerza bruta en validación de vouchers

### 4. Logging
- Registrar todas las transacciones
- Registrar intentos fallidos de validación
- No registrar codes completos en logs (solo hashes)

## Estructura de Apps Django

```
api-superfintech/
├── superfintech_api/
│   ├── settings.py
│   ├── urls.py
│   └── ...
├── payments/  # Nueva app
│   ├── __init__.py
│   ├── models.py  # Merchant, Voucher, Payment
│   ├── serializers.py  # Serializers para DRF
│   ├── views.py  # ViewSets para API
│   ├── urls.py  # URLs de la app
│   ├── validators.py  # Validadores de voucher/code
│   └── admin.py  # Configuración de Django Admin
└── ...
```

## Django Admin

Configurar Django Admin para:
- Gestionar Merchants (crear, editar, activar/desactivar)
- Ver Payments (listar, filtrar, buscar)
- Gestionar Vouchers (crear, editar, ver saldo)
- Estadísticas básicas (dashboard)

## Migraciones y Datos Iniciales

1. Crear migraciones para los modelos
2. Crear fixture o script para:
   - Crear merchant "MyCustomShop" con dominio "localhost:3002"
   - Generar algunos vouchers de ejemplo para testing
   - API key para el merchant

## Testing

Crear tests para:
- Validación de voucher/code
- Validación de dominio
- Creación de payments
- Endpoints API
- Seguridad (rate limiting, validación de API keys)

## Consideraciones de Escalabilidad

1. **Índices en BD:** Ya incluidos en los modelos
2. **Cache:** Para validaciones de vouchers frecuentes (Redis)
3. **Async Processing:** Para operaciones pesadas (futuro)
4. **Webhooks:** Notificar al e-commerce cuando el pago se procesa (futuro)

## Orden de Implementación

1. ✅ Crear app `payments`
2. ✅ Crear modelos (Merchant, Payment, Voucher)
3. ✅ Configurar Django Admin
4. ✅ Crear migraciones
5. ✅ Crear serializer y ViewSet para Payment
6. ✅ Implementar endpoint POST `/api/payments/`
7. ✅ Implementar validación de voucher/code (simple para demo)
8. ✅ Implementar validación de dominio
9. ✅ Crear endpoint GET `/api/payments/` con autenticación
10. ✅ Crear fixture con datos iniciales (merchant, vouchers de ejemplo)
11. ✅ Testing básico

## Preguntas/Decisiones Pendientes

1. **Validación de Voucher:** ¿Simple para demo o con BD desde el inicio?
   - **Recomendación:** Empezar simple, pero con estructura preparada para BD

2. **API Keys:** ¿Obligatorias o opcionales para el demo?
   - **Recomendación:** Opcionales para demo, pero implementar la estructura

3. **Autenticación Back Office:** ¿Django Admin o API con tokens?
   - **Recomendación:** Django Admin para simplicidad, pero preparar para tokens

4. **Ocultar voucher_code en listado:** ¿Mostrar completo o parcialmente oculto?
   - **Recomendación:** Parcialmente oculto (ej: "VCH-2024-ABC***")

## Notas Adicionales

- El modelo Payment almacena el voucher_code pero NO el code completo por seguridad
- Los vouchers pueden tener fecha de expiración (opcional)
- El saldo del voucher se puede actualizar después del pago (si implementamos modelo Voucher)
- Preparar estructura para webhooks futuros (campo `webhook_url` en Merchant)

