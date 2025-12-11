# MyCustomShop - Host Demo

Página de checkout de ejemplo que integra el widget de SuperPayment.

## Estructura

- `index.html` - Página principal del checkout
- `styles.css` - Estilos de la página
- `app.js` - Lógica de integración con el widget

## Uso

1. Asegúrate de que el widget esté compilado:
   ```bash
   cd ../widget-superfintech
   npm run build
   ```

2. Accede a `http://localhost:3002`

## Características

- Checkout de ejemplo con datos prellenados
- Resumen del pedido
- Información del cliente (preestablecida)
- Botón "Pagar con SuperPayment" que abre el widget
- Mensaje de confirmación tras el pago exitoso

## Configuración

Puedes modificar la configuración del pedido en `app.js`:

```javascript
const ORDER_CONFIG = {
    orderId: 'ORD-2024-001',
    orderValue: 104.99,
    apiUrl: 'http://localhost:8000/api'
};
```

## Notas

- El widget debe estar compilado y disponible en `../widget-superfintech/dist/`
- La API debe estar corriendo en la URL configurada