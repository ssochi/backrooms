import { defineConfig } from 'vite';
import { gltfJsonPlugin } from './tools/build/gltf-json.mjs';
import { packAudioPlugin } from './tools/build/pack-audio.mjs';

export default defineConfig({
  base: './',
  plugins: [gltfJsonPlugin(), packAudioPlugin()],
  build: {
    target: 'es2020',
    assetsInlineLimit: 0,
    chunkSizeWarningLimit: 1200,
  },
  server: { host: '127.0.0.1', port: 5173 },
});
