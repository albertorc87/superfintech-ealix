// Configuración del pedido
// La URL de la API se detecta automáticamente según el entorno
const getApiUrl = () => {
    // En Docker, desde el navegador usamos localhost
    // En desarrollo local también usamos localhost
    return window.location.hostname === 'localhost' || window.location.hostname === '127.0.0.1'
        ? 'http://localhost:8000/api'
        : `http://${window.location.hostname}:8000/api`;
};

// Configuración del pedido
// IMPORTANTE: La API key se obtiene del merchant después de registrarse
// Para pruebas, puedes obtenerla desde Django Admin o ejecutando create_initial_data
const ORDER_CONFIG = {
    orderId: 'ORD-2024-' + Date.now(),
    orderValue: 104.99,
    apiUrl: getApiUrl(),
    apiKey: '1bAI-2G3T793552mqTr2TXIITRT6wFrJj44sSehrF2Q'
};

// Referencias a elementos del DOM
const superpaymentBtn = document.getElementById('superpayment-btn');
const confirmationMessage = document.getElementById('confirmation-message');
const orderIdDisplay = document.getElementById('order-id-display');
const orderTotalDisplay = document.getElementById('order-total-display');
const widgetContainer = document.getElementById('superpayment-widget-container');

// Instancia del widget
let widget = null;
let initAttempts = 0;
let isInitializing = false; // Flag para evitar inicializaciones duplicadas
let paymentSuccessful = false; // Flag para rastrear si el pago fue exitoso
const MAX_INIT_ATTEMPTS = 50; // 50 intentos = ~5 segundos

// Función para inicializar el widget (con retry si no está disponible aún)
function initializeWidget() {
    // Evitar inicializaciones duplicadas
    if (isInitializing || widget !== null) {
        return;
    }
    
    isInitializing = true;
    initAttempts++;
    
    // Verificar que el widget esté disponible
    if (typeof window.SuperPaymentWidget === 'undefined') {
        if (initAttempts < MAX_INIT_ATTEMPTS) {
            // Reintentar después de un breve delay
            setTimeout(initializeWidget, 100);
            return;
        } else {
            console.error('❌ SuperPaymentWidget no está disponible después de', MAX_INIT_ATTEMPTS, 'intentos');
            console.error('Verifica que el script se esté cargando correctamente desde: http://localhost:3001/superpayment-widget.iife.js');
            return;
        }
    }

    // Verificar que la función init esté disponible
    // El widget está expuesto como un módulo ES6 con las propiedades dentro
    let initFunction = null;
    if (window.SuperPaymentWidget && typeof window.SuperPaymentWidget.init === 'function') {
        initFunction = window.SuperPaymentWidget.init;
        console.log('✅ Widget encontrado: window.SuperPaymentWidget.init');
    } else if (window.SuperPaymentWidget && typeof window.SuperPaymentWidget.initSuperPaymentWidget === 'function') {
        // El módulo tiene initSuperPaymentWidget como propiedad
        initFunction = window.SuperPaymentWidget.initSuperPaymentWidget;
        console.log('✅ Widget encontrado: window.SuperPaymentWidget.initSuperPaymentWidget');
    } else if (window.SuperPaymentWidget && typeof window.SuperPaymentWidget.SuperPaymentWidget === 'function') {
        // Si el módulo expone la clase directamente, crear una función wrapper
        const WidgetClass = window.SuperPaymentWidget.SuperPaymentWidget;
        initFunction = (options) => new WidgetClass(options);
        console.log('✅ Widget encontrado: window.SuperPaymentWidget.SuperPaymentWidget (clase)');
    } else if (window.SuperPaymentWidget && typeof window.SuperPaymentWidget === 'function') {
        // Si Vite expone directamente la función init
        initFunction = window.SuperPaymentWidget;
        console.log('✅ Widget encontrado: window.SuperPaymentWidget (función directa)');
    } else if (typeof window.initSuperPaymentWidget === 'function') {
        // Fallback: buscar la función directamente
        initFunction = window.initSuperPaymentWidget;
        console.log('✅ Widget encontrado: window.initSuperPaymentWidget');
    }
    
    if (!initFunction) {
        if (initAttempts < MAX_INIT_ATTEMPTS) {
            if (initAttempts % 10 === 0) { // Log cada 10 intentos para no saturar
                console.log(`[Intento ${initAttempts}/${MAX_INIT_ATTEMPTS}] Esperando widget...`, {
                    SuperPaymentWidget: typeof window.SuperPaymentWidget,
                    tieneInit: window.SuperPaymentWidget && typeof window.SuperPaymentWidget.init,
                    initSuperPaymentWidget: typeof window.initSuperPaymentWidget,
                    objeto: window.SuperPaymentWidget
                });
            }
            setTimeout(initializeWidget, 100);
            return;
        } else {
            console.error('❌ No se pudo encontrar la función de inicialización del widget después de', MAX_INIT_ATTEMPTS, 'intentos');
            console.error('window.SuperPaymentWidget:', window.SuperPaymentWidget);
            console.error('Tipo:', typeof window.SuperPaymentWidget);
            if (window.SuperPaymentWidget) {
                console.error('Propiedades:', Object.keys(window.SuperPaymentWidget));
            }
            return;
        }
    }

    // Verificar que la API key esté configurada
    if (!ORDER_CONFIG.apiKey) {
        console.error('⚠️ API Key no configurada. Por favor, configura ORDER_CONFIG.apiKey con la API key del merchant.');
        console.log('💡 Puedes obtener la API key desde Django Admin o ejecutando: make init-data');
        return;
    }

    // Inicializar el widget
    try {
        widget = initFunction({
            containerId: 'superpayment-widget-container',
            apiUrl: ORDER_CONFIG.apiUrl,
            apiKey: ORDER_CONFIG.apiKey,  // OBLIGATORIA
            orderId: ORDER_CONFIG.orderId,
            orderValue: ORDER_CONFIG.orderValue,
            onSuccess: handlePaymentSuccess,
            onError: handlePaymentError,
            onClose: handleWidgetClose
        });

        console.log('SuperPayment Widget inicializado');
        isInitializing = false; // Marcar como completado
    } catch (error) {
        console.error('Error al inicializar el widget:', error);
        console.error('window.SuperPaymentWidget:', window.SuperPaymentWidget);
        console.error('Tipo de window.SuperPaymentWidget:', typeof window.SuperPaymentWidget);
        isInitializing = false; // Resetear flag en caso de error
    }
}

