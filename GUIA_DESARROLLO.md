# Guía de Desarrollo - SuperPayment

## Estructura del Proyecto

El proyecto se organizará en tres componentes principales, cada uno en su propia carpeta:

```
superfintech-ealix/
├── docker-compose.yml
├── Dockerfile (si es necesario a nivel raíz)
├── widget/          # Componente frontend embebible
├── host/            # Sitio web que embebe el widget
└── api/             # Backend Django (Back office / servidor de vouchers)
```

## Arquitectura con Docker

### Docker Compose
Todo el proyecto estará containerizado usando `docker-compose.yml` para:
- Orquestar los tres servicios (widget, host, api)
- Gestionar la comunicación entre servicios
- Facilitar el desarrollo y despliegue
- Aislar dependencias

### Dockerfiles
Cada componente tendrá su propio Dockerfile o configuración Docker según sea necesario:
- **Widget**: Servidor estático o build de assets
- **Host**: Servidor web simple (puede ser estático o con servidor ligero)
- **API**: Aplicación Django con todas sus dependencias

## Pasos a Seguir

### Fase 1: Configuración Inicial
1. ✅ Crear estructura de carpetas (widget/, host/, api/)
2. ✅ Configurar docker-compose.yml con los tres servicios
3. ✅ Crear Dockerfiles para cada componente
4. ✅ Configurar redes Docker para comunicación entre servicios
5. ✅ Configurar variables de entorno

### Fase 2: Desarrollo del Widget
1. Crear componente frontend embebible
2. Implementar formulario con campos: voucher, code, submit
3. Implementar comunicación con API (POST request)
4. Manejar estados: loading, success, error
5. Implementar cierre del widget tras envío exitoso
6. Hacer el widget embebible vía script tag o iframe

### Fase 3: Desarrollo del Host
1. Crear página HTML básica
2. Implementar botón "Abrir Widget"
3. Integrar el widget (embed)
4. Manejar eventos del widget (cierre, confirmación)
5. Mostrar mensaje de confirmación tras cierre del widget

### Fase 4: Desarrollo de la API (Django)
1. Configurar proyecto Django
2. Crear modelo para almacenar transacciones (timestamp, voucher, code, order_id, order_value)
3. Crear endpoint POST para recibir datos del widget
4. Implementar validación de voucher/code
5. Crear endpoint GET para back office (listar transacciones)
6. Crear interfaz de administración o vista simple para ver registros

### Fase 5: Integración y Testing
1. Conectar widget con API
2. Probar flujo completo end-to-end
3. Validar comunicación entre servicios Docker
4. Testing de casos de éxito y error

## Seguridad

### Consideraciones Críticas

#### 1. Autenticación y Autorización
- **API Keys**: El widget debe autenticarse con la API usando API keys por comerciante
- **CORS**: Configurar CORS correctamente para permitir solo dominios autorizados
- **Rate Limiting**: Implementar límites de peticiones para prevenir abusos

#### 2. Protección de Datos Sensibles
- **HTTPS**: Todo el tráfico debe ser HTTPS (en producción)
- **Encriptación**: Los datos del voucher/code deben transmitirse encriptados
- **No almacenar codes en texto plano**: Los codes deben hashearse si se almacenan
- **Validación de entrada**: Sanitizar y validar todos los inputs del widget

#### 3. Seguridad del Widget
- **Content Security Policy (CSP)**: Implementar CSP para prevenir XSS
- **Iframe Sandbox**: Si se usa iframe, configurar atributos sandbox apropiados
- **Token CSRF**: Implementar protección CSRF en la API
- **Validación del origen**: Verificar que las peticiones vengan del widget legítimo

#### 4. Seguridad de la API
- **Validación de voucher/code**: Implementar lógica robusta de validación
- **Prevención de ataques**: 
  - SQL Injection: Usar ORM de Django (no SQL raw)
  - Brute Force: Rate limiting en intentos de validación
  - Timing attacks: Usar comparación constante de tiempo
- **Logging seguro**: No registrar codes completos, solo hashes o parciales
- **Secrets Management**: Usar variables de entorno para secrets, nunca hardcodear

#### 5. Seguridad en Docker
- **Imágenes base**: Usar imágenes oficiales y mantener actualizadas
- **Usuarios no-root**: Ejecutar contenedores con usuarios no privilegiados
- **Secrets en Docker**: Usar Docker secrets o variables de entorno seguras
- **Redes aisladas**: Configurar redes Docker para aislar servicios

