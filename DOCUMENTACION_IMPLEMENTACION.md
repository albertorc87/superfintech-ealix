# Documentación de Implementación - SuperFintech Challenge

## Resumen

Este documento describe la implementación realizada para el challenge de SuperFintech, explicando las decisiones técnicas tomadas, las funcionalidades implementadas, las limitaciones conocidas y las mejoras de seguridad que se habrían implementado en un entorno de producción.

### Componentes del Sistema

El sistema está compuesto por tres componentes principales:

1. **Widget (widget-superfintech)**: Componente frontend embebible desarrollado con Vanilla JavaScript y Vite para la compresión de archivos, que permite a los usuarios ingresar voucher y code para procesar pagos.

2. **Host (host-mycustomshop)**: Sitio web de ejemplo que demuestra cómo integrar el widget. Implementado como sitio estático con HTML, CSS y JavaScript nativo.

3. **API Django (api-superfintech)**: Backend desarrollado con Django y Django REST Framework que procesa los pagos, valida vouchers y gestiona la base de datos.

### Stack Tecnológico

- **Frontend Widget**: Vanilla JavaScript, Vite para build
- **Frontend Host**: HTML, CSS, JavaScript nativo (sin frameworks)
- **Backend**: Django 5.x, Django REST Framework, PostgreSQL
- **Containerización**: Docker, Docker Compose
- **Servidor Web**: Nginx para servir archivos estáticos

## Funcionalidades Implementadas

### Widget de Pago

El widget es un componente modal embebible que:
- Se muestra como overlay sobre la página del host
- Permite ingresar voucher y code
- Valida los datos antes de enviar
- Muestra estados de carga y errores
- Se cierra automáticamente tras un pago exitoso
- Implementa callbacks para éxito, error y cierre

#### Configuración de Build: IIFE y Minificación

El widget se compila con Vite usando el formato **IIFE (Immediately Invoked Function Expression)** y minificación por las siguientes razones:

**IIFE (Formato de Librería):**
- **Aislamiento de Scope**: El código se envuelve en una función que se ejecuta inmediatamente, creando su propio scope y evitando contaminar el scope global del sitio que lo integra.
- **Compatibilidad Universal**: Funciona en cualquier navegador sin necesidad de bundlers o módulos ES6. Solo requiere incluir un `<script>` tag.
- **Exposición Controlada**: Permite exponer solo la API pública necesaria (en este caso `SuperPaymentWidget`) sin exponer variables internas.
- **Sin Dependencias Externas**: El código se auto-contenido, no requiere sistemas de módulos ni configuraciones adicionales en el host.

**Minificación:**
- **Reducción de Tamaño**: Reduce significativamente el tamaño del archivo final (de ~50KB a ~15KB), mejorando tiempos de carga.
- **Obfuscación Básica**: Hace más difícil la lectura del código fuente, aunque no es seguridad real, sí disuade modificaciones casuales.
- **Optimización de Red**: Menor tamaño = menos ancho de banda y mejor experiencia de usuario, especialmente en conexiones lentas.

Esta configuración hace que el widget sea fácil de integrar: el e-commerce solo necesita incluir un `<script src="widget.js">` sin configuración adicional.

### API de Pagos

Endpoint principal: POST /api/v1/payments/

Funcionalidades:
- Validación de API Key (obligatoria)
- Validación de dominio de origen (obligatoria)
- Validación de voucher y code
- Verificación de saldo suficiente
- Descuento automático del balance del voucher
- Creación de registro de pago con estado (approved/rejected)
- Almacenamiento de metadata (IP, user agent)

### Seguridad Implementada

#### Doble Validación

1. **API Key**: Identifica al merchant y es obligatoria en todas las peticiones
2. **Validación de Dominio**: Verifica que la petición provenga del dominio registrado del merchant

#### CORS Estricto

- Solo se permiten peticiones desde dominios registrados
- Headers permitidos explícitamente definidos
- No se permite cualquier origen (CORS_ALLOW_ALL_ORIGINS = False)

#### Validación de Datos

- Serialización y validación de todos los datos de entrada
- Validación de tipos y rangos (order_value > 0)
- Sanitización de inputs

## Decisiones de Diseño

### Host Estático Simple

El host (MyCustomShop) se implementó como sitio estático simple por las siguientes razones:

1. **Requisitos del Challenge**: El challenge especifica que debe ser un "sitio web básico" que demuestre la integración del widget.

2. **Simplicidad de Demostración**: Un sitio estático es más fácil de entender y demostrar tanto a audiencias técnicas como no técnicas.

