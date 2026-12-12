import { defineConfig } from 'vite';
import { gltfJsonPlugin } from './tools/build/gltf-json.mjs';

export default defineConfig({
  base: './',
  plugins: [gltfJsonPlugin()],
  build: {
    target: 'es2020',
    assetsInlineLimit: 0,
    chunkSizeWarningLimit: 1200,
  },
  server: { host: '127.0.0.1', port: 5173 },
});
