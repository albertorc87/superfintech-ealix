# SuperPayment Widget

Widget embebible para procesar pagos con voucher y code.

## Desarrollo

```bash
# Instalar dependencias
npm install

# Modo desarrollo
npm run dev

# Build para producción
npm run build

# Preview del build
npm run preview
```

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

