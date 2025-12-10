import './widget.css';

/**
 * SuperPayment Widget
 * Widget embebible para procesar pagos con voucher y code
 */
class SuperPaymentWidget {
  constructor(options = {}) {
    // Validar que apiKey esté presente
    if (!options.apiKey) {
      throw new Error('SuperPayment Widget: apiKey es requerida. Proporciona la API key del merchant.');
    }
    
    this.options = {
      containerId: options.containerId || 'superpayment-widget-container',
      apiUrl: options.apiUrl || 'http://localhost:8000/api',
      apiKey: options.apiKey,  // OBLIGATORIA
      orderId: options.orderId || null,
      orderValue: options.orderValue || null,
      onSuccess: options.onSuccess || null,
      onError: options.onError || null,
      onClose: options.onClose || null,
      ...options
    };
    
    this.container = null;
    this.isOpen = false;
    this.init();
  }

  init() {
    // Crear contenedor si no existe
    if (!this.container) {
      // Primero verificar si ya existe un contenedor con este ID
      this.container = document.getElementById(this.options.containerId);
      if (!this.container) {
        this.container = document.createElement('div');
        this.container.id = this.options.containerId;
        document.body.appendChild(this.container);
      } else {
        // Si el contenedor existe pero está dentro de otro elemento, moverlo al body
        const parent = this.container.parentElement;
        if (parent && parent !== document.body) {
          document.body.appendChild(this.container);
        }
        // Limpiar cualquier contenido previo para evitar duplicados
        this.container.innerHTML = '';
        this.container.classList.remove('superpayment-widget-open');
      }
    }
  }

  /**
   * Abre el widget
   */
  open() {
    if (this.isOpen) return;
    
    this.isOpen = true;
    this.render();
    this.attachEventListeners();
  }

  /**
   * Cierra el widget
   */
  close() {
    if (!this.isOpen) return;
    
    this.isOpen = false;
    if (this.container) {
      this.container.innerHTML = '';
      this.container.classList.remove('superpayment-widget-open');
    }
    
    if (this.options.onClose) {
      this.options.onClose();
    }
  }

  /**
   * Renderiza el widget
   */
  render() {
    if (!this.container) return;

    this.container.classList.add('superpayment-widget-container');
    this.container.classList.add('superpayment-widget-open');

    this.container.innerHTML = `
      <div class="superpayment-widget-overlay"></div>
      <div class="superpayment-widget-modal">
        <div class="superpayment-widget-header">
          <h2>SuperPayment</h2>
          <button class="superpayment-widget-close" aria-label="Cerrar">×</button>
        </div>
        <div class="superpayment-widget-body">
          <form id="superpayment-form" class="superpayment-widget-form">
            <div class="superpayment-widget-field">
              <label for="superpayment-voucher">Voucher</label>
              <input 
                type="text" 
                id="superpayment-voucher" 
                name="voucher" 
                placeholder="Ingresa tu voucher"
                required
                autocomplete="off"
              />
            </div>
            <div class="superpayment-widget-field">
              <label for="superpayment-code">Code</label>
              <input 
                type="text" 
                id="superpayment-code" 
                name="code" 
                placeholder="Ingresa tu código"
                required
                autocomplete="off"
                maxlength="6"
              />
            </div>
            <div class="superpayment-widget-actions">
              <button type="submit" class="superpayment-widget-submit" id="superpayment-submit">
                <span class="superpayment-widget-submit-text">Enviar</span>
                <span class="superpayment-widget-submit-loader" style="display: none;">
                  <span class="spinner"></span> Procesando...
                </span>
              </button>
            </div>
            <div class="superpayment-widget-error" id="superpayment-error" style="display: none;"></div>
          </form>
        </div>
      </div>
    `;
  }

