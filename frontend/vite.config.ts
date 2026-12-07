import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import { VitePWA } from 'vite-plugin-pwa'

// https://vite.dev/config/
export default defineConfig({
  plugins: [
    react(),
    // Installable app: web manifest, offline app shell, and push reminders.
    // The generated service worker pulls in public/push-sw.js, which shows
    // pushed reminders and opens the app when one is tapped.
    VitePWA({
      registerType: 'autoUpdate',
      injectRegister: 'auto',
      includeAssets: ['favicon.png', 'brand-logo.png', 'favicon.ico', 'apple-touch-icon-180x180.png'],
      manifest: {
        name: 'RepEat AI',
        short_name: 'RepEat',
        description: 'Fitness and nutrition built for how India eats.',
        theme_color: '#12151f',
        background_color: '#f4f1ea',
        display: 'standalone',
        start_url: '/today',
        scope: '/',
        icons: [
          { src: 'pwa-64x64.png', sizes: '64x64', type: 'image/png' },
          { src: 'pwa-192x192.png', sizes: '192x192', type: 'image/png' },
          { src: 'pwa-512x512.png', sizes: '512x512', type: 'image/png' },
          { src: 'maskable-icon-512x512.png', sizes: '512x512', type: 'image/png', purpose: 'maskable' },
        ],
      },
      workbox: {
        importScripts: ['push-sw.js'],
        navigateFallback: '/index.html',
        globPatterns: ['**/*.{js,css,html,svg,png,ico,woff2}'],
        cleanupOutdatedCaches: true,
      },
    }),
  ],
})