## Escalabilidad

### Consideraciones para Escalar

#### 1. Arquitectura Horizontal
- **Load Balancing**: Preparar para múltiples instancias de cada servicio
- **Stateless Services**: Widget y Host deben ser stateless para escalar fácilmente
- **Base de datos**: Considerar read replicas para la API si crece el tráfico

#### 2. Performance
- **Caching**: 
  - Cache de validaciones de voucher/code (Redis/Memcached)
  - Cache de respuestas de API cuando sea apropiado
- **CDN**: Servir el widget desde CDN para reducir latencia
- **Compresión**: Habilitar gzip/brotli para assets estáticos
- **Lazy Loading**: Cargar el widget solo cuando se necesita

#### 3. Base de Datos
- **Índices**: Crear índices en campos de búsqueda frecuente (voucher, timestamp)
- **Particionamiento**: Considerar particionar tablas por fecha si hay muchos registros
- **Connection Pooling**: Configurar pool de conexiones en Django

#### 4. Monitoreo y Observabilidad
- **Logging**: Logging estructurado para debugging y análisis
- **Métricas**: Implementar métricas (tiempo de respuesta, tasa de error, etc.)
- **Health Checks**: Endpoints de health check para cada servicio
- **Alertas**: Sistema de alertas para errores críticos

#### 5. Escalabilidad del Widget
- **Bundle Size**: Minimizar el tamaño del bundle del widget
- **Code Splitting**: Si el widget crece, considerar code splitting
- **Versionado**: Sistema de versionado para actualizaciones sin romper integraciones

#### 6. Escalabilidad de la API
- **Async Processing**: Para operaciones pesadas, considerar colas (Celery, RabbitMQ)
- **Database Optimization**: 
  - Usar select_related/prefetch_related en Django ORM
  - Paginación en listados
- **API Versioning**: Preparar para versionado de API desde el inicio

## Cosas Importantes a Tener en Cuenta

### Desarrollo
1. **Código Limpio**: Mantener código legible y bien estructurado
2. **Documentación**: Comentar código complejo y documentar APIs
3. **Error Handling**: Manejar errores de forma elegante y mostrar mensajes claros
4. **Testing**: Aunque sea un demo, considerar casos básicos de prueba

### Comunicación entre Servicios
1. **URLs de API**: Configurar URLs de API como variables de entorno
2. **Timeouts**: Configurar timeouts apropiados en las peticiones
3. **Retry Logic**: Implementar lógica de reintento para peticiones fallidas
4. **Formato de datos**: Establecer contrato claro de datos entre widget y API

### Variables de Entorno
Crear archivo `.env.example` con:
- URLs de servicios
- API keys
- Configuración de base de datos
- Configuración de CORS
- Secrets y tokens

### Docker
1. **Multi-stage builds**: Usar multi-stage builds para optimizar imágenes
2. **.dockerignore**: Crear .dockerignore para excluir archivos innecesarios
3. **Volumes**: Configurar volumes para desarrollo (hot reload)
4. **Healthchecks**: Definir healthchecks en docker-compose

### UX/UI
1. **Loading States**: Mostrar estados de carga durante peticiones
2. **Error Messages**: Mensajes de error claros y útiles
3. **Responsive**: El widget debe ser responsive
4. **Accesibilidad**: Considerar accesibilidad básica (ARIA labels, keyboard navigation)

### Integración Futura
1. **API RESTful**: Diseñar API siguiendo principios REST
2. **Webhooks**: Considerar webhooks para notificar al e-commerce
3. **SDK**: Preparar estructura para posible SDK futuro
4. **Documentación API**: Documentar endpoints para futuros desarrolladores

## Stack Tecnológico Sugerido

### Widget
- **Vanilla JS** o **React/Vue** (ligero)
- **CSS** (puede ser CSS modules o styled-components si se usa framework)
- Build tool: **Webpack** o **Vite** (si se usa framework)

### Host
- **HTML/CSS/JS** simple o framework ligero
- Servidor: **Nginx** o servidor estático simple

### API
- **Django** + **Django REST Framework**
- **PostgreSQL** o **SQLite** (para demo)
- **Redis** (opcional, para cache)

### Docker
- **docker-compose** para orquestación
- Imágenes base oficiales (node, python, nginx)

## Próximos Pasos

Una vez completada esta guía, procederemos a:
1. Crear la estructura de carpetas
2. Configurar docker-compose.yml
3. Desarrollar cada componente siguiendo esta guía

