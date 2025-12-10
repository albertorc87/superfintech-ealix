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
    open: true
  }
});

