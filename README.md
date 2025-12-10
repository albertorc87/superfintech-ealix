# SuperFintech - SuperPayment Challenge

Sistema de pago con widget embebible, host de ejemplo y API Django.

## 🚀 Inicio Rápido

### Requisitos Previos

- Docker y Docker Compose instalados
- Node.js y npm (para compilar el widget si es necesario)

### 1. Compilar el Widget

```bash
cd widget-superfintech
npm install
npm run build
cd ..
```

### 2. Configurar Variables de Entorno

Copia el archivo de ejemplo y crea tu archivo `.env`:

```bash
cp api-superfintech\superfintech_api\.env.example api-superfintech\superfintech_api\.env
```

Edita el archivo `.env` con tus valores si es necesario (por defecto funcionará con los valores del ejemplo).

### 3. Levantar los Servicios

```bash
# Opción 1: Con Docker Compose directamente
docker-compose up --build

# Opción 2: Con Makefile (recomendado)
make up-build
```

### 4. Inicializar la Base de Datos

Una vez que los contenedores estén corriendo:

**Opción A: Usando Makefile (Windows/Linux/Mac)**
```bash
make reset-db
```

**Opción B: Usando Docker Compose directamente**
```bash
docker-compose exec api python manage.py reset_db --no-input
```

Este comando:
- Limpia la base de datos
- Ejecuta las migraciones
- Crea el superusuario (Eilix / admin123)
- Inserta datos iniciales (merchant MyCustomShop y vouchers de ejemplo)

### 5. Acceder a la Aplicación

- **Host (Checkout)**: http://localhost:3002
- **API**: http://localhost:8000
- **Admin Django**: http://localhost:8000/admin/
- **Widget**: http://localhost:3001

## 🔐 Credenciales de Prueba

### Django Admin
- **Usuario**: `Eilix`
- **Contraseña**: `admin123`

### Vouchers de Ejemplo

Después de ejecutar `reset-db`, se crean automáticamente estos vouchers:

| Voucher Code | Code | Balance |
|--------------|------|---------|
| VCH-2024-ABC123 | 1234 | €500.00 |
| VCH-2024-XYZ789 | 5678 | €200.00 |
| VCH-2024-DEMO001 | 0000 | €1000.00 |

### Merchant (MyCustomShop)

- **Nombre**: MyCustomShop
- **Dominio**: localhost:3002
- **API Key**: Se genera automáticamente y se muestra en la consola al ejecutar `make init-data` o `make reset-db`

**⚠️ IMPORTANTE**: Debes copiar la API key y configurarla en `host-mycustomshop/app.js`:
```javascript
const ORDER_CONFIG = {
    // ...
    apiKey: 'tu_api_key_aqui'  // Pega la API key aquí
};
```

**🔒 Seguridad**: El sistema valida tanto la API key como el dominio de origen. El navegador automáticamente envía el header `Origin` con el dominio desde el que se hace la petición (localhost:3002), que debe coincidir con el dominio registrado del merchant.

## 🔌 Integración del Widget en tu Web

### Paso 1: Incluir el Script del Widget

Añade el script del widget en tu HTML antes del cierre de `</body>`:

```html
<!-- Widget SuperPayment -->
<script src="http://localhost:3001/superpayment-widget.iife.js"></script>
<!-- Tu script de inicialización -->
<script src="tu-script.js"></script>
```

**Nota**: En producción, reemplaza `http://localhost:3001` con la URL de tu CDN o servidor donde esté alojado el widget.

### Paso 2: Crear un Contenedor para el Widget

Añade un contenedor en tu HTML donde se renderizará el widget:

```html
<body>
    <!-- Tu contenido -->
    
    <!-- Contenedor para el widget (puede estar vacío, el widget lo creará) -->
    <div id="superpayment-widget-container"></div>
    
    <!-- Scripts al final -->
    <script src="http://localhost:3001/superpayment-widget.iife.js"></script>
    <script src="tu-script.js"></script>
</body>
```