3. **Tiempo Limitado**: El challenge especifica un máximo de 4 horas, por lo que se priorizó la funcionalidad core sobre arquitecturas más complejas.

4. **Enfoque en el Widget**: El objetivo principal era demostrar que el widget es embebible en cualquier sitio.

### Limitación: API Key en Frontend

Una limitación conocida de la implementación actual es que la API Key se expone en el frontend (JavaScript). Esta decisión se tomó porque:

1. **Host Estático**: Al ser un sitio estático sin backend, no hay forma de ocultar la API key sin añadir complejidad adicional.

2. **Demostración**: Para el propósito de demostración, la doble validación (API Key + Dominio) proporciona al menos un mínimo de seguridad.

3. **Mitigación**: Se implementó validación de dominio para asegurar que solo el dominio registrado puede usar la API key.

### Qué se Habría Implementado en Producción

#### Payment Intent Tokens

En un entorno de producción, se habría implementado un sistema de Payment Intent Tokens para eliminar completamente la exposición de la API key y datos sensibles en el frontend.

**Flujo Propuesto:**

1. El backend del e-commerce (no el frontend) llama a SuperFintech API para crear un Payment Intent, enviando order_id, order_value y la API key secreta.

2. SuperFintech API genera un token único (Payment Intent Token) con expiración de 30 minutos y lo retorna.

3. El backend del e-commerce pasa este token al frontend.

4. El widget usa solo el token (sin API key, sin order_id, sin order_value) para autorizar el pago.

5. SuperFintech API valida el token, obtiene los datos del pago desde la base de datos (no del request), y procesa la autorización.

**Ventajas:**
- API key nunca expuesta en frontend
- Datos sensibles (order_id, order_value) solo en backend
- Token de corta duración (30 minutos)
- Un solo uso por token
- Imposible modificar orden de compra desde el frontend

**Por qué no se implementó:**
- Requeriría un backend en el host (Node.js/Express o similar)
- El challenge especifica host estático simple
- Añadiría complejidad que no era el foco principal
- El tiempo disponible (4 horas) no permitía esta implementación

#### Mejoras de Seguridad Adicionales

**Rate Limiting y Fail2Ban**

Se habría implementado rate limiting para prevenir ataques de fuerza bruta:

1. **Rate Limiting por IP**: Limitar número de intentos de pago por IP en un período de tiempo (ej: 10 intentos por minuto).

2. **Rate Limiting por Voucher**: Limitar intentos fallidos por voucher (ej: 5 intentos fallidos bloquean el voucher por 15 minutos).

3. **Fail2Ban**: Sistema que bloquea IPs después de múltiples intentos fallidos:
   - 5 intentos fallidos en 5 minutos = bloqueo de 1 hora
   - 10 intentos fallidos en 10 minutos = bloqueo de 24 horas
   - Integración con firewall para bloquear IPs maliciosas

4. **Detección de Patrones**: Detectar patrones sospechosos:
   - Múltiples intentos con diferentes vouchers desde la misma IP
   - Intentos desde múltiples IPs con el mismo voucher
   - Velocidad anormal de intentos

**Implementación Sugerida:**

- Usar django-ratelimit para rate limiting básico
- Integrar con Redis para rate limiting distribuido
- Implementar middleware personalizado para tracking de intentos
- Configurar Fail2Ban con reglas personalizadas para logs de Django

**Hashing de Security Codes**

Actualmente los security codes se almacenan en texto plano en la base de datos. En producción se deberían hashear:

- Usar bcrypt o argon2 para hashing
- Nunca almacenar codes en texto plano
- Validar comparando hash del code ingresado con hash almacenado

**Logging y Auditoría**

- Logging detallado de todos los intentos de pago (exitosos y fallidos)
- Almacenamiento de logs en sistema centralizado (ELK Stack, CloudWatch, etc.)
- Alertas automáticas para patrones sospechosos
- Auditoría de cambios en vouchers y merchants

**Validación de Webhooks**

Si se implementaran webhooks para notificar al e-commerce:
- Firmar webhooks con HMAC
- Validar firma en el receptor
- Timestamps para prevenir replay attacks

## Endpoints de la API

### Endpoint Implementado y Utilizado