// Función para verificar si el widget está disponible
function checkWidgetAvailability() {
    // Verificar todas las formas posibles
    if (window.SuperPaymentWidget && typeof window.SuperPaymentWidget.init === 'function') {
        return window.SuperPaymentWidget.init;
    }
    // El widget está expuesto como módulo ES6 con initSuperPaymentWidget
    if (window.SuperPaymentWidget && typeof window.SuperPaymentWidget.initSuperPaymentWidget === 'function') {
        return window.SuperPaymentWidget.initSuperPaymentWidget;
    }
    if (window.SuperPaymentWidget && typeof window.SuperPaymentWidget === 'function') {
        return window.SuperPaymentWidget;
    }
    if (typeof window.initSuperPaymentWidget === 'function') {
        return window.initSuperPaymentWidget;
    }
    return null;
}

// Inicializar cuando la página esté completamente cargada
// Usamos window.onload para asegurarnos de que todos los scripts estén cargados
window.addEventListener('load', () => {
    console.log('Página cargada, verificando widget...');
    console.log('window.SuperPaymentWidget:', window.SuperPaymentWidget);
    console.log('typeof window.SuperPaymentWidget:', typeof window.SuperPaymentWidget);
    
    // Dar un pequeño delay para asegurar que el script del widget se haya ejecutado
    setTimeout(() => {
        console.log('Después del delay, verificando widget...');
        console.log('window.SuperPaymentWidget:', window.SuperPaymentWidget);
        const initFn = checkWidgetAvailability();
        if (initFn) {
            console.log('✅ Widget encontrado, inicializando...');
            initializeWidget();
        } else {
            console.log('⏳ Widget no encontrado aún, iniciando retry...');
            initializeWidget();
        }
    }, 200);
});

// Manejar clic en el botón de SuperPayment
superpaymentBtn.addEventListener('click', () => {
    if (!widget) {
        alert('El widget no está disponible. Por favor, recarga la página.');
        return;
    }

    // Resetear el flag de pago exitoso
    paymentSuccessful = false;
    
    // Ocultar mensaje de confirmación si está visible
    confirmationMessage.style.display = 'none';
    
    // Abrir el widget
    widget.open();
});

// Manejar éxito del pago
function handlePaymentSuccess(data) {
    console.log('Pago exitoso:', data);
    
    // Marcar el pago como exitoso
    paymentSuccessful = true;
    
    // Actualizar los datos en el mensaje de confirmación
    if (data.order_id) {
        orderIdDisplay.textContent = data.order_id;
    } else {
        orderIdDisplay.textContent = ORDER_CONFIG.orderId;
    }
    
    if (data.order_value) {
        // Convertir a número si viene como string
        const orderValue = typeof data.order_value === 'string' 
            ? parseFloat(data.order_value) 
            : data.order_value;
        orderTotalDisplay.textContent = `€${orderValue.toFixed(2)}`;
    } else {
        orderTotalDisplay.textContent = `€${ORDER_CONFIG.orderValue.toFixed(2)}`;
    }
    
    // El widget se cerrará automáticamente después de un breve delay
    // El mensaje de confirmación se mostrará cuando el widget se cierre (solo si fue exitoso)
}

// Manejar error del pago
function handlePaymentError(error) {
    console.error('Error en el pago:', error);
    // Marcar el pago como fallido
    paymentSuccessful = false;
    // El widget manejará el error internamente
    // Aquí podríamos mostrar un mensaje adicional si fuera necesario
}

// Manejar cierre del widget
function handleWidgetClose() {
    console.log('Widget cerrado');
    
    // Solo mostrar mensaje de confirmación si el pago fue exitoso
    if (paymentSuccessful) {
        // Scroll suave hacia el mensaje de confirmación
        confirmationMessage.style.display = 'block';
        confirmationMessage.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
        
        // Ocultar el botón de pago (opcional, para evitar pagos duplicados)
        // superpaymentBtn.style.display = 'none';
    } else {
        // Si el pago no fue exitoso, asegurarse de que el mensaje esté oculto
        confirmationMessage.style.display = 'none';
    }
}