### Paso 3: Inicializar el Widget

En tu JavaScript, inicializa el widget cuando la página esté lista:

```javascript
// Esperar a que el DOM esté listo
document.addEventListener('DOMContentLoaded', () => {
    // Verificar que el widget esté cargado
    if (typeof window.SuperPaymentWidget === 'undefined') {
        console.error('SuperPayment Widget no está cargado');
        return;
    }

    // Inicializar el widget
    const widget = window.SuperPaymentWidget.init({
        containerId: 'superpayment-widget-container',  // ID del contenedor
        apiUrl: 'http://localhost:8000/api',          // URL de la API
        apiKey: 'tu_api_key_aqui',                     // ⚠️ OBLIGATORIO: API key del merchant
        orderId: 'ORD-2024-001',                        // ID del pedido
        orderValue: 104.99,                             // Valor total del pedido
        
        // Callbacks opcionales
        onSuccess: (data) => {
            console.log('Pago exitoso:', data);
            // Redirigir a página de confirmación, mostrar mensaje, etc.
            alert('¡Pago procesado exitosamente!');
        },
        onError: (error) => {
            console.error('Error en el pago:', error);
            // Manejar el error
        },
        onClose: () => {
            console.log('Widget cerrado');
            // Acciones cuando el usuario cierra el widget
        }
    });

    // Abrir el widget (por ejemplo, al hacer clic en un botón)
    document.getElementById('btn-pagar').addEventListener('click', () => {
        widget.open();
    });
});
```

### Opciones de Configuración

| Parámetro | Tipo | Requerido | Descripción |
|-----------|------|-----------|-------------|
| `containerId` | string | No | ID del contenedor HTML (default: `'superpayment-widget-container'`) |
| `apiUrl` | string | No | URL base de la API (default: `'http://localhost:8000/api'`) |
| `apiKey` | string | **Sí** | API key del merchant (obligatoria) |
| `orderId` | string | No | ID único del pedido |
| `orderValue` | number | No | Valor total del pedido |
| `onSuccess` | function | No | Callback cuando el pago es exitoso |
| `onError` | function | No | Callback cuando hay un error |
| `onClose` | function | No | Callback cuando el widget se cierra |

### Ejemplo Completo

```html
<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <title>Mi Tienda - Checkout</title>
</head>
<body>
    <h1>Checkout</h1>
    <p>Total: €104.99</p>
    <button id="btn-pagar">Pagar con SuperPayment</button>
    
    <!-- Contenedor del widget -->
    <div id="superpayment-widget-container"></div>
    
    <!-- Scripts -->
    <script src="http://localhost:3001/superpayment-widget.iife.js"></script>
    <script>
        document.addEventListener('DOMContentLoaded', () => {
            if (typeof window.SuperPaymentWidget === 'undefined') {
                console.error('Widget no cargado');
                return;
            }

            const widget = window.SuperPaymentWidget.init({
                containerId: 'superpayment-widget-container',
                apiUrl: 'http://localhost:8000/api',
                apiKey: 'tu_api_key_aqui',  // ⚠️ Obtén esta key desde Django Admin
                orderId: 'ORD-' + Date.now(),
                orderValue: 104.99,
                onSuccess: (data) => {
                    console.log('Pago exitoso:', data);
                    window.location.href = '/confirmacion';
                },
                onError: (error) => {
                    console.error('Error:', error);
                    alert('Error al procesar el pago');
                }
            });

            document.getElementById('btn-pagar').addEventListener('click', () => {
                widget.open();
            });
        });
    </script>
</body>
</html>
```

### Métodos del Widget

Una vez inicializado, puedes usar estos métodos:

```javascript
const widget = window.SuperPaymentWidget.init({ /* opciones */ });

// Abrir el widget
widget.open();

// Cerrar el widget
widget.close();
```

### Requisitos de Seguridad

⚠️ **IMPORTANTE**: 