**POST /api/v1/payments/**

Endpoint principal para procesar pagos desde el widget.

Request:
- Headers: X-API-Key (obligatorio)
- Body: voucher, code, order_id, order_value

Response:
- 201: Pago aprobado
- 400: Datos inválidos o validación fallida
- 401: API Key inválida o faltante
- 403: Dominio no autorizado

## Modelos de Datos

### Merchant

Representa un comerciante (e-commerce) que usa SuperPayment.

Campos principales:
- name: Nombre del comerciante
- domain: Dominio registrado (para validación)
- api_key: Clave API única (generada automáticamente)
- is_active: Estado activo/inactivo

### Voucher

Representa un voucher prepago con saldo disponible.

Campos principales:
- voucher_code: Código único del voucher
- security_code: Código de seguridad (actualmente en texto plano)
- balance: Saldo disponible
- is_active: Estado activo/inactivo
- expires_at: Fecha de expiración (opcional)

### Payment

Representa una transacción de pago.

Campos principales:
- merchant: Relación con el merchant
- order_id: ID del pedido del e-commerce
- order_value: Valor del pedido
- voucher_code: Voucher utilizado
- status: Estado (pending, approved, rejected, failed)
- error_message: Mensaje de error si falla
- ip_address, user_agent: Metadata de la petición

## Flujo de Pago Completo

1. Usuario en el e-commerce hace clic en "Pagar con SuperPayment"
2. Widget se abre como modal
3. Usuario ingresa voucher y code
4. Widget envía petición a POST /api/v1/payments/ con:
   - Header X-API-Key
   - Body: voucher, code, order_id, order_value
5. API valida:
   - API Key (identifica merchant)
   - Dominio de origen (debe coincidir con merchant.domain)
   - Voucher y code (existen y son válidos)
   - Saldo suficiente
6. Si todo es válido:
   - Se descuenta el balance del voucher
   - Se crea Payment con status='approved'
   - Se retorna éxito al widget
7. Widget muestra éxito y se cierra
8. Host muestra mensaje de confirmación

## Consideraciones de Escalabilidad

### Elección de PostgreSQL: Justificación Técnica

#### Requisitos del Challenge

Según el contexto del challenge, el sistema debe soportar:
- **Miles de merchants** (e-commerces integrados)
- **Cientos de miles de usos de vouchers por día** (aproximadamente 100,000-500,000 transacciones diarias)
- **€10M MRR** (Monthly Recurring Revenue), lo que implica un volumen de transacciones muy alto

#### ¿Por qué PostgreSQL?

**1. ACID y Consistencia de Datos**

En un sistema de pagos, la integridad de los datos es crítica:
- **Transacciones atómicas**: Cuando se procesa un pago, necesitamos asegurar que el descuento del balance del voucher y la creación del registro de pago ocurran como una operación atómica. PostgreSQL garantiza esto con transacciones [ACID](https://www.postgresql.org/docs/current/transaction-iso.html).
- **Integridad referencial**: Las relaciones entre Merchants, Vouchers y Payments deben mantenerse consistentes. PostgreSQL [foreign keys](https://www.postgresql.org/docs/current/ddl-constraints.html#DDL-CONSTRAINTS-FK) automáticamente.
- **Sin pérdida de datos**: En caso de fallo, PostgreSQL garantiza que no se pierdan datos parciales ([durabilidad](https://www.postgresql.org/docs/current/wal-intro.html)).

**2. Rendimiento para Alto Volumen**

- **Índices avanzados**: PostgreSQL soporta índices, lo que permite optimizar consultas complejas. Para nuestro caso:
  - Índice en `voucher_code` para búsquedas rápidas de vouchers
  - Índice compuesto en `(merchant, status, created_at)` para consultas de pagos por merchant
  - Índice en `order_id` para búsquedas de pedidos específicos
- **Consultas optimizadas**: El [query planner](https://www.postgresql.org/docs/current/planner-optimizer.html) de PostgreSQL es muy sofisticado y puede optimizar consultas complejas automáticamente.
- **Concurrencia**: PostgreSQL maneja muy bien múltiples conexiones concurrentes con [MVCC (Multi-Version Concurrency Control)](https://www.postgresql.org/docs/current/mvcc.html).

**3. Escalabilidad Vertical y Horizontal**

- **Escalado vertical**: PostgreSQL puede aprovechar eficientemente más CPU, RAM y almacenamiento SSD.
- **Escalado horizontal**: Con PostgreSQL se pueden implementar réplicas de lectura, [streaming replication](https://www.postgresql.org/docs/current/warm-standby.html#STREAMING-REPLICATION), y [particionamiento de tablas](https://www.postgresql.org/docs/current/ddl-partitioning.html).

**4. Características Avanzadas**

- **Full-text search**: Útil para búsquedas en logs o historial de transacciones. Ver [documentación de full-text search](https://www.postgresql.org/docs/current/textsearch.html).
- **JSON/JSONB**: Permite almacenar metadata flexible sin sacrificar rendimiento. Ver [tipos JSON](https://www.postgresql.org/docs/current/datatype-json.html).
- **Particionamiento nativo**: Para tablas de Payments que crecerán exponencialmente, podemos particionar por fecha (ej: una partición por mes). Ver [particionamiento](https://www.postgresql.org/docs/current/ddl-partitioning.html).
- **Materialized views**: Para reportes y analytics sin impactar el rendimiento de las transacciones. Ver [materialized views](https://www.postgresql.org/docs/current/sql-creatematerializedview.html).

**5. Ecosistema y Madurez**

- **Django ORM**: Integración nativa y madura con Django.
- **Herramientas de monitoreo**: [pg_stat_statements](https://www.postgresql.org/docs/current/pgstatstatements.html), pgAdmin, herramientas de terceros.
- **Comunidad y soporte**: Amplia comunidad, documentación excelente, y soporte empresarial disponible.

#### Capacidad Estimada de PostgreSQL

Con una configuración adecuada (16-32 GB RAM, SSD, índices optimizados), PostgreSQL puede manejar:
- **100,000-500,000 transacciones/día** sin problemas
- **Picos de 1,000-5,000 transacciones/segundo** con optimizaciones
- **Miles de merchants** con consultas eficientes gracias a índices

**Colas de Mensajería para Procesamiento Asíncrono:**

Cuando el volumen es muy alto, algunas operaciones pueden hacerse asíncronas:

**RabbitMQ o Apache Kafka:**
- **Procesamiento de pagos**: El API recibe la petición, valida rápidamente, y encola el procesamiento real
- **Notificaciones**: Webhooks a e-commerces se envían de forma asíncrona
- **Logging y auditoría**: Los logs se escriben de forma asíncrona para no bloquear transacciones
- **Reportes**: Generación de reportes en background

**Arquitectura con Colas:**
```
Widget → API → Validación Rápida → RabbitMQ/Kafka
                                    ↓
                            Workers (Celery)
                                    ↓
                    PostgreSQL + Notificaciones
```

**Ventajas:**
- API responde más rápido (solo valida y encola)
- Procesamiento paralelo con múltiples workers
- Resiliencia: si un worker falla, el mensaje se reintenta
- Escalabilidad: añadir más workers según carga

**Caché Redis con el balance de un voucher:**

- Caché de vouchers activos (con invalidación cuando se actualiza balance)

### API

- Django REST Framework con serialización eficiente
- Validación temprana para rechazar peticiones inválidas rápidamente
- Logging estructurado para debugging

### Widget

- Código minificado y compilado con Vite
- CSS separado para caching
- Sin dependencias externas pesadas

### Datos de Prueba

El sistema incluye un comando de management para crear datos iniciales:
- Merchant: MyCustomShop (localhost:3002)
- Vouchers de ejemplo con diferentes balances
- Superusuario: Eilix / admin123

### Validaciones Implementadas

- Validación de API Key
- Validación de dominio
- Validación de formato de voucher y code
- Validación de existencia de voucher
- Validación de code correcto
- Validación de voucher activo
- Validación de voucher no expirado
- Validación de saldo suficiente

## Limitaciones Conocidas

1. **API Key en Frontend**: Expuesta en JavaScript (mitigada con validación de dominio aunque sigue sin ser seguro), quizás una clave asincrona, una vez implementé stripe, si me hubiera dado tiempo a revisarlo podría dar una respuesta mejor.

2. **Security Codes en Texto Plano**: Deberían hashearse en producción

3. **Sin Rate Limiting**: No hay protección contra fuerza bruta (se habría implementado Fail2Ban)

4. **Host Estático**: No permite implementar Payment Intent Tokens sin backend adicional

5. **Sin Webhooks**: No hay notificaciones asíncronas al e-commerce

6. **Sin Tests Automatizados**: No se incluyeron tests unitarios ni de integración por limitación de tiempo

## Conclusiones

- Widget embebible funcional
- Host de ejemplo que demuestra la integración
- Backend Django con registro de transacciones
- Sistema demostrable para audiencias técnicas y no técnicas

Las decisiones técnicas tomadas priorizaron:
- Simplicidad y claridad para demostración
- Funcionalidad core sobre características avanzadas
- Seguridad básica suficiente para el contexto del challenge

Para producción, se requerirían las mejoras de seguridad mencionadas, especialmente el sistema de Payment Intent Tokens y rate limiting/Fail2Ban.