  /**
   * Adjunta los event listeners
   */
  attachEventListeners() {
    // Cerrar con botón X
    const closeBtn = this.container.querySelector('.superpayment-widget-close');
    if (closeBtn) {
      closeBtn.addEventListener('click', () => this.close());
    }

    // Cerrar con overlay
    const overlay = this.container.querySelector('.superpayment-widget-overlay');
    if (overlay) {
      overlay.addEventListener('click', () => this.close());
    }

    // Cerrar con ESC
    document.addEventListener('keydown', this.handleEscapeKey.bind(this));

    // Submit del formulario
    const form = this.container.querySelector('#superpayment-form');
    if (form) {
      form.addEventListener('submit', this.handleSubmit.bind(this));
    }
  }

  /**
   * Maneja la tecla ESC
   */
  handleEscapeKey(event) {
    if (event.key === 'Escape' && this.isOpen) {
      this.close();
    }
  }

  /**
   * Maneja el submit del formulario
   */
  async handleSubmit(event) {
    event.preventDefault();
    
    const form = event.target;
    const voucherInput = form.querySelector('#superpayment-voucher');
    const codeInput = form.querySelector('#superpayment-code');
    const submitBtn = form.querySelector('#superpayment-submit');
    const submitText = submitBtn.querySelector('.superpayment-widget-submit-text');
    const submitLoader = submitBtn.querySelector('.superpayment-widget-submit-loader');
    const errorDiv = this.container.querySelector('#superpayment-error');

    const voucher = voucherInput.value.trim();
    const code = codeInput.value.trim();

    // Validación básica
    if (!voucher || !code) {
      this.showError('Por favor, completa todos los campos');
      return;
    }

    // Mostrar loading
    submitBtn.disabled = true;
    submitText.style.display = 'none';
    submitLoader.style.display = 'inline-flex';
    errorDiv.style.display = 'none';

    try {
      // Preparar datos
      const payload = {
        voucher: voucher,
        code: code,
        order_id: this.options.orderId,
        order_value: this.options.orderValue
      };

      // Preparar headers (API key es obligatoria)
      const headers = {
        'Content-Type': 'application/json',
        'X-API-Key': this.options.apiKey
      };

      // Enviar a la API
      // El navegador automáticamente envía el header Origin con el dominio actual
      // Esto es necesario para la validación de dominio en el servidor
      const response = await fetch(`${this.options.apiUrl}/v1/payments/`, {
        method: 'POST',
        headers: headers,
        body: JSON.stringify(payload),
        credentials: 'omit'  // No enviamos cookies, pero el Origin se envía automáticamente
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.message || data.error || 'Error al procesar el pago');
      }

      // Éxito
      if (this.options.onSuccess) {
        this.options.onSuccess(data);
      }

      // Cerrar widget después de un breve delay
      setTimeout(() => {
        this.close();
      }, 500);

    } catch (error) {
      console.error('Error en SuperPayment Widget:', error);
      this.showError(error.message || 'Error al procesar el pago. Por favor, intenta de nuevo.');
      
      // Restaurar botón
      submitBtn.disabled = false;
      submitText.style.display = 'inline';
      submitLoader.style.display = 'none';
    }
  }

  /**
   * Muestra un error
   */
  showError(message) {
    const errorDiv = this.container.querySelector('#superpayment-error');
    if (errorDiv) {
      errorDiv.textContent = message;
      errorDiv.style.display = 'block';
    }
  }
}

// API pública para inicializar el widget
function initSuperPaymentWidget(options) {
  return new SuperPaymentWidget(options);
}

// Exportar para uso como módulo
export { SuperPaymentWidget, initSuperPaymentWidget };

// Si se carga como script global, exponer en window
// Esto se ejecuta después de que Vite compile el módulo
if (typeof window !== 'undefined') {
  // Si Vite ya expuso algo en window.SuperPaymentWidget, lo preservamos
  // Si no, creamos el objeto con la estructura esperada
  if (!window.SuperPaymentWidget || typeof window.SuperPaymentWidget.init !== 'function') {
    window.SuperPaymentWidget = {
      init: initSuperPaymentWidget,
      SuperPaymentWidget: SuperPaymentWidget
    };
  }
  
  // También exponer la función directamente como fallback
  window.initSuperPaymentWidget = initSuperPaymentWidget;
}

