# Tech Challenge
Thank you for taking the time to tackle this tech challenge. It will help us get to know each other better.

## Context
You are the CTO of SuperFintech, developing an innovative payment method for e-commerce called SuperPayment. SuperPayment must:

Appear as a payment option in e-commerce checkouts so shoppers can choose it.
Be simple for e-commerce sites to integrate, enabling sales to secure quick trials.
Adapt easily to varied platforms (Shopify, Prestashop, Magento, custom platforms, etc.).
Increase conversion (reduce checkout abandonment).
Ideal “Buy with SuperPayment” flow:

### Shopper proceeds to e-commerce checkout.
E-commerce shows payment options, including SuperPayment.
Shopper selects SuperPayment.
SuperPayment widget appears with inputs: voucher, code, and a submit button.
Shopper enters voucher and code, then submits.
SuperFintech receives:
E-commerce order ID
Order value
Voucher
Code

### SuperFintech authorizes the order if voucher/code is valid; otherwise denies.
E-commerce shows confirmation or failure accordingly.

### The Challenge
The challenge has two parts: coding and system design.

1) Coding Challenge
Build a demo-able, wireframe-style version of the use case in three parts:

Widget: frontend component embeddable on any website.
Host: basic website embedding the widget.
Back office / voucher server: Django app showing records created via the widget.
Use case to implement:

Host renders an “Open Widget” button.
User clicks the button; widget renders with voucher, code, and submit.
User fills voucher and code, clicks submit.
Widget closes.
Host renders a confirmation message.
Back office shows a new record with timestamp, voucher, and code.

2) Design Challenge
Invent a one-sentence business model for SuperPayment explaining the money flow to profitability. Design a minimal systems architecture for thousands of merchants and hundreds of thousands of voucher uses per day. Make it convincing for CEO, CFO, and COO that these components plus external integrations could achieve €10M MRR.

Specify in detail:

What must be integrated into the e-commerce platform.
Which APIs are required for that integration.
Platforms & frameworks:

What tech to use and what to avoid, and why.
Show solutions with diagrams and/or text explanations.
Evaluation Criteria
We want to see that you:

Solve for business needs.
Scope for scale with appropriate tech for the domain.
Address non-functional requirements (security, cost, maintenance, scalability).
Propose an architecture that can evolve without over- or under-engineering.
Maintain reasonable software development standards.
Considerations
Information is incomplete; pick a reasonable interpretation and proceed.
The solution should be demoable to both tech and non-tech audiences; show it live and walk through the code.
Use AI where it saves time or improves results, but be ready to explain and defend everything in the final solution.
Spend no more than 4 hours; the goal is to learn about you. Rough diagrams and ugly UIs are acceptable if understandable.

---

## Explicación en Castellano

### Contexto General
Eres el CTO de SuperFintech y estás desarrollando un método de pago innovador para e-commerce llamado SuperPayment. Este método de pago debe:

- Aparecer como opción de pago en los checkouts de e-commerce para que los compradores puedan elegirlo.
- Ser simple de integrar para los sitios de e-commerce, permitiendo que las ventas consigan pruebas rápidas.
- Adaptarse fácilmente a diferentes plataformas (Shopify, Prestashop, Magento, plataformas personalizadas, etc.).
- Aumentar la conversión (reducir el abandono del checkout).

### Flujo Ideal "Comprar con SuperPayment"
1. El comprador procede al checkout del e-commerce.
2. El e-commerce muestra las opciones de pago, incluyendo SuperPayment.
3. El comprador selecciona SuperPayment.
4. Aparece el widget de SuperPayment con campos de entrada: voucher, code, y un botón de envío.
5. El comprador introduce el voucher y el code, luego envía.
6. SuperFintech recibe:
   - ID de pedido del e-commerce
   - Valor del pedido
   - Voucher
   - Code
7. SuperFintech autoriza el pedido si el voucher/code es válido; de lo contrario, lo deniega.
8. El e-commerce muestra confirmación o fallo según corresponda.

### ¿Qué son el Voucher y el Code?

**Voucher (Vale/Cupón):**
El voucher es un identificador único que representa un vale de pago o cupón prepago. Es similar a un número de tarjeta de regalo o un código de cupón de descuento, pero en este caso funciona como método de pago principal. El voucher identifica de forma única una cuenta o saldo disponible que el usuario puede utilizar para realizar pagos. Por ejemplo, podría ser un código alfanumérico como "VCH-2024-ABC123" o un número de serie como "9876543210".

**Code (Código de Seguridad/PIN):**
El code es un código de seguridad o PIN (Personal Identification Number) asociado al voucher. Funciona como una capa adicional de autenticación para verificar que la persona que intenta usar el voucher es realmente su propietario legítimo. Es similar al CVV de una tarjeta de crédito o al PIN de una tarjeta de débito. Por ejemplo, podría ser un código numérico de 4-6 dígitos como "1234" o "567890".

**Relación entre Voucher y Code:**
- Cada voucher tiene un code asociado único.
- Ambos son necesarios para autorizar un pago.
- El sistema de SuperFintech valida que el par voucher+code sea correcto y que el voucher tenga saldo suficiente antes de autorizar el pago.
- Esta doble autenticación aumenta la seguridad y previene el uso no autorizado de vouchers.

### El Desafío
El desafío tiene dos partes: programación y diseño de sistema.

**1) Desafío de Programación**
Construir una versión demostrable, estilo wireframe, del caso de uso en tres partes:

- **Widget**: componente frontend embebible en cualquier sitio web.
- **Host**: sitio web básico que embebe el widget.
- **Back office / servidor de vouchers**: aplicación Django que muestra los registros creados a través del widget.

**Caso de uso a implementar:**
1. El Host renderiza un botón "Abrir Widget".
2. El usuario hace clic en el botón; el widget se renderiza con campos para voucher, code y submit.
3. El usuario completa voucher y code, hace clic en submit.
4. El widget se cierra.
5. El Host renderiza un mensaje de confirmación.
6. El back office muestra un nuevo registro con timestamp, voucher y code.

**2) Desafío de Diseño**
Inventar un modelo de negocio de una frase para SuperPayment explicando el flujo de dinero hacia la rentabilidad. Diseñar una arquitectura de sistemas mínima para miles de comerciantes y cientos de miles de usos de vouchers por día. Hacerlo convincente para CEO, CFO y COO de que estos componentes más integraciones externas podrían alcanzar €10M MRR.

Especificar en detalle:
- Qué debe integrarse en la plataforma de e-commerce.
- Qué APIs se requieren para esa integración.
- Plataformas y frameworks: qué tecnología usar y qué evitar, y por qué.
- Mostrar soluciones con diagramas y/o explicaciones de texto.

### Criterios de Evaluación
Queremos ver que:
- Resuelves las necesidades del negocio.
- Diseñas para escalar con tecnología apropiada para el dominio.
- Abordas requisitos no funcionales (seguridad, costo, mantenimiento, escalabilidad).
- Propones una arquitectura que pueda evolucionar sin sobre-ingeniería ni sub-ingeniería.
- Mantienes estándares razonables de desarrollo de software.

### Consideraciones
- La información está incompleta; elige una interpretación razonable y procede.
- La solución debe ser demostrable tanto para audiencias técnicas como no técnicas; muéstrala en vivo y recorre el código.
- Usa IA donde ahorre tiempo o mejore resultados, pero prepárate para explicar y defender todo en la solución final.
- No dediques más de 4 horas; el objetivo es conocerte. Diagramas aproximados y UIs feas son aceptables si son comprensibles.