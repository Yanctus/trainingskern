import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';

// Die Oberfläche spricht ausschließlich mit dem lokalen Server (Standard-Port 4317).
export default defineConfig({
  plugins: [react()],
  server: { port: 5173, host: '127.0.0.1', proxy: { '/api': `http://127.0.0.1:${process.env.PORT ?? 4317}` } },
  build: { outDir: 'dist', sourcemap: false, chunkSizeWarningLimit: 900 },
});