1. **API Key**: Debes obtener tu API key desde Django Admin y configurarla en tu código
2. **Dominio**: Tu dominio debe estar registrado en el sistema como merchant
3. **CORS**: El dominio desde el que cargas el widget debe estar permitido en la configuración CORS de la API
4. **HTTPS en Producción**: En producción, usa HTTPS para todas las conexiones

### Ejemplo con Framework (React/Vue/Angular)

El widget funciona con cualquier framework. Solo necesitas:

1. Cargar el script del widget
2. Inicializar cuando el componente esté montado
3. Usar los callbacks para manejar eventos

**Ejemplo React:**
```jsx
import { useEffect, useRef } from 'react';

function Checkout() {
    const widgetRef = useRef(null);

    useEffect(() => {
        if (window.SuperPaymentWidget && !widgetRef.current) {
            widgetRef.current = window.SuperPaymentWidget.init({
                containerId: 'superpayment-widget-container',
                apiUrl: 'http://localhost:8000/api',
                apiKey: 'tu_api_key',
                orderId: 'ORD-001',
                orderValue: 104.99,
                onSuccess: (data) => {
                    console.log('Pago exitoso:', data);
                }
            });
        }
    }, []);

    return (
        <div>
            <button onClick={() => widgetRef.current?.open()}>
                Pagar
            </button>
            <div id="superpayment-widget-container"></div>
        </div>
    );
}
```

## 📡 API Endpoints

### Base URL
```
http://localhost:8000/api/v1
```

### Autenticación y Seguridad

La API utiliza **doble validación de seguridad**:

1. **API Key** (obligatoria): Envía la API key en el header:
   ```
   X-API-Key: <tu_api_key>
   ```

2. **Validación de Dominio** (obligatoria): El dominio desde el que se hace la petición debe coincidir exactamente con el dominio registrado del merchant. Se valida automáticamente desde los headers `Origin` o `Referer`.

3. **CORS Estricto**: Solo se permiten peticiones desde dominios registrados y autorizados en la configuración.

**⚠️ IMPORTANTE**: 
- La API key es **OBLIGATORIA** para todos los endpoints de creación de pagos
- El dominio de origen debe coincidir exactamente con el registrado en el merchant (ej: `localhost:3002`)
- Las peticiones desde dominios no autorizados serán rechazadas con error 403
- CORS está configurado de forma estricta para mayor seguridad

---

### 1. Crear Pago (POST)

Procesa un pago desde el widget.

**Endpoint**: `POST /api/v1/payments/`

**Headers** (requerido):
```
X-API-Key: <api_key_del_merchant>
Content-Type: application/json
Origin: <dominio_registrado_del_merchant>  # Se valida automáticamente
```

**⚠️ Seguridad**: 
- La API key identifica al merchant
- El dominio (Origin/Referer) debe coincidir con el registrado en el merchant
- Ambas validaciones son obligatorias

**Body**:
```json
{
    "voucher": "VCH-2024-ABC123",
    "code": "1234",
    "order_id": "ORD-2024-001",
    "order_value": 104.99
}
```

**Parámetros**:
- `voucher` (string, requerido): Código del voucher
- `code` (string, requerido): Código de seguridad del voucher
- `order_id` (string, requerido): ID del pedido del e-commerce
- `order_value` (decimal, requerido): Valor del pedido (debe ser > 0)

**⚠️ La API key es obligatoria** y debe enviarse en el header `X-API-Key`.

**Respuesta Exitosa** (201):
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

**Respuesta Error - API Key faltante** (401):
```json
{
    "success": false,
    "error": "API Key requerida. Envía la API key en el header X-API-Key",
    "status": "rejected"
}
```

**Respuesta Error - Validación** (400):
```json
{
    "success": false,
    "error": "Voucher inválido: debe tener al menos 5 caracteres",
    "status": "rejected",
    "payment_id": 1
}
```

---

