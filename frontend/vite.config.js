/**
 * Vite Configuration for Sentinel Dashboard
 * 
 * - Proxies API requests to the FastAPI backend on port 8000
 * - Outputs build to ../static/react-build for FastAPI to serve
 */
import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

export default defineConfig({
    plugins: [react()],

    // Development server config
    server: {
        port: 3000,
        // Proxy all /api requests to the FastAPI backend
        proxy: {
            '/api': {
                target: 'http://localhost:8000',
                changeOrigin: true,
            },
            '/admin': {
                target: 'http://localhost:8000',
                changeOrigin: true,
            },
        },
    },

    // Build output goes to parent directory so FastAPI can serve it
    build: {
        outDir: '../static/react-build',
        emptyOutDir: true,
    },
})
