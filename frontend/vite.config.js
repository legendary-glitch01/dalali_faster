import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';

export default defineConfig({
  plugins: [react()],
  server: {
    proxy: {
      '/api': 'http://127.0.0.1:8000',
      '/ai': 'http://127.0.0.1:8000',
      '/payments': 'http://127.0.0.1:8000',
      '/listings': 'http://127.0.0.1:8000',
    }
  },
  build: {
    outDir: '../main_app/static/frontend',
    emptyOutDir: true,
    assetsDir: 'assets',
    rollupOptions: {
      input: 'frontend/index.html',
      output: {
        entryFileNames: 'assets/index.js',
        chunkFileNames: 'assets/[name].js',
        assetFileNames: 'assets/[name].[ext]'
      }
    }
  }
});