### 2. Listar Pagos (GET)

Lista todos los pagos (requiere autenticación de admin).

**Endpoint**: `GET /api/v1/payments/`

**Autenticación**: Requiere sesión de Django Admin (login en `/admin/`)

**Query Parameters** (todos opcionales):
- `merchant_id`: Filtrar por ID de merchant
- `status`: Filtrar por estado (pending, approved, rejected, failed)
- `date_from`: Fecha desde (formato: YYYY-MM-DD)
- `date_to`: Fecha hasta (formato: YYYY-MM-DD)
- `search`: Buscar por order_id o voucher_code
- `ordering`: Ordenar por campo (ej: `-created_at`, `order_value`)
- `page`: Número de página (paginación)
- `page_size`: Tamaño de página (default: 50)

**Ejemplo**:
```
GET /api/v1/payments/?status=approved&date_from=2024-12-01&ordering=-created_at
```

**Respuesta** (200):
```json
{
    "count": 150,
    "next": "http://localhost:8000/api/v1/payments/?page=2",
    "previous": null,
    "results": [
        {
            "id": 1,
            "merchant": {
                "id": 1,
                "name": "MyCustomShop",
                "domain": "localhost:3002",
                "is_active": true,
                "created_at": "2024-12-10T10:00:00Z"
            },
            "order_id": "ORD-2024-001",
            "order_value": "104.99",
            "voucher_code_display": "VCH-2024***",
            "status": "approved",
            "error_message": null,
            "created_at": "2024-12-10T10:30:00Z",
            "updated_at": "2024-12-10T10:30:01Z",
            "ip_address": "127.0.0.1"
        }
    ]
}
```

---

### 3. Detalle de Pago (GET)

Obtiene los detalles de un pago específico.

**Endpoint**: `GET /api/v1/payments/{id}/`

**Autenticación**: Requiere sesión de Django Admin

**Respuesta** (200):
```json
{
    "id": 1,
    "merchant": {
        "id": 1,
        "name": "MyCustomShop",
        "domain": "localhost:3002"
    },
    "order_id": "ORD-2024-001",
    "order_value": "104.99",
    "voucher_code_display": "VCH-2024***",
    "status": "approved",
    "created_at": "2024-12-10T10:30:00Z",
    "updated_at": "2024-12-10T10:30:01Z"
}
```

---

## 🗄️ Estructura del Proyecto

```
superfintech-ealix/
├── docker-compose.yml          # Orquestación de todos los servicios
├── .env.example                # Variables de entorno de ejemplo
├── Makefile                    # Comandos útiles para desarrollo
├── api-superfintech/           # Backend Django (API)
│   ├── core/
│   │   ├── merchants/         # App para Merchants
│   │   ├── vouchers/          # App para Vouchers
│   │   └── payments/          # App para Payments (con API)
│   └── superfintech_api/      # Configuración Django
├── widget-superfintech/        # Widget embebible (Vanilla JS + Vite)
└── host-mycustomshop/          # Host de ejemplo (HTML/CSS/JS)
```

## 🐳 Servicios Docker

### Base de Datos (PostgreSQL)
- **Puerto**: 5432
- **Base de datos**: `superfintech_db`
- **Usuario**: `superfintech_user`
- **Contraseña**: `superfintech_pass`

### API Django
- **Puerto**: 8000
- **URL interna**: `http://api:8000` (desde otros contenedores)
- **URL externa**: `http://localhost:8000` (desde el navegador)

### Widget
- **Puerto**: 3001
- **URL externa**: `http://localhost:3001` (desde el navegador)

### Host
- **Puerto**: 3002
- **URL externa**: `http://localhost:3002` (desde el navegador)

## 🛠️ Comandos Útiles

### Makefile

```bash
# Ver todos los comandos disponibles
make help

# Levantar servicios
make up              # Sin rebuild
make up-build        # Con rebuild

# Detener servicios
make down

# Entrar al bash de la API
make bash

# Ejecutar migraciones
make migrate

# Reset completo de BD
make reset-db

# Crear datos iniciales
make init-data

# Ver logs
make logs            # Todos los servicios
make logs-api        # Solo API
```

