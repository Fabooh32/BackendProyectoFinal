import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// El servidor de desarrollo corre en http://localhost:5173 (origen permitido por CORS en Django).
export default defineConfig({
  plugins: [react()],
  server: { port: 5173, strictPort: true },
})
