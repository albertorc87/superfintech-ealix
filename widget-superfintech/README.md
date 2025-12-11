# SuperPayment Widget

Widget embebible para procesar pagos con voucher y code.

## Desarrollo

```bash
# Instalar dependencias
npm install

# Modo desarrollo (servidor de desarrollo con hot reload)
# Abre http://localhost:3000 para probar el widget
npm run dev

# Build para producción
npm run build

# Build en modo watch (recompila automáticamente al cambiar archivos)
npm run build:watch

# Preview del build
npm run preview
```

**Nota importante**: 
- El servidor de desarrollo de Vite corre en el puerto **3000** (http://localhost:3000)
- El puerto **3001** es para el contenedor Docker que sirve los archivos compilados desde `dist/`
- Para desarrollo local, usa `npm run dev` y accede a http://localhost:3000

## Uso

### Como módulo ES6

```javascript
import { initSuperPaymentWidget } from './dist/superpayment-widget.es.js';

const widget = initSuperPaymentWidget({
  containerId: 'my-container',
  apiUrl: 'http://localhost:8000/api',
  orderId: 'ORDER-123',
  orderValue: 99.99,
  onSuccess: (data) => {
    console.log('Pago exitoso:', data);
  },
  onError: (error) => {
    console.error('Error:', error);
  },
  onClose: () => {
    console.log('Widget cerrado');
  }
});

widget.open();
```

### Como script global

```html
<script src="./dist/superpayment-widget.iife.js"></script>
<script>
  const widget = SuperPaymentWidget.init({
    containerId: 'widget-container',
    apiUrl: 'http://localhost:8000/api',
    orderId: 'ORDER-123',
    orderValue: 99.99,
    onSuccess: (data) => {
      console.log('Pago exitoso:', data);
    }
  });
  
  widget.open();
</script>
```

## Opciones

- `containerId`: ID del contenedor donde se renderizará el widget
- `apiUrl`: URL base de la API
- `orderId`: ID del pedido (opcional)
- `orderValue`: Valor del pedido (opcional)
- `onSuccess`: Callback cuando el pago es exitoso
- `onError`: Callback cuando hay un error
- `onClose`: Callback cuando se cierra el widget

