import { defineConfig } from 'vite';

export default defineConfig({
  build: {
    lib: {
      entry: 'src/widget.js',
      name: 'SuperPaymentWidget',
      fileName: 'superpayment-widget',
      formats: ['iife']
    },
    rollupOptions: {
      output: {
        // Mantener el CSS en un archivo separado
        assetFileNames: 'superpayment-widget.[ext]',
        // Para IIFE, asegurar que se exponga correctamente
        format: 'iife',
        name: 'SuperPaymentWidget'
      }
    },
    minify: true,
    sourcemap: false
  },
  server: {
    port: 3000,
    host: '0.0.0.0',  // Permitir acceso desde fuera del contenedor
    open: false,  // No abrir automáticamente en Docker
    // Permitir servir el index.html en desarrollo aunque esté en modo lib
    fs: {
      strict: false
    }
  },
  // En desarrollo, no usar modo lib para poder servir el index.html
  // Solo usar lib mode en build
  define: {
    'process.env.NODE_ENV': JSON.stringify(process.env.NODE_ENV || 'development')
  }
});