### Docker Compose

```bash
# Levantar servicios
docker-compose up -d

# Ver logs
docker-compose logs -f api

# Ejecutar comandos
docker-compose exec api python manage.py migrate
docker-compose exec api python manage.py reset_db --no-input
```

## 📝 Notas sobre Vouchers

### Validación

Para el demo, la validación de vouchers es simple:
- El voucher debe tener al menos 5 caracteres
- El code debe tener entre 4 y 20 caracteres
- Si el voucher existe en la BD, se valida que esté activo y no expirado
- Si no existe en la BD, se acepta cualquier combinación válida (para demo)

### Vouchers en Base de Datos

Los vouchers almacenados en la BD tienen:
- `voucher_code`: Código único del voucher
- `security_code`: Code asociado (almacenado en texto plano para demo)
- `balance`: Saldo disponible
- `is_active`: Si está activo
- `expires_at`: Fecha de expiración (opcional)

## 🔒 Seguridad

- **API Keys**: Cada merchant tiene una API key única generada automáticamente
- **Validación de Dominio**: La API valida que el dominio del merchant esté registrado
- **CORS**: Configurado para permitir peticiones desde localhost:3001 y localhost:3002
- **Voucher Codes**: Se ocultan parcialmente en las respuestas de la API (ej: "VCH-2024***")

## 🧪 Testing

### Probar el Flujo Completo

1. Accede a http://localhost:3002
2. Haz clic en "Pagar con SuperPayment"
3. Ingresa un voucher y code de los ejemplos:
   - Voucher: `VCH-2024-ABC123`
   - Code: `1234`
4. Haz clic en "Enviar"
5. Verifica el pago en Django Admin: http://localhost:8000/admin/

### Obtener y Configurar API Key

**Opción 1: Desde Django Admin**
1. Accede a Django Admin: http://localhost:8000/admin/
2. Login con: Eilix / admin123
3. Ve a "Merchants"
4. Abre "MyCustomShop"
5. Copia la API Key
6. Configúrala en `host-mycustomshop/app.js`:
   ```javascript
   const ORDER_CONFIG = {
       // ...
       apiKey: 'tu_api_key_aqui'
   };
   ```

**Opción 2: Desde la Consola**
Al ejecutar `make init-data` o `make reset-db`, la API key se muestra en la consola.

**Configurar en el Host:**
Edita `host-mycustomshop/app.js` y actualiza:
```javascript
const ORDER_CONFIG = {
    orderId: 'ORD-2024-' + Date.now(),
    orderValue: 104.99,
    apiUrl: getApiUrl(),
    apiKey: 'tu_api_key_aqui'  // ⚠️ OBLIGATORIO
};
```

## 🐛 Troubleshooting

### El widget no carga
- Asegúrate de que el widget esté compilado: `cd widget-superfintech && npm run build`
- Verifica que el contenedor del widget esté corriendo: `docker-compose ps`

### La API no se conecta a la base de datos
- Verifica que PostgreSQL esté saludable: `docker-compose ps db`
- Revisa los logs: `docker-compose logs db`

### No se detectan cambios en los modelos
- Asegúrate de que las apps estén en `INSTALLED_APPS` con el prefijo `core.`
- Ejecuta: `python manage.py makemigrations`

### Error "No changes detected"
- Verifica que los modelos estén en archivos `models.py` en la raíz de cada app
- Asegúrate de que las apps estén correctamente configuradas en `apps.py`

## 📚 Documentación Adicional

- [Guía de Desarrollo](GUIA_DESARROLLO.md) - Guía detallada del proyecto
- [Propuesta de API](PROPUESTA_API.md) - Diseño de la API
- [Contexto del Challenge](Context.md) - Requisitos del desafío
